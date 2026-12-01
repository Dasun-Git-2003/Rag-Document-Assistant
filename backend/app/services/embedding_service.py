from typing import List, Optional

from langchain_google_genai import GoogleGenerativeAIEmbeddings

from backend.app.core.config import settings
from backend.app.core.logging import logger


class EmbeddingService:
    _instance: Optional["EmbeddingService"] = None
    _model: Optional[GoogleGenerativeAIEmbeddings] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(EmbeddingService, cls).__new__(cls)
            cls._instance._initialize()
        return cls._instance

    def _initialize(self) -> None:
        if not settings.GEMINI_API_KEY or settings.GEMINI_API_KEY == "your_gemini_api_key_here":
            raise RuntimeError("GEMINI_API_KEY must be configured to use hosted embeddings.")

        try:
            self._model = GoogleGenerativeAIEmbeddings(
                model=settings.EMBEDDING_MODEL_NAME,
                google_api_key=settings.GEMINI_API_KEY,
                output_dimensionality=settings.EMBEDDING_DIMENSION,
            )
            logger.info("Google hosted embedding client initialized.")
        except Exception as e:
            logger.error(f"Failed to initialize Google hosted embeddings: {e}")
            raise RuntimeError(f"Could not initialize Google hosted embeddings: {e}") from e

    @property
    def model(self) -> GoogleGenerativeAIEmbeddings:
        if self._model is None:
            self._initialize()
        if self._model is None:
            raise RuntimeError("Google hosted embedding client is not initialized.")
        return self._model

    def embed_texts(self, texts: List[str], batch_size: int = 100) -> List[List[float]]:
        """Generate document embeddings through Google's hosted API."""
        if not texts:
            return []

        try:
            documents = [f"title: none | text: {text}" for text in texts]
            embeddings = self.model.embed_documents(
                documents,
                batch_size=min(batch_size, 100),
                output_dimensionality=settings.EMBEDDING_DIMENSION,
            )
            if len(embeddings) != len(texts) or any(
                len(embedding) != settings.EMBEDDING_DIMENSION for embedding in embeddings
            ):
                raise ValueError("Google returned document embeddings with an unexpected count or dimension.")
            return embeddings
        except Exception as e:
            logger.error(f"Batch embedding generation failed: {e}")
            raise RuntimeError(f"Embedding generation error: {e}") from e

    def embed_query(self, query: str) -> List[float]:
        """Generate a query embedding through Google's hosted API."""
        if not query or not query.strip():
            raise ValueError("Query string cannot be empty for embedding.")

        try:
            embedding = self.model.embed_query(
                f"task: question answering | query: {query}",
                output_dimensionality=settings.EMBEDDING_DIMENSION,
            )
            if len(embedding) != settings.EMBEDDING_DIMENSION:
                raise ValueError("Google returned a query embedding with an unexpected dimension.")
            return embedding
        except Exception as e:
            logger.error(f"Query embedding generation failed: {e}")
            raise RuntimeError(f"Query embedding error: {e}") from e

    def get_dimension(self) -> int:
        return settings.EMBEDDING_DIMENSION


def get_embedding_service() -> EmbeddingService:
    return EmbeddingService()
