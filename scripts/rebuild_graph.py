"""Production knowledge graph rebuild pipeline."""
import argparse
import asyncio
import json
import os
import sys
from pathlib import Path
from typing import Any, Dict, List

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.app.graph.build_graph import build_graph_from_papers
from backend.app.graph.neo4j_client import Neo4jClient


def read_jsonl(path: str) -> List[Dict[str, Any]]:
    with open(path, "r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def save_json(path: str, data: Dict[str, Any]):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def safe_relation_type(value: str) -> str:
    relation = "".join(
        char if char.isalnum() else "_"
        for char in str(value or "RELATED_TO").upper()
    ).strip("_")
    return relation or "RELATED_TO"


def upsert_graph(graph: Dict[str, Any], clear: bool = True) -> Dict[str, int]:
    client = Neo4jClient(
        os.getenv("NEO4J_URI", "bolt://localhost:7687"),
        os.getenv("NEO4J_USER", "neo4j"),
        os.getenv("NEO4J_PASSWORD", "password"),
    )
    try:
        if clear:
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
        result = client.execute_query(
            "MATCH (n) WITH count(n) AS nodes MATCH ()-[r]->() RETURN nodes, count(r) AS edges"
        )
        return result[0] if result else {"nodes": 0, "edges": 0}
    finally:
        client.close()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Build graph artifact and optionally upsert Neo4j.")
    parser.add_argument("--input", default="data/processed/full_papers.jsonl")
    parser.add_argument("--output", default="data/processed/knowledge_graph.json")
    parser.add_argument("--skip-neo4j", action="store_true")
    parser.add_argument("--no-clear", action="store_true")
    return parser


async def main():
    load_dotenv()
    args = build_parser().parse_args()

    papers = read_jsonl(args.input)
    graph = await build_graph_from_papers(papers)
    save_json(args.output, graph)

    neo4j_counts = {"nodes": 0, "edges": 0}
    if not args.skip_neo4j:
        neo4j_counts = upsert_graph(graph, clear=not args.no_clear)

    print(json.dumps({
        "papers": len(papers),
        "graph_nodes": len(graph.get("nodes", [])),
        "graph_edges": len(graph.get("edges", [])),
        "graph_path": args.output,
        "neo4j_nodes": neo4j_counts.get("nodes", 0),
        "neo4j_edges": neo4j_counts.get("edges", 0),
    }, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
