"""Serialize graph for visualization."""
from typing import Dict, Any, List

try:
    from app.graph.graph_queries import load_graph
    from app.graph.graph_traversal import GraphTraversal
except ImportError:
    from backend.app.graph.graph_queries import load_graph
    from backend.app.graph.graph_traversal import GraphTraversal


class GraphSerializer:
    """Serialize graph data for frontend visualization."""

    async def serialize_graph(self, nodes: List[Dict[str, Any]], edges: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Serialize graph to JSON format."""
        return {
            "nodes": [self._serialize_node(node) for node in nodes],
            "edges": [self._serialize_edge(edge) for edge in edges],
        }

    async def serialize_subgraph(self, root_id: str, depth: int = 2) -> Dict[str, Any]:
        """Serialize subgraph around a node."""
        graph = load_graph()
        neighbor_ids = {
            item["id"]
            for item in await GraphTraversal(graph).get_neighbors(root_id, depth=depth)
        }
        neighbor_ids.add(root_id)
        nodes = [
            node for node in graph.get("nodes", [])
            if node.get("id") in neighbor_ids
        ]
        edges = [
            edge for edge in graph.get("edges", [])
            if edge.get("source") in neighbor_ids and edge.get("target") in neighbor_ids
        ]
        return await self.serialize_graph(nodes, edges)

    def _serialize_node(self, node: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "id": str(node.get("id")),
            "label": node.get("label") or str(node.get("id")),
            "type": node.get("node_type") or node.get("type") or "Unknown",
            "properties": node.get("properties", {}),
        }

    def _serialize_edge(self, edge: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "id": f"{edge.get('source')}->{edge.get('target')}:{edge.get('relation_type')}",
            "source": str(edge.get("source")),
            "target": str(edge.get("target")),
            "type": edge.get("relation_type") or edge.get("type") or "RELATED_TO",
            "properties": edge.get("properties", {}),
        }
