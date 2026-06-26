"""FastAPI application entrypoint."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

try:
    from app.api.routes import chat, graph, health, retrieval
    from app.config import settings
except ImportError:
    from backend.app.api.routes import chat, graph, health, retrieval
    from backend.app.config import settings


app = FastAPI(
    title="Academic GraphRAG API",
    version="0.1.0",
    debug=settings.debug,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(chat.router)
app.include_router(retrieval.router)
app.include_router(graph.router)
