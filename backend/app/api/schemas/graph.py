"""Graph-related schemas."""
from pydantic import BaseModel
from typing import List, Optional, Dict, Any


class GraphNode(BaseModel):
    """Graph node representation."""
    id: str
    label: str
    node_type: str
    properties: Dict[str, Any]


class GraphEdge(BaseModel):
    """Graph edge representation."""
    source: str
    target: str
    relation_type: str
    properties: Optional[Dict[str, Any]] = None


class GraphQuery(BaseModel):
    """Graph query request."""
    query: str
    max_depth: Optional[int] = 2


class GraphResponse(BaseModel):
    """Graph query response."""
    nodes: List[GraphNode]
    edges: List[GraphEdge]
