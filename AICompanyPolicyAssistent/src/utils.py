import os

from langchain_core.documents import Document
from langchain_core.retrievers import BaseRetriever
from langchain_google_genai import GoogleGenerativeAIEmbeddings

from src.config import CHUNK_OVERLAP, CHUNK_SIZE, EMBEDDING_MODEL, RETRIEVER_K


def get_embeddings():
    return GoogleGenerativeAIEmbeddings(
        model=EMBEDDING_MODEL,
    )


def load_document(file_path: str):
    from langchain_community.document_loaders import PyPDFLoader

    ext = os.path.splitext(file_path)[1].lower()

    if ext != ".pdf":
        raise ValueError(f"Unsupported file type: {ext}. Only .pdf files are supported.")

    loader = PyPDFLoader(file_path)

    return loader.load()


def chunk_documents(documents):
    from langchain_text_splitters import RecursiveCharacterTextSplitter

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    return splitter.split_documents(documents)


class PolicyRetriever(BaseRetriever):
    k: int = RETRIEVER_K

    def _get_relevant_documents(self, query_text: str):
        from src.vectorstore import query

        results = query(query_text, k=self.k)
        if results is None:
            return []

        return [
            Document(page_content=doc, metadata=meta or {})
            for doc, meta in zip(results["documents"], results["metadatas"])
        ]


def get_retriever():
    from src.vectorstore import get_collection

    if get_collection() is None:
        return None

    return PolicyRetriever(k=RETRIEVER_K)