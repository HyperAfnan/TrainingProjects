import os

from src.config import DATA_DIR
from src.utils import chunk_documents, load_document
from src.vectorstore import create_vectorstore


def ingest_documents():
    if not os.path.exists(DATA_DIR):
        return 0, "No data directory found."

    files = [f for f in os.listdir(DATA_DIR) if f.lower().endswith((".pdf", ".txt"))]

    if not files:
        return 0, "No documents found in data directory."

    all_documents = []
    errors = []

    for fname in files:
        fpath = os.path.join(DATA_DIR, fname)
        try:
            docs = load_document(fpath)
            all_documents.extend(docs)
        except Exception as e:
            errors.append(f"{fname}: {str(e)}")

    if not all_documents:
        return 0, f"Failed to load any documents. Errors: {'; '.join(errors)}"

    chunks = chunk_documents(all_documents)
    create_vectorstore(chunks)

    return len(chunks), None