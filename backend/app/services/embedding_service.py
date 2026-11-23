from typing import List, Optional
import numpy as np
from sentence_transformers import SentenceTransformer
from backend.app.core.config import settings
from backend.app.core.logging import logger

class EmbeddingService:
    _instance: Optional["EmbeddingService"] = None
    _model: Optional[SentenceTransformer] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(EmbeddingService, cls).__new__(cls)
            cls._instance._initialize()
        return cls._instance

    def _initialize(self):
        model_name = settings.EMBEDDING_MODEL_NAME
        logger.info(f"Loading embedding model: {model_name}...")
        try:
            self._model = SentenceTransformer(model_name)
            logger.info(f"Embedding model '{model_name}' successfully loaded.")
        except Exception as e:
            logger.error(f"Failed to load embedding model '{model_name}': {str(e)}")
            raise RuntimeError(f"Could not initialize embedding model: {str(e)}")

    @property
    def model(self) -> SentenceTransformer:
        if self._model is None:
            self._initialize()
        return self._model

    def embed_texts(self, texts: List[str], batch_size: int = 32) -> List[List[float]]:
        """Generate normalized embeddings for a batch of texts."""
        if not texts:
            return []
        try:
            # normalize_embeddings=True provides cosine similarity directly via dot product
            embeddings = self.model.encode(
                texts,
                batch_size=batch_size,
                show_progress_bar=False,
                normalize_embeddings=True
            )
            return embeddings.tolist()
        except Exception as e:
            logger.error(f"Batch embedding generation failed: {str(e)}")
            raise RuntimeError(f"Embedding generation error: {str(e)}")

    def embed_query(self, query: str) -> List[float]:
        """Generate normalized embedding for a single query."""
        if not query or not query.strip():
            raise ValueError("Query string cannot be empty for embedding.")
        embeddings = self.embed_texts([query])
        return embeddings[0]

    def get_dimension(self) -> int:
        return settings.EMBEDDING_DIMENSION

# Global singleton accessor
def get_embedding_service() -> EmbeddingService:
    return EmbeddingService()
