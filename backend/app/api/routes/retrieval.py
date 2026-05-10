"""Retrieval endpoints."""
from fastapi import APIRouter
from typing import List
from app.api.schemas.response import RetrievalResult

router = APIRouter()


@router.post("/retrieve")
async def retrieve(query: str, top_k: int = 10) -> List[RetrievalResult]:
    """Retrieve relevant documents."""
    # TODO: Implement retrieval logic
    pass
