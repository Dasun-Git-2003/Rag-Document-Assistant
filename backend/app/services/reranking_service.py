from typing import List, Dict, Any, Optional
from sentence_transformers import CrossEncoder
from backend.app.core.config import settings
from backend.app.core.logging import logger


class RerankingService:
    _instance: Optional["RerankingService"] = None
    _model: Optional[CrossEncoder] = None
    _init_failed: bool = False

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(RerankingService, cls).__new__(cls)
            cls._instance._model = None
            cls._instance._init_failed = False
        return cls._instance

    def _load_model(self):
        if self._model is None and not self._init_failed:
            model_name = settings.RERANKER_MODEL_NAME
            try:
                logger.info(f"Loading Cross-Encoder reranker: {model_name}...")
                self._model = CrossEncoder(model_name)
                logger.info(f"Cross-Encoder reranker '{model_name}' loaded successfully.")
            except Exception as e:
                logger.warning(f"Could not load Cross-Encoder '{model_name}': {e}. Falling back to cosine ranking.")
                self._init_failed = True

    def rerank(
        self,
        query: str,
        candidates: List[Dict[str, Any]],
        top_k: int = 5
    ) -> List[Dict[str, Any]]:
        """Rerank candidates using CrossEncoder."""
        if not candidates:
            return []

        # If reranking is disabled or model cannot load, return top_k candidates as-is
        if not settings.ENABLE_RERANKING:
            return candidates[:top_k]

        self._load_model()
        if self._model is None:
            return candidates[:top_k]

        try:
            pairs = [[query, c["content"]] for c in candidates]
            scores = self._model.predict(pairs)

            reranked = []
            for idx, score in enumerate(scores):
                cand = dict(candidates[idx])
                cand["rerank_score"] = float(score)
                cand["retrieval_method"] = "reranked"
                reranked.append(cand)

            # Sort descending by cross-encoder score
            reranked.sort(key=lambda x: x["rerank_score"], reverse=True)
            return reranked[:top_k]
        except Exception as e:
            logger.error(f"Error during cross-encoder reranking: {e}")
            return candidates[:top_k]


def get_reranking_service() -> RerankingService:
    return RerankingService()
