"""Response schemas."""
from pydantic import BaseModel
from typing import List, Optional, Dict, Any


class Citation(BaseModel):
    """Citation information."""
    source: str
    title: str
    url: Optional[str] = None
    relevance: float


class ChatResponse(BaseModel):
    """Chat response schema."""
    answer: str
    citations: List[Citation]
    confidence: float
    reasoning: Optional[str] = None


class RetrievalResult(BaseModel):
    """Single retrieval result."""
    content: str
    source: str
    score: float
    metadata: Optional[Dict[str, Any]] = None
