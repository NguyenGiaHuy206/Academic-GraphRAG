"""Compare retrieval results."""
from typing import Dict, Any, List


async def compare_results(rag_results: List[Dict[str, Any]], graphrag_results: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Compare RAG and GraphRAG results."""
    rag_average = _average_metric(rag_results, "answer_overlap")
    graphrag_average = _average_metric(graphrag_results, "answer_overlap")
    return {
        "rag_average_answer_overlap": rag_average,
        "graphrag_average_answer_overlap": graphrag_average,
        "winner": "graphrag" if graphrag_average > rag_average else "rag" if rag_average > graphrag_average else "tie",
        "delta": graphrag_average - rag_average,
    }


def _average_metric(results: List[Dict[str, Any]], key: str) -> float:
    if not results:
        return 0.0
    return sum(float(item.get(key, 0.0) or 0.0) for item in results) / len(results)
