"""Hybrid retrieval combining vector and graph."""
from typing import List, Dict, Any

try:
    from app.retrieval.vector_retriever import VectorRetriever
    from app.retrieval.graph_retriever import GraphRetriever
except ImportError:
    from backend.app.retrieval.vector_retriever import VectorRetriever
    from backend.app.retrieval.graph_retriever import GraphRetriever


class HybridRetriever:
    """Hybrid retrieval combining vector and graph methods."""

    def __init__(self, vector_retriever=None, graph_retriever=None):
        self.vector_retriever = vector_retriever or VectorRetriever()
        self.graph_retriever = graph_retriever or GraphRetriever()

    async def retrieve(self, query: str, top_k: int = 10, vector_weight: float = 0.5) -> List[Dict[str, Any]]:
        """Retrieve using hybrid method."""
        vector_weight = min(max(vector_weight, 0.0), 1.0)
        graph_weight = 1.0 - vector_weight

        vector_results = await self._safe_retrieve(self.vector_retriever, query, top_k)
        graph_results = await self._safe_retrieve(self.graph_retriever, query, top_k)

        merged: Dict[str, Dict[str, Any]] = {}
        self._merge_results(merged, vector_results, vector_weight, "vector")
        self._merge_results(merged, graph_results, graph_weight, "graph")

        ranked = sorted(
            merged.values(),
            key=lambda item: item.get("score", 0.0),
            reverse=True,
        )
        return ranked[:top_k]

    async def _safe_retrieve(self, retriever, query: str, top_k: int) -> List[Dict[str, Any]]:
        try:
            results = await retriever.retrieve(query, top_k=top_k)
        except (ImportError, ValueError, ConnectionError, RuntimeError):
            return []
        return results or []

    def _merge_results(
        self,
        merged: Dict[str, Dict[str, Any]],
        results: List[Dict[str, Any]],
        weight: float,
        source: str,
    ):
        for result in results:
            result_id = str(
                result.get("chunk_id")
                or result.get("paper_id")
                or result.get("id")
                or result.get("source_id")
                or result.get("text")
            )
            if not result_id:
                continue
            weighted_score = float(result.get("score", 0.0) or 0.0) * weight
            if result_id not in merged:
                item = dict(result)
                item["score"] = weighted_score
                item["retrieval_sources"] = [source]
                merged[result_id] = item
            else:
                merged[result_id]["score"] += weighted_score
                merged[result_id].setdefault("retrieval_sources", []).append(source)
