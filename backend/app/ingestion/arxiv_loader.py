import requests
import json
from pathlib import Path
from typing import List, Dict, Any
import feedparser
import dotenv
import time

dotenv.load_dotenv()


class ArxivLoader:
    """Load papers from ArXiv API."""

    def __init__(
        self,
        base_url="http://export.arxiv.org/api/query",
        output_path="data/raw/arxiv/papers.jsonl",
        topics=None
    ):
        self.base_url = base_url
        self.output_path = output_path
        self.topics = topics or [
            "large language model",
            "llm",
            "transformer",
            "retrieval augmented generation",
            "rag",
            "rlhf",
            "lora",
            "instruction tuning",
            "prompt engineering",
            "graph rag",
            "graph-rag",
            "knowledge graph",
            "transformer language model"
        ]

    def fetch_feed(self, query: str, limit: int):
        """Fetch the feed from ArXiv API."""
        params = {
            "search_query": query,
            "start": 0,
            "max_results": limit
        }
        headers = {
            "User-Agent": "Academic-GraphRAG/1.0 (compatible; ArXiv API)"
        }

        max_retries = 7
        for attempt in range(max_retries):
            try:
                response = requests.get(
                    self.base_url,
                    params=params,
                    headers=headers,
                    timeout=30
                )
                if response.status_code == 200:
                    return feedparser.parse(response.content)
                elif response.status_code == 429:
                    wait_time = (2 ** attempt) * 10
                    print(
                        f"Rate limited (attempt {attempt + 1}/{max_retries}). Waiting {wait_time}s before retry...")
                    time.sleep(wait_time)
                    continue
                else:
                    raise Exception(
                        f"Failed to fetch feed: {response.status_code}")
            except requests.exceptions.Timeout:
                print(f"Timeout on attempt {attempt + 1}. Retrying...")
                time.sleep(15)
                continue

        raise Exception("Failed to fetch feed after multiple retries")

    def parse_entry(self, entry: feedparser.FeedParserDict) -> Dict[str, Any]:
        """Parse a single entry from the feed."""
        pdf_url = ""
        for link in entry.links:
            if link.type == "application/pdf":
                pdf_url = link.href
        year = None
        if entry.get("published"):
            try:
                year = int(entry.published[:4])
            except (TypeError, ValueError):
                year = None

        return {
            "id": entry.id,
            "title": entry.title,
            "abstract": entry.summary,
            "year": year,
            "authors": [
                author.name
                for author in entry.get("authors", [])
            ],
            "concepts":  [
                tag["term"]
                for tag in entry.get("tags", [])
            ],
            "categories": [
                tag["term"]
                for tag in entry.get("tags", [])
            ],
            "citations": 0,
            "references": [],
            "pdf_url": pdf_url,
            "source": "arxiv",
            "source_priority": 2
        }

    def normalize_paper(self, paper: Dict[str, Any]) -> Dict[str, Any]:
        """Normalize paper data."""
        paper["title"] = " ".join((paper.get("title") or "").split())
        paper["abstract"] = " ".join((paper.get("abstract") or "").split())
        return paper

    def save_jsonl(self, papers: List[Dict[str, Any]]):
        """Save papers to JSONL file."""
        Path(self.output_path).parent.mkdir(
            parents=True,
            exist_ok=True
        )
        with open(self.output_path, "w", encoding="utf-8") as f:
            for paper in papers:
                f.write(
                    json.dumps(paper, ensure_ascii=False)
                )
                f.write("\n")
        print(f"Saved {len(papers)} papers")

    def run(self, limit: int = 4000):
        """Run the loader to fetch papers."""
        all_papers = []
        seen_ids = set()
        for i, topic in enumerate(self.topics):
            print(f"Fetching topic {i+1}/{len(self.topics)}: {topic}")
            feed = self.fetch_feed(topic, limit)
            for entry in feed.entries:
                paper = self.parse_entry(entry)
                paper_id = paper.get("id")
                if paper_id and paper_id not in seen_ids:
                    seen_ids.add(paper_id)
                    all_papers.append(paper)
            if i < len(self.topics) - 1:
                print("Waiting 10s before next topic...")
                time.sleep(10)
        normalized_papers = [self.normalize_paper(
            paper) for paper in all_papers]
        self.save_jsonl(normalized_papers)
        return normalized_papers


if __name__ == "__main__":
    loader = ArxivLoader()
    loader.run(limit=1500)
