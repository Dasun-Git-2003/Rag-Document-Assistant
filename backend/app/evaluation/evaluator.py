import time
from typing import List, Dict, Any
from backend.app.evaluation.metrics import (
    compute_hit_rate, compute_mrr, compute_context_precision,
    compute_context_recall, estimate_faithfulness
)
from backend.app.services.retrieval_service import get_retrieval_service

class RAGEvaluator:
    def __init__(self):
        self.retriever = get_retrieval_service()

    def evaluate_retrieval(
        self,
        test_cases: List[Dict[str, Any]],
        collection_id: str = "default",
        top_k: int = 5,
        enable_hybrid: bool = True,
        enable_reranking: bool = True
    ) -> Dict[str, Any]:
        """Run evaluation over a test set with query, expected_chunk_ids, expected_text."""
        total_hit_rate = 0.0
        total_mrr = 0.0
        total_precision = 0.0
        total_recall = 0.0
        latencies = []

        for case in test_cases:
            query = case["query"]
            gt_ids = case.get("ground_truth_chunk_ids", [])

            t0 = time.time()
            results = self.retriever.retrieve(
                query=query,
                collection_id=collection_id,
                top_k=top_k,
                enable_hybrid=enable_hybrid,
                enable_reranking=enable_reranking
            )
            latencies.append((time.time() - t0) * 1000.0)

            retrieved_ids = [r["chunk_id"] for r in results]

            total_hit_rate += compute_hit_rate(retrieved_ids, gt_ids, top_k=top_k)
            total_mrr += compute_mrr(retrieved_ids, gt_ids)
            total_precision += compute_context_precision(retrieved_ids, gt_ids, top_k=top_k)
            total_recall += compute_context_recall(retrieved_ids, gt_ids, top_k=top_k)

        n = len(test_cases) if test_cases else 1
        return {
            "num_test_cases": len(test_cases),
            "hit_rate_at_k": round(total_hit_rate / n, 4),
            "mrr": round(total_mrr / n, 4),
            "context_precision_at_k": round(total_precision / n, 4),
            "context_recall_at_k": round(total_recall / n, 4),
            "avg_latency_ms": round(sum(latencies) / len(latencies), 2) if latencies else 0.0
        }
