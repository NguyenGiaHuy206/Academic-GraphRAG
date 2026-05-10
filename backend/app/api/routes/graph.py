"""Graph query endpoints."""
from fastapi import APIRouter
from app.api.schemas.graph import GraphQuery, GraphResponse

router = APIRouter()


@router.post("/graph/query", response_model=GraphResponse)
async def query_graph(query: GraphQuery):
    """Query the knowledge graph."""
    # TODO: Implement graph query logic
    pass


@router.get("/graph/subgraph/{entity_id}")
async def get_subgraph(entity_id: str):
    """Get subgraph around an entity."""
    # TODO: Implement subgraph retrieval
    pass
