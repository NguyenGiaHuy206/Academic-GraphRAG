"""Test API endpoints."""
from fastapi.testclient import TestClient

from backend.app.main import app


def test_health_endpoint():
    """Test health check endpoint."""
    client = TestClient(app)
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_chat_endpoint():
    """Test chat endpoint."""
    client = TestClient(app)
    response = client.post(
        "/chat",
        json={"query": "What is GraphRAG?", "context_limit": 2},
    )

    assert response.status_code == 200
    body = response.json()
    assert "answer" in body
    assert "citations" in body
    assert isinstance(body["confidence"], float)
