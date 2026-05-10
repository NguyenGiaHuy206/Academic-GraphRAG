"""Hybrid retrieval combining vector and graph."""
from typing import List, Dict, Any
from app.retrieval.vector_retriever import VectorRetriever
from app.retrieval.graph_retriever import GraphRetriever


class HybridRetriever:
    """Hybrid retrieval combining vector and graph methods."""

    def __init__(self):
        self.vector_retriever = VectorRetriever()
        self.graph_retriever = GraphRetriever()

    async def retrieve(self, query: str, top_k: int = 10, vector_weight: float = 0.5) -> List[Dict[str, Any]]:
        """Retrieve using hybrid method."""
        # TODO: Implement hybrid retrieval
        pass
