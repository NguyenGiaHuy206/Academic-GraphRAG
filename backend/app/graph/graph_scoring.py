"""Graph scoring and ranking."""
from typing import Dict, Any, List
import numpy as np


class GraphScorer:
    """Score and rank nodes in graph."""

    def __init__(self, graph: Dict[str, Any] = None):
        self.graph = graph or {"nodes": [], "edges": []}
        self.adjacency = self._build_adjacency(self.graph.get("edges", []))

    async def pagerank(self, damping_factor: float = 0.85) -> Dict[str, float]:
        """Calculate PageRank scores."""
        nodes = {node.get("id") for node in self.graph.get("nodes", []) if node.get("id")}
        for source, targets in self.adjacency.items():
            nodes.add(source)
            nodes.update(targets)
        if not nodes:
            return {}

        scores = {node: 1.0 / len(nodes) for node in nodes}
        for _ in range(30):
            new_scores = {node: (1 - damping_factor) / len(nodes) for node in nodes}
            for node in nodes:
                neighbors = self.adjacency.get(node, [])
                if not neighbors:
                    continue
                share = scores[node] / len(neighbors)
                for neighbor in neighbors:
                    new_scores[neighbor] += damping_factor * share
            scores = new_scores
        return scores

    async def centrality_score(self, node_id: str) -> float:
        """Calculate centrality score for a node."""
        total_nodes = max(len(self.adjacency), 1)
        return len(self.adjacency.get(node_id, [])) / total_nodes

    async def relevance_score(self, node_id: str, query: str) -> float:
        """Calculate relevance score."""
        query_terms = set(str(query).lower().split())
        node = next(
            (item for item in self.graph.get("nodes", []) if item.get("id") == node_id),
            {},
        )
        text = " ".join([
            str(node.get("label", "")),
            " ".join(str(value) for value in node.get("properties", {}).values()),
        ]).lower()
        if not query_terms:
            return 0.0
        return len(query_terms.intersection(text.split())) / len(query_terms)

    def _build_adjacency(self, edges: List[Dict[str, Any]]) -> Dict[str, List[str]]:
        adjacency: Dict[str, List[str]] = {}
        for edge in edges:
            source = edge.get("source")
            target = edge.get("target")
            if source and target:
                adjacency.setdefault(source, []).append(target)
                adjacency.setdefault(target, []).append(source)
        return adjacency
