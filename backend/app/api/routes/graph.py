"""Graph query endpoints."""
from fastapi import APIRouter

try:
    from app.api.schemas.graph import GraphQuery, GraphResponse
    from app.graph.graph_queries import load_graph
    from app.graph.graph_traversal import GraphTraversal
except ImportError:
    from backend.app.api.schemas.graph import GraphQuery, GraphResponse
    from backend.app.graph.graph_queries import load_graph
    from backend.app.graph.graph_traversal import GraphTraversal

router = APIRouter()


@router.post("/graph/query", response_model=GraphResponse)
async def query_graph(query: GraphQuery):
    """Query the knowledge graph."""
    graph = load_graph()
    terms = set(query.query.lower().split())
    nodes = [
        node for node in graph.get("nodes", [])
        if terms.intersection(
            f"{node.get('label', '')} {' '.join(str(v) for v in node.get('properties', {}).values())}".lower().split()
        )
    ]
    node_ids = {node.get("id") for node in nodes}
    edges = [
        edge for edge in graph.get("edges", [])
        if edge.get("source") in node_ids or edge.get("target") in node_ids
    ]
    return GraphResponse(nodes=nodes, edges=edges)


@router.get("/graph/subgraph/{entity_id}")
async def get_subgraph(entity_id: str):
    """Get subgraph around an entity."""
    graph = load_graph()
    neighbor_ids = {
        item["id"]
        for item in await GraphTraversal(graph).get_neighbors(entity_id, depth=2)
    }
    neighbor_ids.add(entity_id)
    return {
        "nodes": [
            node for node in graph.get("nodes", [])
            if node.get("id") in neighbor_ids
        ],
        "edges": [
            edge for edge in graph.get("edges", [])
            if edge.get("source") in neighbor_ids and edge.get("target") in neighbor_ids
        ],
    }
