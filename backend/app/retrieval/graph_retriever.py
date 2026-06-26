"""Graph-based retrieval."""
import json
from pathlib import Path
from typing import List, Dict, Any

try:
    from app.graph.graph_queries import find_related_papers, get_similar_entities
except ImportError:
    from backend.app.graph.graph_queries import find_related_papers, get_similar_entities


class GraphRetriever:
    """Retrieve information using graph queries."""

    def __init__(self, papers_path: str = "data/processed/full_papers.jsonl"):
        self.papers_path = papers_path

    async def retrieve(self, query: str, top_k: int = 10) -> List[Dict[str, Any]]:
        """Retrieve using graph traversal."""
        query_terms = set(query.lower().split())
        results = []
        for paper in self._load_papers():
            searchable = " ".join([
                paper.get("title", ""),
                paper.get("abstract", ""),
                " ".join(paper.get("concepts", []) or []),
            ]).lower()
            if not searchable:
                continue
            overlap = query_terms.intersection(searchable.split())
            if not overlap:
                continue
            score = len(overlap) / max(len(query_terms), 1)
            results.append({
                "id": paper.get("id"),
                "paper_id": paper.get("id"),
                "title": paper.get("title", ""),
                "content": paper.get("abstract") or paper.get("full_text", "")[:1000],
                "text": paper.get("abstract") or paper.get("full_text", "")[:1000],
                "source": paper.get("source", "graph"),
                "score": score,
                "retrieval_type": "graph",
                "metadata": {
                    "authors": paper.get("authors", []),
                    "concepts": paper.get("concepts", []),
                    "year": paper.get("year"),
                    "pdf_url": paper.get("pdf_url", ""),
                },
            })
        return sorted(results, key=lambda item: item["score"], reverse=True)[:top_k]

    async def retrieve_context(self, entity_id: str, depth: int = 2) -> Dict[str, Any]:
        """Retrieve context around an entity."""
        return {
            "entity_id": entity_id,
            "neighbors": await get_similar_entities(entity_id, limit=max(depth * 10, 10)),
            "related_papers": await find_related_papers(entity_id, limit=10),
        }

    def _load_papers(self) -> List[Dict[str, Any]]:
        path = Path(self.papers_path)
        if not path.exists():
            return []
        with open(path, "r", encoding="utf-8") as f:
            return [json.loads(line) for line in f if line.strip()]
