"""Evaluation metrics."""
from typing import List, Dict, Any


def _item_key(item: Dict[str, Any]) -> str:
    return str(
        item.get("id")
        or item.get("chunk_id")
        or item.get("paper_id")
        or item.get("source")
        or item.get("content")
        or item
    )


def calculate_precision(retrieved: List[Dict[str, Any]], relevant: List[Dict[str, Any]]) -> float:
    """Calculate precision metric."""
    if not retrieved:
        return 0.0
    relevant_keys = {_item_key(item) for item in relevant}
    hits = sum(1 for item in retrieved if _item_key(item) in relevant_keys)
    return hits / len(retrieved)


def calculate_recall(retrieved: List[Dict[str, Any]], relevant: List[Dict[str, Any]]) -> float:
    """Calculate recall metric."""
    if not relevant:
        return 0.0
    retrieved_keys = {_item_key(item) for item in retrieved}
    hits = sum(1 for item in relevant if _item_key(item) in retrieved_keys)
    return hits / len(relevant)


def calculate_f1(precision: float, recall: float) -> float:
    """Calculate F1 score."""
    if precision + recall == 0:
        return 0.0
    return 2 * precision * recall / (precision + recall)
