"""Retrieval endpoints."""
from fastapi import APIRouter
from typing import List

try:
    from app.api.schemas.request import RetrievalRequest
    from app.api.schemas.response import RetrievalResult
    from app.retrieval.hybrid_retriever import HybridRetriever
    from app.retrieval.vector_retriever import VectorRetriever
    from app.retrieval.graph_retriever import GraphRetriever
except ImportError:
    from backend.app.api.schemas.request import RetrievalRequest
    from backend.app.api.schemas.response import RetrievalResult
    from backend.app.retrieval.hybrid_retriever import HybridRetriever
    from backend.app.retrieval.vector_retriever import VectorRetriever
    from backend.app.retrieval.graph_retriever import GraphRetriever

router = APIRouter()


@router.post("/retrieve", response_model=List[RetrievalResult])
async def retrieve(request: RetrievalRequest) -> List[RetrievalResult]:
    """Retrieve relevant documents."""
    if request.retrieval_type == "vector":
        results = await VectorRetriever().retrieve(request.query, request.top_k)
    elif request.retrieval_type == "graph":
        results = await GraphRetriever().retrieve(request.query, request.top_k)
    else:
        results = await HybridRetriever().retrieve(request.query, request.top_k)

    return [
        RetrievalResult(
            content=result.get("content") or result.get("text") or "",
            source=str(result.get("paper_id") or result.get("id") or result.get("source", "")),
            score=float(result.get("score", 0.0) or 0.0),
            metadata=result.get("metadata") or result,
        )
        for result in results
    ]
