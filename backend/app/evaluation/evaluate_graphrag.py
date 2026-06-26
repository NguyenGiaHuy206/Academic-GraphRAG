"""Evaluate GraphRAG system."""
from typing import Dict, Any, List

try:
    from app.retrieval.hybrid_retriever import HybridRetriever
except ImportError:
    from backend.app.retrieval.hybrid_retriever import HybridRetriever


async def evaluate_graphrag(questions: List[str], expected_answers: List[str]) -> Dict[str, Any]:
    """Evaluate GraphRAG system performance."""
    retriever = HybridRetriever()
    results = []
    for question, expected in zip(questions, expected_answers):
        retrieved = await retriever.retrieve(question, top_k=5)
        text = " ".join(
            item.get("content") or item.get("text") or ""
            for item in retrieved
        ).lower()
        expected_terms = set(expected.lower().split())
        overlap = len(expected_terms.intersection(text.split())) / max(len(expected_terms), 1)
        results.append({
            "question": question,
            "expected_answer": expected,
            "retrieved_count": len(retrieved),
            "answer_overlap": overlap,
        })
    average_overlap = sum(item["answer_overlap"] for item in results) / max(len(results), 1)
    return {"system": "graphrag", "average_answer_overlap": average_overlap, "results": results}
