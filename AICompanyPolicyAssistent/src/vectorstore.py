import os
import shutil
import threading

import chromadb
from chromadb.api.shared_system_client import SharedSystemClient

from src.config import EMBEDDING_MODEL, VECTORSTORE_PATH
from src.utils import get_embeddings

COLLECTION_NAME = "company_policies"
COLLECTION_METADATA = {"embedding_model": EMBEDDING_MODEL}

_client_lock = threading.Lock()
_client = None
_index_lock = threading.Lock()


def _ensure_store_path():
    os.makedirs(os.path.dirname(VECTORSTORE_PATH), exist_ok=True)
    os.makedirs(VECTORSTORE_PATH, exist_ok=True)


def _release_chromadb_system_cache():
    """Force chromadb to drop any cached System/connection for our path.

    chromadb caches its internal System object per persist directory in
    SharedSystemClient._identifier_to_system, keyed only by path. If that
    directory is deleted and recreated, a *new* `PersistentClient(path=...)`
    call still returns the stale cached System bound to the old (now gone)
    files, which then fails with "attempt to write a readonly database".
    Since this app only ever talks to a single path, it's safe to just wipe
    chromadb's whole cache here to guarantee a clean System is built next.
    See https://github.com/chroma-core/chroma/issues/6499.
    """
    try:
        SharedSystemClient.clear_system_cache()
    except Exception:
        pass


def _reset_store_path():
    _reset_client()

    if os.path.exists(VECTORSTORE_PATH):
        shutil.rmtree(VECTORSTORE_PATH)

    _ensure_store_path()


def _create_client():
    _ensure_store_path()

    try:
        return chromadb.PersistentClient(path=VECTORSTORE_PATH)
    except Exception:
        # Only wipe and retry once, since the store itself may be corrupted.
        _reset_store_path()
        return chromadb.PersistentClient(path=VECTORSTORE_PATH)


def _get_client():
    """Return a process-wide cached client.

    chromadb keeps an open SQLite connection for the lifetime of a
    PersistentClient. Creating a fresh client on every call (as Streamlit's
    rerun-on-every-interaction model would otherwise cause) can lead to
    multiple clients/connections pointing at the same on-disk database
    concurrently, which surfaces as "unable to open database file" errors.
    Caching a single instance avoids that race.
    """
    global _client

    with _client_lock:
        if _client is None:
            _client = _create_client()
        return _client


def _reset_client():
    """Drop the cached client and chromadb's internal system cache for it.

    Just dropping our own reference isn't enough: chromadb caches its
    System/connection per persist directory path (see
    _release_chromadb_system_cache above), so a plain `PersistentClient()`
    call afterwards would still hand back the same stale connection. Clear
    that cache too so the next `_get_client()` call is guaranteed fresh.
    """
    global _client

    with _client_lock:
        if _client is not None:
            try:
                close = getattr(_client, "close", None)
                if close is not None:
                    close()
            except Exception:
                pass
            _client = None

    _release_chromadb_system_cache()


def get_collection():
    if not (os.path.exists(VECTORSTORE_PATH) and os.listdir(VECTORSTORE_PATH)):
        return None

    try:
        client = _get_client()
        collection = client.get_collection(COLLECTION_NAME)
    except Exception:
        # The cached client may be stale (e.g. the store was reset from
        # under it). Drop it so the next call rebuilds a fresh connection.
        _reset_client()
        return None

    collection_metadata = collection.metadata or {}
    if collection_metadata.get("embedding_model") != EMBEDDING_MODEL:
        try:
            client.delete_collection(COLLECTION_NAME)
        except Exception:
            pass
        return None

    return collection


def query(query_text: str, k: int = 3):
    collection = get_collection()
    if collection is None:
        return None

    embeddings_model = get_embeddings()
    query_embedding = embeddings_model.embed_query(query_text)

    results = collection.query(query_embeddings=[query_embedding], n_results=k)

    if not results["ids"] or not results["ids"][0]:
        return None

    return {
        "ids": results["ids"][0],
        "metadatas": results["metadatas"][0],
        "documents": results["documents"][0],
        "distances": results["distances"][0],
    }


def create_vectorstore(chunks):
    embeddings_model = get_embeddings()

    texts = [doc.page_content for doc in chunks]
    metadatas = [doc.metadata for doc in chunks]
    ids = [f"chunk_{i}" for i in range(len(chunks))]
    embedded_texts = embeddings_model.embed_documents(texts)

    # Serialize full reindex operations. Delete + recreate of the collection
    # isn't atomic, so letting two reindex calls (e.g. a double click, or
    # two Streamlit sessions in the same process) run concurrently can leave
    # the store in an inconsistent state.
    with _index_lock:
        last_error: Exception = RuntimeError("Failed to create vectorstore")
        for attempt in range(2):
            try:
                client = _get_client()
                try:
                    client.delete_collection(COLLECTION_NAME)
                except Exception:
                    pass

                collection = client.get_or_create_collection(
                    COLLECTION_NAME,
                    metadata=COLLECTION_METADATA,
                )
                collection.add(
                    ids=ids, embeddings=embedded_texts, documents=texts, metadatas=metadatas
                )
                return collection
            except Exception as e:
                last_error = e
                # The cached client/connection may be stale or the on-disk
                # store may have been left in a bad state. Drop the cached
                # client and retry once with a freshly created one.
                _reset_client()

        raise last_error
