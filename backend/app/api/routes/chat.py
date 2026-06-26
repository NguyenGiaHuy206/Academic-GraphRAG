"""Chat endpoints."""
from fastapi import APIRouter

try:
    from app.api.schemas.request import ChatRequest
    from app.api.schemas.response import ChatResponse
    from app.llm.answer_generator import AnswerGenerator
    from app.retrieval.context_builder import ContextBuilder
    from app.retrieval.hybrid_retriever import HybridRetriever
except ImportError:
    from backend.app.api.schemas.request import ChatRequest
    from backend.app.api.schemas.response import ChatResponse
    from backend.app.llm.answer_generator import AnswerGenerator
    from backend.app.retrieval.context_builder import ContextBuilder
    from backend.app.retrieval.hybrid_retriever import HybridRetriever

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Chat endpoint for Q&A."""
    documents = await HybridRetriever().retrieve(
        request.query,
        top_k=request.context_limit or 10,
    )
    context = await ContextBuilder().build_context(documents)
    answer = await AnswerGenerator().generate_answer_with_citations(
        request.query,
        context,
        documents,
    )
    return ChatResponse(
        answer=answer["answer"],
        citations=answer.get("citations", []),
        confidence=float(answer.get("confidence", 0.0)),
        reasoning=answer.get("reasoning"),
    )


@router.post("/chat/stream")
async def chat_stream(request: ChatRequest):
    """Streaming chat endpoint."""
    return await chat(request)
