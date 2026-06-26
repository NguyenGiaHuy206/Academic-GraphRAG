"""Test hybrid retrieval."""
import asyncio
import pytest

from backend.app.retrieval.hybrid_retriever import HybridRetriever


class FakeRetriever:
    def __init__(self, results):
        self.results = results

    async def retrieve(self, query: str, top_k: int = 10):
        return self.results[:top_k]


def test_hybrid_retrieval_basic():
    """Test basic hybrid retrieval."""
    retriever = HybridRetriever(
        vector_retriever=FakeRetriever([
            {"chunk_id": "c1", "text": "vector", "score": 0.8},
        ]),
        graph_retriever=FakeRetriever([
            {"chunk_id": "c2", "text": "graph", "score": 0.6},
        ]),
    )

    results = asyncio.run(
        retriever.retrieve("rag", top_k=2, vector_weight=0.5)
    )

    assert [result["chunk_id"] for result in results] == ["c1", "c2"]
    assert results[0]["retrieval_sources"] == ["vector"]


def test_hybrid_retrieval_weights():
    """Test hybrid retrieval with different weights."""
    retriever = HybridRetriever(
        vector_retriever=FakeRetriever([
            {"chunk_id": "shared", "text": "vector", "score": 1.0},
        ]),
        graph_retriever=FakeRetriever([
            {"chunk_id": "shared", "text": "graph", "score": 0.5},
        ]),
    )

    results = asyncio.run(
        retriever.retrieve("rag", top_k=1, vector_weight=0.8)
    )

    assert results[0]["chunk_id"] == "shared"
    assert results[0]["score"] == pytest.approx(0.9)
    assert set(results[0]["retrieval_sources"]) == {"vector", "graph"}
