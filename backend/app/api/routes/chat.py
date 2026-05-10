"""Chat endpoints."""
from fastapi import APIRouter, Depends
from app.api.schemas.request import ChatRequest
from app.api.schemas.response import ChatResponse

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Chat endpoint for Q&A."""
    # TODO: Implement chat logic
    pass


@router.post("/chat/stream")
async def chat_stream(request: ChatRequest):
    """Streaming chat endpoint."""
    # TODO: Implement streaming chat
    pass
