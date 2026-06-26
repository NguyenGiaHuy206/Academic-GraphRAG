"""Generate citation paths for visualization."""
from typing import List, Dict, Any

try:
    from app.graph.graph_queries import find_shortest_path, load_graph
except ImportError:
    from backend.app.graph.graph_queries import find_shortest_path, load_graph


class CitationPaths:
    """Generate citation paths and traces."""

    async def get_citation_path(self, source_paper: str, target_paper: str) -> List[Dict[str, Any]]:
        """Get citation path between papers."""
        path = await find_shortest_path(source_paper, target_paper)
        return [
            {"paper_id": paper_id, "step": index}
            for index, paper_id in enumerate(path)
        ]

    async def get_citation_context(self, paper_id: str) -> Dict[str, Any]:
        """Get citation context for a paper."""
        graph = load_graph()
        outgoing = [
            edge for edge in graph.get("edges", [])
            if edge.get("source") == paper_id and edge.get("relation_type") == "CITES"
        ]
        incoming = [
            edge for edge in graph.get("edges", [])
            if edge.get("target") == paper_id and edge.get("relation_type") == "CITES"
        ]
        return {
            "paper_id": paper_id,
            "references": outgoing,
            "cited_by": incoming,
            "reference_count": len(outgoing),
            "cited_by_count": len(incoming),
        }
