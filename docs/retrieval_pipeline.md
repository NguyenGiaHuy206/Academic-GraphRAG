# Retrieval Pipeline

## Hybrid Retrieval Strategy

The system uses a hybrid approach combining vector similarity and graph traversal.

### Step 1: Vector Retrieval

- Query embedding generation
- Semantic similarity search in Qdrant
- Return top-k candidates (default: 50)

### Step 2: Graph Retrieval

- Entity extraction from query
- Graph traversal from matched entities
- Relationship-based ranking
- Return contextually relevant papers

### Step 3: Result Merging

- Combine vector and graph results
- Apply configurable weights (default: 50/50)
- Deduplicate results
- Return top-k final results

### Step 4: Reranking

- Cross-encoder reranking for relevance
- Final top-k selection

### Step 5: Context Building

- Assemble retrieved documents
- Token-aware truncation
- Citation extraction

## Performance Optimization

- Batch processing for embeddings
- Caching frequently accessed queries
- Index optimization in both stores
- Approximate nearest neighbor search

## Evaluation Metrics

- Precision@k
- Recall@k
- MRR (Mean Reciprocal Rank)
- NDCG (Normalized Discounted Cumulative Gain)
