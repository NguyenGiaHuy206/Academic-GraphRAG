"""Graph traversal utilities."""
from collections import deque
from typing import List, Dict, Any, Optional, Set


class GraphTraversal:
    """Graph traversal methods."""

    def __init__(self, graph: Optional[Dict[str, Any]] = None, max_depth: int = 5):
        self.max_depth = max_depth
        self.graph = graph or {"nodes": [], "edges": []}
        self.adjacency = self._build_adjacency(self.graph.get("edges", []))

    async def bfs(self, start_id: str, target_id: Optional[str] = None) -> Dict[str, Any]:
        """Breadth-first search traversal."""
        visited: Set[str] = set()
        queue = deque([(start_id, [start_id], 0)])
        order = []

        while queue:
            node_id, path, depth = queue.popleft()
            if node_id in visited or depth > self.max_depth:
                continue
            visited.add(node_id)
            order.append(node_id)
            if target_id and node_id == target_id:
                return {"found": True, "path": path, "visited": order}
            for neighbor in self.adjacency.get(node_id, []):
                if neighbor not in visited:
                    queue.append((neighbor, path + [neighbor], depth + 1))

        return {"found": target_id is None, "path": order if target_id is None else [], "visited": order}

    async def dfs(self, start_id: str, target_id: Optional[str] = None) -> Dict[str, Any]:
        """Depth-first search traversal."""
        visited: Set[str] = set()
        order = []

        def visit(node_id: str, path: List[str], depth: int) -> Optional[List[str]]:
            if node_id in visited or depth > self.max_depth:
                return None
            visited.add(node_id)
            order.append(node_id)
            if target_id and node_id == target_id:
                return path
            for neighbor in self.adjacency.get(node_id, []):
                found = visit(neighbor, path + [neighbor], depth + 1)
                if found:
                    return found
            return None

        found_path = visit(start_id, [start_id], 0)
        return {
            "found": found_path is not None or target_id is None,
            "path": found_path or (order if target_id is None else []),
            "visited": order,
        }

    async def get_neighbors(self, node_id: str, depth: int = 1) -> List[Dict[str, Any]]:
        """Get neighbors of a node."""
        depth = min(depth, self.max_depth)
        queue = deque([(node_id, 0)])
        visited = {node_id}
        neighbors = []

        while queue:
            current, current_depth = queue.popleft()
            if current_depth >= depth:
                continue
            for neighbor in self.adjacency.get(current, []):
                if neighbor in visited:
                    continue
                visited.add(neighbor)
                neighbors.append({"id": neighbor, "depth": current_depth + 1})
                queue.append((neighbor, current_depth + 1))

        return neighbors

    def _build_adjacency(self, edges: List[Dict[str, Any]]) -> Dict[str, List[str]]:
        adjacency: Dict[str, List[str]] = {}
        for edge in edges:
            source = edge.get("source")
            target = edge.get("target")
            if not source or not target:
                continue
            adjacency.setdefault(source, []).append(target)
            adjacency.setdefault(target, []).append(source)
        return adjacency
