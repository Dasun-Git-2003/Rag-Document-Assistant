import re
from typing import List, Dict, Any, Optional
from rank_bm25 import BM25Okapi
from backend.app.core.config import settings
from backend.app.core.logging import logger
from backend.app.services.embedding_service import get_embedding_service
from backend.app.services.vector_store import get_vector_store
from backend.app.services.reranking_service import get_reranking_service


def tokenize_for_bm25(text: str) -> List[str]:
    """Simple alphanumeric tokenizer for BM25."""
    return re.findall(r"\w+", text.lower())


class RetrievalService:
    def __init__(self):
        self.embedding_service = get_embedding_service()
        self.vector_store = get_vector_store()
        self.reranking_service = get_reranking_service()

    def search_dense(
        self,
        query: str,
        collection_id: str,
        top_k: int = 5,
        document_ids: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """Dense vector retrieval via ChromaDB."""
        query_emb = self.embedding_service.embed_query(query)
        return self.vector_store.similarity_search(
            query_embedding=query_emb,
            collection_id=collection_id,
            top_k=top_k,
            document_ids=document_ids
        )

    def search_bm25(
        self,
        query: str,
        collection_id: str,
        top_k: int = 5,
        document_ids: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """Sparse BM25 retrieval over documents in collection."""
        all_chunks = self.vector_store.get_all_chunks_in_collection(collection_id)
        if not all_chunks:
            return []

        # Filter by document_ids if provided
        if document_ids:
            all_chunks = [
                c for c in all_chunks
                if c["metadata"].get("document_id") in document_ids
            ]

        if not all_chunks:
            return []

        # Tokenize corpus
        corpus_tokens = [tokenize_for_bm25(c["content"]) for c in all_chunks]
        query_tokens = tokenize_for_bm25(query)
        if not query_tokens:
            return []

        bm25 = BM25Okapi(corpus_tokens)
        doc_scores = bm25.get_scores(query_tokens)

        scored_chunks = []
        for idx, score in enumerate(doc_scores):
            if score > 0.0:
                chunk = dict(all_chunks[idx])
                chunk["score"] = float(score)
                chunk["retrieval_method"] = "bm25"
                scored_chunks.append(chunk)

        # Sort descending
        scored_chunks.sort(key=lambda x: x["score"], reverse=True)
        return scored_chunks[:top_k]

    def hybrid_search(
        self,
        query: str,
        collection_id: str,
        top_k: int = 5,
        document_ids: Optional[List[str]] = None,
        dense_weight: float = 0.6,
        bm25_weight: float = 0.4,
        rrf_k: int = 60
    ) -> List[Dict[str, Any]]:
        """Combine Dense Vector and BM25 search using Reciprocal Rank Fusion (RRF)."""
        fetch_k = max(top_k * 2, 10)
        dense_results = self.search_dense(query, collection_id, top_k=fetch_k, document_ids=document_ids)
        bm25_results = self.search_bm25(query, collection_id, top_k=fetch_k, document_ids=document_ids)

        if not dense_results and not bm25_results:
            return []
        if not dense_results:
            return bm25_results[:top_k]
        if not bm25_results:
            return dense_results[:top_k]

        # Calculate RRF scores
        rrf_scores: Dict[str, float] = {}
        chunks_by_id: Dict[str, Dict[str, Any]] = {}

        for rank, item in enumerate(dense_results):
            cid = item["chunk_id"]
            chunks_by_id[cid] = item
            rrf_scores[cid] = rrf_scores.get(cid, 0.0) + (dense_weight / (rrf_k + rank + 1))

        for rank, item in enumerate(bm25_results):
            cid = item["chunk_id"]
            if cid not in chunks_by_id:
                chunks_by_id[cid] = item
            rrf_scores[cid] = rrf_scores.get(cid, 0.0) + (bm25_weight / (rrf_k + rank + 1))

        # Re-sort chunks by RRF score
        fused = []
        for cid, score in rrf_scores.items():
            item = dict(chunks_by_id[cid])
            item["score"] = score
            item["retrieval_method"] = "hybrid"
            fused.append(item)

        fused.sort(key=lambda x: x["score"], reverse=True)
        return fused[:top_k]

    def retrieve(
        self,
        query: str,
        collection_id: str,
        top_k: int = 5,
        document_ids: Optional[List[str]] = None,
        enable_hybrid: bool = True,
        enable_reranking: bool = True,
        threshold: Optional[float] = None
    ) -> List[Dict[str, Any]]:
        """Main retrieval entry point with hybrid search, re-ranking, and thresholding."""
        logger.info(
            f"Retrieving for query: '{query}' in collection '{collection_id}' "
            f"(hybrid={enable_hybrid}, rerank={enable_reranking}, top_k={top_k})"
        )

        min_sim = threshold if threshold is not None else settings.SIMILARITY_THRESHOLD

        # Candidate retrieval
        fetch_k = top_k * 2 if enable_reranking else top_k
        if enable_hybrid and settings.ENABLE_HYBRID_SEARCH:
            candidates = self.hybrid_search(
                query=query,
                collection_id=collection_id,
                top_k=fetch_k,
                document_ids=document_ids
            )
        else:
            candidates = self.search_dense(
                query=query,
                collection_id=collection_id,
                top_k=fetch_k,
                document_ids=document_ids
            )

        if not candidates:
            return []

        # Optional Re-ranking
        if enable_reranking and settings.ENABLE_RERANKING:
            results = self.reranking_service.rerank(query, candidates, top_k=top_k)
        else:
            results = candidates[:top_k]

        # Apply similarity threshold for dense chunks if applicable
        filtered_results = []
        for res in results:
            # If dense method and score < min_sim, drop if low relevance
            if res.get("retrieval_method") == "dense" and res.get("score", 0.0) < min_sim:
                continue
            filtered_results.append(res)

        logger.info(f"Retrieved {len(filtered_results)} relevant chunks after filtering.")
        return filtered_results


def get_retrieval_service() -> RetrievalService:
    return RetrievalService()
