"""Graph query utilities."""
import json
from pathlib import Path
from typing import List, Dict, Any

try:
    from app.graph.graph_traversal import GraphTraversal
    from app.graph.graph_scoring import GraphScorer
except ImportError:
    from backend.app.graph.graph_traversal import GraphTraversal
    from backend.app.graph.graph_scoring import GraphScorer


GRAPH_PATH = Path("data/processed/knowledge_graph.json")


def load_graph(path: Path = GRAPH_PATH) -> Dict[str, Any]:
    if not path.exists():
        return {"nodes": [], "edges": []}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


async def find_shortest_path(start_id: str, end_id: str, max_length: int = 5) -> List[str]:
    """Find shortest path between two entities."""
    result = await GraphTraversal(load_graph(), max_depth=max_length).bfs(start_id, end_id)
    return result.get("path", [])


async def get_similar_entities(entity_id: str, limit: int = 10) -> List[Dict[str, Any]]:
    """Get entities similar to the given entity."""
    graph = load_graph()
    traversal = GraphTraversal(graph)
    neighbors = await traversal.get_neighbors(entity_id, depth=2)
    return neighbors[:limit]


async def find_related_papers(paper_id: str, limit: int = 10) -> List[Dict[str, Any]]:
    """Find papers related to the given paper."""
    graph = load_graph()
    scorer = GraphScorer(graph)
    neighbors = await GraphTraversal(graph).get_neighbors(paper_id, depth=2)
    related = []
    node_map = {node.get("id"): node for node in graph.get("nodes", [])}
    for neighbor in neighbors:
        node = node_map.get(neighbor["id"], {})
        if node.get("node_type") == "Paper" and neighbor["id"] != paper_id:
            related.append({
                "id": neighbor["id"],
                "title": node.get("label", neighbor["id"]),
                "score": await scorer.centrality_score(neighbor["id"]),
            })
    return sorted(related, key=lambda item: item["score"], reverse=True)[:limit]
