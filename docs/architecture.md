# GraphScholar Architecture

## Overview

GraphScholar is a Graph-based Retrieval Augmented Generation (GraphRAG) system for academic research paper discovery and analysis.

## System Components

### Backend (FastAPI)

- **API Server**: REST API endpoints for chat, retrieval, and graph queries
- **Data Ingestion**: Loaders for OpenAlex and ArXiv
- **Embeddings**: Sentence-transformers for semantic embeddings
- **Vector Store**: Qdrant for vector search
- **Knowledge Graph**: Neo4j for knowledge graph management
- **Retrieval**: Hybrid retrieval combining vector and graph methods
- **LLM Integration**: OpenAI API for answer generation
- **Evaluation**: Metrics and benchmarking tools

### Frontend (Next.js)

- **Chat Interface**: Interactive Q&A with citations
- **Graph Visualization**: Knowledge graph exploration
- **Paper Explorer**: Browse and search papers
- **Responsive UI**: Built with Tailwind CSS

### Data Flow

1. **Ingestion**: Papers from OpenAlex/ArXiv
2. **Preprocessing**: Text cleaning and normalization
3. **Embeddings**: Generate semantic embeddings
4. **Indexing**: Store in vector store and graph database
5. **Retrieval**: Hybrid search combining vector + graph
6. **Ranking**: Rerank results with cross-encoder
7. **Generation**: Generate answers with citations

## Key Technologies

- **Backend**: FastAPI, Python
- **Frontend**: Next.js, TypeScript, React
- **Databases**: Neo4j (Graph), Qdrant (Vector), PostgreSQL (Optional)
- **ML**: LangChain, Sentence-Transformers, OpenAI API
- **Deployment**: Docker, Docker Compose
- **Testing**: Pytest, Jest

## Deployment

- Local development with Docker Compose
- Cloud deployment options (AWS, GCP, Azure)
- Containerized services for scalability
