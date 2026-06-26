"""Test graph queries."""
import asyncio

from backend.app.graph.graph_scoring import GraphScorer
from backend.app.graph.graph_traversal import GraphTraversal


GRAPH = {
    "nodes": [
        {"id": "paper:a", "label": "Paper A", "node_type": "Paper", "properties": {}},
        {"id": "paper:b", "label": "Paper B", "node_type": "Paper", "properties": {}},
        {"id": "concept:rag", "label": "RAG", "node_type": "Concept", "properties": {}},
    ],
    "edges": [
        {"source": "paper:a", "target": "concept:rag", "relation_type": "HAS_TOPIC"},
        {"source": "paper:b", "target": "concept:rag", "relation_type": "HAS_TOPIC"},
    ],
}


def test_graph_query_basic():
    """Test basic graph query."""
    result = asyncio.run(
        GraphTraversal(GRAPH, max_depth=3).bfs("paper:a", "paper:b")
    )

    assert result["found"] is True
    assert result["path"] == ["paper:a", "concept:rag", "paper:b"]


def test_graph_traversal():
    """Test graph traversal."""
    neighbors = asyncio.run(
        GraphTraversal(GRAPH).get_neighbors("paper:a", depth=1)
    )
    centrality = asyncio.run(
        GraphScorer(GRAPH).centrality_score("concept:rag")
    )

    assert neighbors == [{"id": "concept:rag", "depth": 1}]
    assert centrality > 0
