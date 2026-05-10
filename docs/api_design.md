# API Design

## REST Endpoints

### Health Check

```
GET /health
```

### Chat

```
POST /api/v1/chat
Request: {
  "query": "What is machine learning?",
  "context_limit": 10,
  "include_citations": true
}
Response: {
  "answer": "...",
  "citations": [...],
  "confidence": 0.95
}
```

### Retrieval

```
POST /api/v1/retrieve
Request: {
  "query": "...",
  "top_k": 10
}
Response: [
  {
    "content": "...",
    "source": "...",
    "score": 0.9
  }
]
```

### Graph Query

```
POST /api/v1/graph/query
Request: {
  "query": "Find papers by Einstein",
  "max_depth": 2
}
Response: {
  "nodes": [...],
  "edges": [...]
}
```

## Response Format

All responses follow a consistent JSON format with status codes:

- 200: Success
- 400: Bad Request
- 404: Not Found
- 500: Server Error

## Authentication

Currently supports public API access. Can be extended with:

- JWT tokens
- API keys
- OAuth2
