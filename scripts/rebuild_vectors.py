"""Production vector rebuild pipeline."""
import argparse
import asyncio
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

import numpy as np
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.app.chunking.chunk_pipeline import ChunkPipeline
from backend.app.embeddings.generate_embeddings import EmbeddingPipeline
from backend.app.vectorstore.index_vectors import VectorIndexPipeline


def read_jsonl(path: str) -> List[Dict[str, Any]]:
    with open(path, "r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def write_jsonl(path: str, rows: List[Dict[str, Any]]):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def ensure_full_papers(metadata_path: str, output_path: str, allow_fallback: bool):
    if Path(output_path).exists():
        return
    if not allow_fallback:
        raise FileNotFoundError(
            f"Missing {output_path}. Run scripts/process_pdfs.py first, "
            "or pass --allow-abstract-fallback to build vectors from abstracts."
        )
    if not Path(metadata_path).exists():
        raise FileNotFoundError(
            f"Missing {output_path} and fallback metadata {metadata_path}"
        )

    papers = []
    for paper in read_jsonl(metadata_path):
        item = dict(paper)
        item["full_text"] = "\n\n".join(
            part for part in [
                "Abstract",
                paper.get("abstract", ""),
                "Concepts",
                ", ".join(paper.get("concepts", []) or []),
            ]
            if part
        )
        papers.append(item)
    write_jsonl(output_path, papers)
    print(f"Built fallback full papers from metadata: {output_path}")


def hash_embedding(text: str, dimension: int = 384) -> List[float]:
    vector = np.zeros(dimension, dtype=np.float32)
    for token in text.lower().split():
        vector[abs(hash(token)) % dimension] += 1.0
    norm = np.linalg.norm(vector)
    if norm > 0:
        vector = vector / norm
    return vector.tolist()


def build_hash_embeddings(chunks_path: str, output_path: str, vectors_path: str) -> int:
    chunks = read_jsonl(chunks_path)
    vectors = []
    rows = []
    for index, chunk in enumerate(chunks):
        embedding = hash_embedding(chunk.get("text", ""))
        vectors.append(embedding)
        row = {
            "chunk_id": chunk.get("chunk_id"),
            "paper_id": chunk.get("paper_id"),
            "section": chunk.get("section"),
            "chunk_index": chunk.get("chunk_index"),
            "token_count": chunk.get("token_count"),
            "text": chunk.get("text", ""),
            "embedding_index": index,
            "embedding": embedding,
        }
        rows.append(row)
    write_jsonl(output_path, rows)
    np.save(vectors_path, np.asarray(vectors, dtype=np.float32))
    return len(rows)


def enrich_existing_embeddings(chunks_path: str, embeddings_path: str) -> int:
    """Refresh embedding payload metadata while preserving vectors."""
    if not Path(embeddings_path).exists():
        raise FileNotFoundError(
            f"Missing embeddings file: {embeddings_path}. Run without --skip-embedding first."
        )
    chunks_by_id = {
        chunk.get("chunk_id"): chunk
        for chunk in read_jsonl(chunks_path)
    }
    rows = []
    for row in read_jsonl(embeddings_path):
        chunk = chunks_by_id.get(row.get("chunk_id"), {})
        enriched = dict(row)
        for key in [
            "paper_id",
            "title",
            "section",
            "chunk_index",
            "token_count",
            "text",
            "authors",
            "concepts",
            "year",
            "source",
            "pdf_url",
            "citations",
        ]:
            if key in chunk:
                enriched[key] = chunk[key]
        rows.append(enriched)
    write_jsonl(embeddings_path, rows)
    return len(rows)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Chunk, embed, and index papers.")
    parser.add_argument("--full-papers", default="data/processed/full_papers.jsonl")
    parser.add_argument("--metadata-fallback", default="data/processed/filtered_papers.jsonl")
    parser.add_argument("--chunks", default="data/processed/paper_chunks.jsonl")
    parser.add_argument("--embeddings", default="data/processed/chunk_embeddings.jsonl")
    parser.add_argument("--vectors", default="data/processed/embeddings.npy")
    parser.add_argument("--collection", default="paper_chunks")
    parser.add_argument("--max-tokens", type=int, default=350)
    parser.add_argument("--overlap-tokens", type=int, default=60)
    parser.add_argument("--batch-size", type=int, default=None)
    parser.add_argument("--index-batch-size", type=int, default=128)
    parser.add_argument("--model-name", default=None)
    parser.add_argument("--skip-embedding", action="store_true")
    parser.add_argument("--skip-index", action="store_true")
    parser.add_argument(
        "--allow-abstract-fallback",
        action="store_true",
        help="If full_papers.jsonl is missing, build it from abstracts instead of PDF full text.",
    )
    parser.add_argument(
        "--hash-smoke",
        action="store_true",
        help="Use deterministic hash embeddings for fast local smoke tests.",
    )
    return parser


async def main():
    load_dotenv()
    args = build_parser().parse_args()

    ensure_full_papers(
        args.metadata_fallback,
        args.full_papers,
        allow_fallback=args.allow_abstract_fallback,
    )

    print("Chunking full papers...")
    chunks = ChunkPipeline(
        input_path=args.full_papers,
        output_path=args.chunks,
        max_tokens=args.max_tokens,
        overlap_tokens=args.overlap_tokens,
    ).run()

    if args.hash_smoke:
        print("Generating deterministic hash embeddings for smoke testing...")
        embedding_count = build_hash_embeddings(
            args.chunks,
            args.embeddings,
            args.vectors,
        )
    elif not args.skip_embedding:
        print("Generating embeddings...")
        embeddings = await EmbeddingPipeline(
            input_path=args.chunks,
            output_path=args.embeddings,
            vectors_path=args.vectors,
            model_name=args.model_name,
            batch_size=args.batch_size,
        ).run()
        embedding_count = len(embeddings)
    else:
        print("Refreshing embedding metadata without recomputing vectors...")
        embedding_count = enrich_existing_embeddings(args.chunks, args.embeddings)

    if not args.skip_index:
        print("Indexing embeddings into Qdrant...")
        indexed = await VectorIndexPipeline(
            input_path=args.embeddings,
            collection=args.collection,
            batch_size=args.index_batch_size,
        ).run()
    else:
        indexed = 0

    print(json.dumps({
        "chunks": len(chunks),
        "embeddings": embedding_count,
        "indexed_vectors": indexed,
        "chunks_path": args.chunks,
        "embeddings_path": args.embeddings,
        "collection": args.collection,
    }, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
