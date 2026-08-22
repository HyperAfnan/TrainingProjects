import os

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.dirname(os.path.dirname(__file__))

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")

EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "models/gemini-embedding-001")

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200

VECTORSTORE_PATH = os.path.join(BASE_DIR, "vectorstore", "chroma_db")
DATA_DIR = os.path.join(BASE_DIR, "data")

RETRIEVER_K = 3

LLM_MODEL = "gemini-2.5-flash"

SUPPORTED_EXTENSIONS = (".pdf")
