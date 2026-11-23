from typing import List
import re


def compute_hit_rate(retrieved_chunk_ids: List[str], ground_truth_chunk_ids: List[str], top_k: int = 5) -> float:
    """Hit Rate@K: 1.0 if any ground truth chunk appears in top_k retrieved chunks, else 0.0."""
    top_retrieved = retrieved_chunk_ids[:top_k]
    gt_set = set(ground_truth_chunk_ids)
    for cid in top_retrieved:
        if cid in gt_set:
            return 1.0
    return 0.0


def compute_mrr(retrieved_chunk_ids: List[str], ground_truth_chunk_ids: List[str]) -> float:
    """Mean Reciprocal Rank (MRR): 1 / rank of the first relevant chunk."""
    gt_set = set(ground_truth_chunk_ids)
    for rank, cid in enumerate(retrieved_chunk_ids, start=1):
        if cid in gt_set:
            return 1.0 / rank
    return 0.0


def compute_context_precision(
        retrieved_chunk_ids: List[str],
        ground_truth_chunk_ids: List[str],
        top_k: int = 5) -> float:
    """Precision@K: proportion of top_k retrieved chunks that are relevant."""
    if not retrieved_chunk_ids:
        return 0.0
    top_retrieved = retrieved_chunk_ids[:top_k]
    gt_set = set(ground_truth_chunk_ids)
    relevant_count = sum(1 for cid in top_retrieved if cid in gt_set)
    return relevant_count / len(top_retrieved)


def compute_context_recall(retrieved_chunk_ids: List[str], ground_truth_chunk_ids: List[str], top_k: int = 5) -> float:
    """Recall@K: proportion of ground truth chunks captured in top_k retrieved chunks."""
    if not ground_truth_chunk_ids:
        return 0.0
    top_retrieved = set(retrieved_chunk_ids[:top_k])
    gt_set = set(ground_truth_chunk_ids)
    captured = len(top_retrieved.intersection(gt_set))
    return captured / len(gt_set)


def estimate_faithfulness(answer: str, context_passages: List[str]) -> float:
    """Heuristic lexical grounding check: proportion of answer key terms present in context passages."""
    if not answer or not context_passages:
        return 0.0

    combined_context = " ".join(context_passages).lower()
    # Extract substantive words (len >= 4) from answer
    words = re.findall(r"\b[a-zA-Z]{4,}\b", answer.lower())
    if not words:
        return 1.0

    found_count = sum(1 for w in words if w in combined_context)
    return round(found_count / len(words), 3)
