"""FastAPI dependencies."""
from typing import AsyncGenerator
from app.config import settings


async def get_db_session() -> AsyncGenerator:
    """Get database session dependency."""
    # TODO: Implement database session management
    yield


async def get_vector_store() -> AsyncGenerator:
    """Get vector store dependency."""
    # TODO: Implement vector store connection
    yield


async def get_llm_client() -> AsyncGenerator:
    """Get LLM client dependency."""
    # TODO: Implement LLM client initialization
    yield
