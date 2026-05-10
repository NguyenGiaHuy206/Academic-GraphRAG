# Deployment Guide

## Local Development

### Prerequisites

- Docker and Docker Compose
- Python 3.10+
- Node.js 18+
- API keys: OpenAI

### Quick Start

```bash
# Clone repository
git clone <repo-url>

# Create .env file with configuration
cp .env.example .env

# Start services
docker-compose up -d

# Initialize data
python scripts/download_data.py
python scripts/rebuild_graph.py
python scripts/rebuild_vectors.py
```

## Docker Deployment

### Build Images

```bash
docker build -t graphscholar-backend backend/
docker build -t graphscholar-frontend frontend/
```

### Run with Docker Compose

```bash
docker-compose up -d
```

### Services

- Backend API: http://localhost:8000
- Frontend: http://localhost:3000
- Neo4j: http://localhost:7474
- Qdrant: http://localhost:6333

## Cloud Deployment

### AWS

- Use EC2 for compute
- RDS for databases
- S3 for data storage
- CloudFront for CDN

### GCP

- Use Compute Engine
- Cloud SQL for databases
- Cloud Storage for data
- Cloud CDN

### Azure

- Use App Service
- Azure SQL Database
- Azure Blob Storage
- Azure CDN

## Environment Variables

See `.env` file for all configuration options.

## Scaling Considerations

- Load balancing for API
- Database replication
- Caching layer (Redis)
- Asynchronous task queue (Celery)
- Monitoring and logging
