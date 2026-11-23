import os
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

# Base backend directory
BACKEND_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    APP_NAME: str = "IntelliDocs"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    API_V1_PREFIX: str = "/api"

    # Gemini LLM Settings
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-3.8-flash"
    LLM_TEMPERATURE: float = 0.0

    # Embeddings & Vector Store
    EMBEDDING_MODEL_NAME: str = "sentence-transformers/all-MiniLM-L6-v2"
    EMBEDDING_DIMENSION: int = 384
    CHROMA_PERSIST_DIRECTORY: str = str(BACKEND_DIR / "data" / "chroma_db")
    UPLOAD_DIRECTORY: str = str(BACKEND_DIR / "data" / "uploads")
    METADATA_DIRECTORY: str = str(BACKEND_DIR / "data" / "metadata")
    MAX_UPLOAD_SIZE_MB: int = 25

    # Text Chunking
    DEFAULT_CHUNK_SIZE: int = 1000
    DEFAULT_CHUNK_OVERLAP: int = 200

    # Retrieval
    DEFAULT_TOP_K: int = 5
    SIMILARITY_THRESHOLD: float = 0.30
    ENABLE_HYBRID_SEARCH: bool = True
    ENABLE_RERANKING: bool = True
    RERANKER_MODEL_NAME: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"
    ENABLE_LANGGRAPH: bool = True

    # Memory
    MAX_HISTORY_TURNS: int = 5

    model_config = SettingsConfigDict(
        env_file=str(BACKEND_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()

# Ensure directories exist
os.makedirs(settings.CHROMA_PERSIST_DIRECTORY, exist_ok=True)
os.makedirs(settings.UPLOAD_DIRECTORY, exist_ok=True)
os.makedirs(settings.METADATA_DIRECTORY, exist_ok=True)
