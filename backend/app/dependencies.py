"""FastAPI dependencies."""
from typing import AsyncGenerator

try:
    from app.config import settings
    from app.graph.neo4j_client import Neo4jClient
    from app.llm.llm_client import LLMClient
    from app.vectorstore.qdrant_client import QdrantClient
except ImportError:
    from backend.app.config import settings
    from backend.app.graph.neo4j_client import Neo4jClient
    from backend.app.llm.llm_client import LLMClient
    from backend.app.vectorstore.qdrant_client import QdrantClient


async def get_db_session() -> AsyncGenerator:
    """Get database session dependency."""
    client = Neo4jClient(settings.neo4j_uri, settings.neo4j_user, settings.neo4j_password)
    try:
        yield client
    finally:
        client.close()


async def get_vector_store() -> AsyncGenerator:
    """Get vector store dependency."""
    yield QdrantClient(settings.qdrant_url, settings.qdrant_api_key)


async def get_llm_client() -> AsyncGenerator:
    """Get LLM client dependency."""
    yield LLMClient(
        api_key=settings.openai_api_key,
        model=settings.openai_model,
        temperature=settings.openai_temperature,
    )
