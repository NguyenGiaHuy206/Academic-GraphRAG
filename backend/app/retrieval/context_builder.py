"""Build context from retrieved documents."""
from typing import List, Dict, Any


class ContextBuilder:
    """Build context from retrieved documents."""

    async def build_context(self, documents: List[Dict[str, Any]], max_tokens: int = 2000) -> str:
        """Build context string from documents."""
        # TODO: Implement context building
        pass

    async def build_context_with_graph(self, query: str, documents: List[Dict[str, Any]], graph_data: Dict[str, Any]) -> str:
        """Build context combining documents and graph."""
        # TODO: Implement context building with graph
        pass
