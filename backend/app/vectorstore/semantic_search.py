"""Semantic search utilities."""
from typing import List, Dict, Any
import numpy as np

try:
    from app.config import settings
    from app.embeddings.embedding_model import EmbeddingModel
    from app.vectorstore.qdrant_client import QdrantClient
except ImportError:
    from backend.app.config import settings
    from backend.app.embeddings.embedding_model import EmbeddingModel
    from backend.app.vectorstore.qdrant_client import QdrantClient


_EMBEDDING_MODEL = None
_QDRANT_CLIENT = None


def get_embedding_model() -> EmbeddingModel:
    """Return a process-local cached embedding model."""
    global _EMBEDDING_MODEL
    if _EMBEDDING_MODEL is None:
        _EMBEDDING_MODEL = EmbeddingModel(settings.embedding_model)
    return _EMBEDDING_MODEL


def get_qdrant_client() -> QdrantClient:
    """Return a process-local cached Qdrant client."""
    global _QDRANT_CLIENT
    if _QDRANT_CLIENT is None:
        _QDRANT_CLIENT = QdrantClient(
            url=settings.qdrant_url,
            api_key=settings.qdrant_api_key
        )
    return _QDRANT_CLIENT


async def semantic_search(query: str, top_k: int = 10) -> List[Dict[str, Any]]:
    """Perform semantic search on documents."""
    model = get_embedding_model()
    query_vector = model.embed(query)
    return await similarity_search(query_vector, top_k=top_k)


async def similarity_search(
    query_vector: np.ndarray,
    top_k: int = 10,
    collection: str = "paper_chunks"
) -> List[Dict[str, Any]]:
    """Search for similar vectors."""
    client = get_qdrant_client()
    return client.search(collection, query_vector, limit=top_k)
