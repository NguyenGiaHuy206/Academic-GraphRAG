"""Vector-based retrieval."""
from typing import List, Dict, Any

try:
    from app.vectorstore.semantic_search import semantic_search
except ImportError:
    from backend.app.vectorstore.semantic_search import semantic_search


class VectorRetriever:
    """Retrieve documents using vector similarity."""

    async def retrieve(self, query: str, top_k: int = 10) -> List[Dict[str, Any]]:
        """Retrieve top-k documents for query."""
        return await semantic_search(query, top_k=top_k)

    async def batch_retrieve(self, queries: List[str], top_k: int = 10) -> List[List[Dict[str, Any]]]:
        """Retrieve for multiple queries."""
        return [
            await self.retrieve(query, top_k=top_k)
            for query in queries
        ]
