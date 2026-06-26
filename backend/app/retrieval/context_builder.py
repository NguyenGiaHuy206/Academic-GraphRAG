"""Build context from retrieved documents."""
from typing import List, Dict, Any

try:
    from app.utils.tokenizer import Tokenizer
except ImportError:
    from backend.app.utils.tokenizer import Tokenizer


class ContextBuilder:
    """Build context from retrieved documents."""

    def __init__(self):
        self.tokenizer = Tokenizer()

    async def build_context(self, documents: List[Dict[str, Any]], max_tokens: int = 2000) -> str:
        """Build context string from documents."""
        parts = []
        token_count = 0
        for index, document in enumerate(documents, start=1):
            text = (
                document.get("content")
                or document.get("text")
                or document.get("abstract")
                or ""
            ).strip()
            if not text:
                continue
            metadata = document.get("metadata") if isinstance(document.get("metadata"), dict) else {}
            title = (
                document.get("title")
                or metadata.get("title")
                or document.get("source")
                or document.get("paper_id")
                or "Unknown source"
            )
            source_id = document.get("paper_id") or document.get("id") or f"source-{index}"
            url = document.get("pdf_url") or metadata.get("pdf_url") or ""
            url_line = f"\nURL: {url}" if url else ""
            block = f"[{index}] {title} ({source_id}){url_line}\n{text}"
            block_tokens = self.tokenizer.count_tokens(block)
            if token_count and token_count + block_tokens > max_tokens:
                break
            parts.append(block)
            token_count += block_tokens
        return "\n\n".join(parts)

    async def build_context_with_graph(self, query: str, documents: List[Dict[str, Any]], graph_data: Dict[str, Any]) -> str:
        """Build context combining documents and graph."""
        context = await self.build_context(documents)
        graph_summary = self._summarize_graph(graph_data)
        if graph_summary:
            return f"{context}\n\nGraph evidence for query '{query}':\n{graph_summary}".strip()
        return context

    def _summarize_graph(self, graph_data: Dict[str, Any]) -> str:
        nodes = graph_data.get("nodes", [])[:20]
        edges = graph_data.get("edges", [])[:30]
        node_lines = [
            f"- Node {node.get('id')}: {node.get('label', node.get('id'))} ({node.get('node_type', 'Unknown')})"
            for node in nodes
        ]
        edge_lines = [
            f"- {edge.get('source')} -[{edge.get('relation_type')}]-> {edge.get('target')}"
            for edge in edges
        ]
        return "\n".join(node_lines + edge_lines)
