# Academic-GraphRAG Backend Review

## Project Goal

Build a complete Academic GraphRAG system for scientific papers.

The system should support:

- Paper ingestion
- PDF downloading
- Full-text extraction
- Semantic chunking
- Embedding generation
- Knowledge graph construction
- Hybrid Retrieval (Vector + Graph)
- LLM reasoning
- Citation tracing
- Graph visualization
- Evaluation

The project should be modular and scalable to tens of thousands of papers.

---

# Current Project Structure

backend/app/

```
api/
chunking/
embeddings/
evaluation/
graph/
ingestion/
llm/
retrieval/
tests/
utils/
vectorstore/
visualization/
```

---

# Overall Pipeline

```
Paper APIs
(OpenAlex + arXiv)
        │
        ▼
Metadata Ingestion
        │
        ▼
Merge Metadata
        │
        ▼
Cleaning
        │
        ▼
Topic Filtering
        │
        ▼
Download PDFs
        │
        ▼
Extract Full Text
        │
        ▼
Clean Full Text
        │
        ▼
Build Complete Paper Objects
        │
        ▼
Semantic Chunking
        │
        ▼
Generate Embeddings
        │
        ▼
Vector Database
        │
        ▼
Knowledge Graph Construction
        │
        ▼
Hybrid Retrieval
        │
        ▼
LLM Reasoning
        │
        ▼
Citation Generation
        │
        ▼
Evaluation
```

---

# Phase 1 — Metadata Ingestion

Status:
✅ Mostly completed

Current modules:

- openalex_loader.py
- arxiv_loader.py
- preprocess.py
- topic_filter.py
- merge_papers.py

Output:

```
filtered_papers.jsonl
```

Each paper contains approximately:

```json
{
    "id": "...",
    "title": "...",
    "abstract": "...",
    "authors": [],
    "concepts": [],
    "references": [],
    "pdf_url": "...",
    "source": "..."
}
```

Still recommended:

- OpenAlex should also export pdf_url (open_access.oa_url)
- Better duplicate removal
- Better topic coverage

---

# Phase 2 — PDF Processing

Current modules

- pdf_downloader.py
- pdf_extractor.py
- pdf_cleaner.py
- paper_builder.py

Current status:
Partial implementation.

Pipeline:

```
filtered_papers.jsonl
        │
        ▼
download PDFs
        │
        ▼
extract text
        │
        ▼
clean text
        │
        ▼
merge metadata + full text
```

Expected output

```
full_papers.jsonl
```

Each paper should contain

```json
{
    "id": "...",
    "title": "...",
    "abstract": "...",
    "full_text": "...",
    "authors": [],
    "concepts": [],
    "references": [],
    "citations": ...,
    "institutions": [],
    "source": "...",
    "pdf_url": "..."
}
```

Current issues

### PDF Downloader

Need

- retry mechanism
- logging
- skip existing files
- OpenAlex OA support
- stable filename based on paper id

### PDF Extractor

Current:

PyPDF2

Recommended:

PyMuPDF (fitz)

because it extracts scientific PDFs much better.

### PDF Cleaner

Need

- remove References
- remove Bibliography
- remove Appendix
- remove Acknowledgements

using regex instead of naive split().

### Paper Builder

Should NOT generate metadata.

Instead it should merge

```
filtered_papers.jsonl
```

with

```
cleaned full text
```

to produce the final paper objects.

---

# Phase 3 — Semantic Chunking

Status

Not implemented.

Modules

```
chunking/
```

Need

- BaseChunker
- SemanticChunker
- ChunkPipeline

Input

```
full_papers.jsonl
```

Output

```
paper_chunks.jsonl
```

Each chunk

```json
{
    "chunk_id": "...",
    "paper_id": "...",
    "section": "...",
    "text": "...",
    "chunk_index": ...
}
```

Should support

- sentence-aware splitting
- overlap
- section preservation
- token limits

---

# Phase 4 — Embeddings

Status

Skeleton only.

Need

Embedding model

Suggested

```
BAAI/bge-large-en-v1.5
```

or

```
bge-m3
```

Pipeline

```
chunks
      │
      ▼
embeddings
```

Output

```
embeddings.npy

or

chunk_embeddings.jsonl
```

---

# Phase 5 — Vector Database

Status

Skeleton.

Need

Qdrant integration.

Store

```
chunk vector

+

metadata
```

Metadata

```
paper_id

chunk_id

section

year

authors

concepts
```

Need

- insert
- update
- delete
- similarity search

---

# Phase 6 — Knowledge Graph

Status

Skeleton.

Need Neo4j graph construction.

Nodes

Paper

Author

Institution

Concept

Topic

Venue

Chunk

Edges

```
AUTHORED_BY

AFFILIATED_WITH

HAS_TOPIC

CITES

SIMILAR_TO

HAS_CHUNK

MENTIONS

RELATED_TO
```

Need graph builder

Need graph update

Need graph validation

---

# Phase 7 — Hybrid Retrieval

Status

Skeleton.

Need

Vector Retriever

Graph Retriever

Hybrid Retriever

Context Builder

Pipeline

```
Question

↓

Vector Retrieval

+

Graph Traversal

↓

Merge

↓

Rerank

↓

Context
```

Need

Cross Encoder reranking.

---

# Phase 8 — LLM Reasoning

Status

Skeleton.

Need

Prompt management

Answer generation

Citation generation

Reasoning chain

Need

- answer with citations
- explain graph path
- summarize evidence

---

# Phase 9 — Visualization

Status

Not implemented.

Need

Graph serialization

Citation path visualization

Interactive graph

Nodes

Edges

Subgraph export

---

# Phase 10 — Evaluation

Need

Benchmark dataset

Metrics

Vector RAG

GraphRAG

Hybrid RAG

Metrics

- Recall@k
- Precision@k
- Hit Rate
- Faithfulness
- Context Precision
- Answer Relevancy
- Citation Accuracy

---

# Phase 11 — API

Need FastAPI endpoints

/chat

/retrieve

/graph

/search

/paper

/health

---

# Phase 12 — Testing

Need

Unit tests

Integration tests

End-to-end pipeline tests

---

# Current Progress

| Module | Status |
|---------|--------|
| Ingestion | ~90% |
| PDF Processing | ~50% |
| Chunking | 0% |
| Embeddings | Skeleton |
| Vector Store | Skeleton |
| Graph Builder | Skeleton |
| Retrieval | Skeleton |
| LLM | Skeleton |
| Visualization | Skeleton |
| Evaluation | Skeleton |
| API | Skeleton |

---

# Development Principle

Each phase should be completed and validated before moving to the next phase.

Avoid placeholder implementations whenever possible.

Every module should:

- be independent
- expose a clear `run()` pipeline
- save intermediate artifacts
- support incremental updates
- be scalable for large datasets
- follow consistent JSON schemas across the project.