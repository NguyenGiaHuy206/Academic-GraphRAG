"""Run a small end-to-end backend smoke pipeline.

The script intentionally keeps the crawl tiny so it can validate the whole
backend path without turning a local smoke test into a data build.
"""
import argparse
import asyncio
import json
import os
import sys
from pathlib import Path
from typing import Any, Dict, List

import numpy as np
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.app.chunking.chunk_pipeline import ChunkPipeline
from backend.app.graph.build_graph import build_graph_from_papers
from backend.app.graph.neo4j_client import Neo4jClient
from backend.app.ingestion.arxiv_loader import ArxivLoader
from backend.app.ingestion.merge_papers import PaperMerger
from backend.app.ingestion.openalex_loader import OpenAlexLoader
from backend.app.ingestion.preprocess import Preprocessor
from backend.app.ingestion.topic_filter import TopicFilter
from backend.app.vectorstore.index_vectors import VectorIndexPipeline


TOPICS = [
    "retrieval augmented generation",
    "knowledge graph",
]

load_dotenv()


def write_jsonl(path: str, rows: List[Dict[str, Any]]):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def read_jsonl(path: str) -> List[Dict[str, Any]]:
    with open(path, "r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def build_full_papers_from_metadata(
    metadata_path: str,
    output_path: str,
    max_papers: int,
) -> List[Dict[str, Any]]:
    papers = read_jsonl(metadata_path)[:max_papers]
    full_papers = []
    for paper in papers:
        full_text = "\n\n".join(
            part for part in [
                "Abstract",
                paper.get("abstract", ""),
                "Concepts",
                ", ".join(paper.get("concepts", []) or []),
            ]
            if part
        )
        item = dict(paper)
        item["full_text"] = full_text
        full_papers.append(item)
    write_jsonl(output_path, full_papers)
    return full_papers


def hash_embedding(text: str, dimension: int = 384) -> List[float]:
    vector = np.zeros(dimension, dtype=np.float32)
    for token in text.lower().split():
        index = abs(hash(token)) % dimension
        vector[index] += 1.0
    norm = np.linalg.norm(vector)
    if norm > 0:
        vector = vector / norm
    return vector.tolist()


def build_hash_embeddings(chunks_path: str, output_path: str, vectors_path: str):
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
    return rows


def save_graph(graph: Dict[str, Any], path: str):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(graph, f, ensure_ascii=False, indent=2)


def safe_relation_type(value: str) -> str:
    relation = "".join(
        char if char.isalnum() else "_"
        for char in str(value or "RELATED_TO").upper()
    ).strip("_")
    return relation or "RELATED_TO"


def upsert_graph_to_neo4j(graph: Dict[str, Any], uri: str, user: str, password: str):
    client = Neo4jClient(uri, user, password)
    try:
        client.execute_query("MATCH (n) DETACH DELETE n")
        for node in graph.get("nodes", []):
            client.execute_query(
                """
                MERGE (n:Entity {id: $id})
                SET n.label = $label,
                    n.node_type = $node_type,
                    n.properties = $properties
                """,
                {
                    "id": node.get("id"),
                    "label": node.get("label"),
                    "node_type": node.get("node_type"),
                    "properties": json.dumps(node.get("properties", {}), ensure_ascii=False),
                },
            )
        for edge in graph.get("edges", []):
            relation = safe_relation_type(edge.get("relation_type"))
            client.execute_query(
                f"""
                MATCH (source:Entity {{id: $source}})
                MATCH (target:Entity {{id: $target}})
                MERGE (source)-[r:{relation}]->(target)
                SET r.properties = $properties
                """,
                {
                    "source": edge.get("source"),
                    "target": edge.get("target"),
                    "properties": json.dumps(edge.get("properties", {}), ensure_ascii=False),
                },
            )
        counts = client.execute_query(
            """
            MATCH (n)
            WITH count(n) AS nodes
            MATCH ()-[r]->()
            RETURN nodes, count(r) AS edges
            """
        )
        return counts[0] if counts else {"nodes": 0, "edges": 0}
    finally:
        client.close()


def smoke_neo4j(uri: str, user: str, password: str) -> bool:
    client = Neo4jClient(uri, user, password)
    try:
        result = client.execute_query("RETURN 1 AS ok")
        return bool(result and result[0].get("ok") == 1)
    finally:
        client.close()


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-papers", type=int, default=8)
    parser.add_argument("--skip-openalex", action="store_true")
    args = parser.parse_args()

    print("1/8 Crawling metadata...")
    arxiv = ArxivLoader(output_path="data/raw/arxiv/papers.jsonl", topics=TOPICS)
    arxiv_papers = arxiv.run(limit=max(args.max_papers, 4))
    arxiv_papers = arxiv_papers[: args.max_papers]
    write_jsonl("data/raw/arxiv/papers.jsonl", arxiv_papers)

    input_paths = ["data/raw/arxiv/papers.jsonl"]
    if not args.skip_openalex:
        openalex = OpenAlexLoader(
            per_page=max(args.max_papers, 4),
            max_pages=1,
            output_path="data/raw/openalex/papers.jsonl",
            topics=TOPICS,
        )
        openalex_papers = openalex.run()[: args.max_papers]
        write_jsonl("data/raw/openalex/papers.jsonl", openalex_papers)
        input_paths.append("data/raw/openalex/papers.jsonl")

    print("2/8 Merging and filtering metadata...")
    PaperMerger(
        input_paths=input_paths,
        output_path="data/processed/merged_papers.jsonl",
    ).run()
    Preprocessor(output_path="data/processed/cleaned_papers.jsonl").run(
        "data/processed/merged_papers.jsonl"
    )
    TopicFilter(TOPICS).run(
        input_path="data/processed/cleaned_papers.jsonl",
        output_path="data/processed/filtered_papers.jsonl",
        threshold=1,
    )

    print("3/8 Building smoke full_papers.jsonl from crawled metadata...")
    full_papers = build_full_papers_from_metadata(
        "data/processed/filtered_papers.jsonl",
        "data/processed/full_papers.jsonl",
        max_papers=args.max_papers,
    )

    print("4/8 Chunking papers...")
    chunks = ChunkPipeline(
        input_path="data/processed/full_papers.jsonl",
        output_path="data/processed/paper_chunks.jsonl",
        max_tokens=180,
        overlap_tokens=30,
    ).run()

    print("5/8 Creating deterministic smoke embeddings...")
    embeddings = build_hash_embeddings(
        "data/processed/paper_chunks.jsonl",
        "data/processed/chunk_embeddings.jsonl",
        "data/processed/embeddings.npy",
    )

    print("6/8 Indexing embeddings into Qdrant...")
    indexed = await VectorIndexPipeline(
        input_path="data/processed/chunk_embeddings.jsonl",
        collection="paper_chunks",
    ).run()

    print("7/8 Building knowledge graph artifact...")
    graph = await build_graph_from_papers(full_papers)
    save_graph(graph, "data/processed/knowledge_graph.json")

    print("8/8 Upserting graph into Neo4j...")
    neo4j_uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    neo4j_user = os.getenv("NEO4J_USER", "neo4j")
    neo4j_password = os.getenv("NEO4J_PASSWORD", "password")
    neo4j_ok = smoke_neo4j(neo4j_uri, neo4j_user, neo4j_password)
    neo4j_counts = upsert_graph_to_neo4j(
        graph,
        neo4j_uri,
        neo4j_user,
        neo4j_password,
    )

    summary = {
        "papers": len(full_papers),
        "chunks": len(chunks),
        "embeddings": len(embeddings),
        "qdrant_indexed": indexed,
        "graph_nodes": len(graph.get("nodes", [])),
        "graph_edges": len(graph.get("edges", [])),
        "neo4j_ok": neo4j_ok,
        "neo4j_nodes": neo4j_counts.get("nodes", 0),
        "neo4j_edges": neo4j_counts.get("edges", 0),
    }
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
