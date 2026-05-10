"""Request schemas."""
from pydantic import BaseModel
from typing import Optional, List


class ChatRequest(BaseModel):
    """Chat request schema."""
    query: str
    context_limit: Optional[int] = 10
    include_citations: Optional[bool] = True


class RetrievalRequest(BaseModel):
    """Retrieval request schema."""
    query: str
    top_k: Optional[int] = 10
    retrieval_type: Optional[str] = "hybrid"
