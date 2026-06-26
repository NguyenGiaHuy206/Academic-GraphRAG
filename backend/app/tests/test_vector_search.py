"""Test vector search."""
import asyncio

from backend.app.retrieval import vector_retriever as vector_module
from backend.app.retrieval.vector_retriever import VectorRetriever


def test_vector_search_basic(monkeypatch):
    """Test basic vector search."""
    async def fake_semantic_search(query: str, top_k: int = 10):
        return [{"chunk_id": "c1", "text": query, "score": 0.9}]

    monkeypatch.setattr(vector_module, "semantic_search", fake_semantic_search)

    results = asyncio.run(
        VectorRetriever().retrieve("graph rag", top_k=1)
    )

    assert results == [{"chunk_id": "c1", "text": "graph rag", "score": 0.9}]


def test_vector_search_with_filters(monkeypatch):
    """Test vector search with filters."""
    async def fake_semantic_search(query: str, top_k: int = 10):
        return [{"chunk_id": f"c{index}", "score": 1.0 / index} for index in range(1, top_k + 1)]

    monkeypatch.setattr(vector_module, "semantic_search", fake_semantic_search)

    results = asyncio.run(
        VectorRetriever().batch_retrieve(["q1", "q2"], top_k=2)
    )

    assert len(results) == 2
    assert [item["chunk_id"] for item in results[0]] == ["c1", "c2"]
