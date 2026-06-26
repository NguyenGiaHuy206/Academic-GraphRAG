"""Production metadata ingestion pipeline."""
import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.app.ingestion.arxiv_loader import ArxivLoader
from backend.app.ingestion.merge_papers import PaperMerger
from backend.app.ingestion.openalex_loader import OpenAlexLoader
from backend.app.ingestion.preprocess import Preprocessor
from backend.app.ingestion.topic_filter import TopicFilter


DEFAULT_TOPICS = [
    "large language model",
    "retrieval augmented generation",
    "rag",
    "graph rag",
    "knowledge graph",
    "llm reasoning",
]


def write_jsonl(path: str, rows: List[Dict[str, Any]]):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def parse_topics(value: str) -> List[str]:
    if not value:
        return DEFAULT_TOPICS
    return [topic.strip() for topic in value.split(",") if topic.strip()]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Download and prepare paper metadata.")
    parser.add_argument("--topics", default=",".join(DEFAULT_TOPICS))
    parser.add_argument("--arxiv-limit", type=int, default=100)
    parser.add_argument("--openalex-per-page", type=int, default=100)
    parser.add_argument("--openalex-pages", type=int, default=2)
    parser.add_argument("--filter-threshold", type=int, default=1)
    parser.add_argument("--skip-arxiv", action="store_true")
    parser.add_argument("--skip-openalex", action="store_true")
    parser.add_argument("--max-output", type=int, default=0)
    return parser


def main():
    load_dotenv()
    args = build_parser().parse_args()
    topics = parse_topics(args.topics)
    input_paths = []

    if not args.skip_arxiv:
        print("Downloading arXiv metadata...")
        arxiv_loader = ArxivLoader(
            output_path="data/raw/arxiv/papers.jsonl",
            topics=topics,
        )
        arxiv_papers = arxiv_loader.run(limit=args.arxiv_limit)
        if args.max_output:
            arxiv_papers = arxiv_papers[: args.max_output]
            write_jsonl("data/raw/arxiv/papers.jsonl", arxiv_papers)
        input_paths.append("data/raw/arxiv/papers.jsonl")

    if not args.skip_openalex:
        print("Downloading OpenAlex metadata...")
        openalex_loader = OpenAlexLoader(
            per_page=args.openalex_per_page,
            max_pages=args.openalex_pages,
            output_path="data/raw/openalex/papers.jsonl",
            topics=topics,
        )
        openalex_papers = openalex_loader.run()
        if args.max_output:
            openalex_papers = openalex_papers[: args.max_output]
            write_jsonl("data/raw/openalex/papers.jsonl", openalex_papers)
        input_paths.append("data/raw/openalex/papers.jsonl")

    if not input_paths:
        raise ValueError("At least one source must be enabled")

    print("Merging metadata...")
    PaperMerger(
        input_paths=input_paths,
        output_path="data/processed/merged_papers.jsonl",
    ).run()

    print("Cleaning metadata...")
    Preprocessor(output_path="data/processed/cleaned_papers.jsonl").run(
        "data/processed/merged_papers.jsonl"
    )

    print("Filtering metadata by topic...")
    filtered = TopicFilter(topics).run(
        input_path="data/processed/cleaned_papers.jsonl",
        output_path="data/processed/filtered_papers.jsonl",
        threshold=args.filter_threshold,
    )

    print(json.dumps({
        "filtered_papers": len(filtered),
        "output": "data/processed/filtered_papers.jsonl",
    }, indent=2))


if __name__ == "__main__":
    main()
