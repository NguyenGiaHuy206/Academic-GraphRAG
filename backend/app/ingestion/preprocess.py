"""Data preprocessing utilities."""
from typing import Dict, Any, List
import re
from pathlib import Path
import json


class Preprocessor:

    def __init__(self, output_path: str = None):
        self.output_path = output_path

    def load_jsonl(self, file_path: str):
        """Load JSONL file."""
        with open(file_path, "r", encoding="utf-8") as f:
            return [json.loads(line) for line in f if line.strip()]

    def clean_paper(self, paper: Dict[str, Any]) -> Dict[str, Any]:
        """Clean and normalize paper data."""
        paper["title"] = self.normalize_text(paper.get("title") or "")
        paper["abstract"] = self.normalize_text(paper.get("abstract") or "")

        if len(paper["abstract"].split()) < 30:
            return None
        return paper

    def normalize_text(self, text):
        text = str(text).lower()
        text = re.sub(r"[^a-z0-9\s\-_./]", " ", text)
        text = re.sub(r"\s+", " ", text)
        return text.strip()

    def duplicate_key(self, paper: Dict[str, Any]) -> str:
        """Build a stable key for duplicate detection."""
        paper_id = paper.get("id")
        if paper_id:
            return f"id:{paper_id}"

        normalized_title = self.normalize_text(paper.get("title") or "")
        year = paper.get("year") or ""
        return f"title:{normalized_title}:{year}"

    def remove_duplicates(self, papers: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Remove duplicate papers."""
        seen = set()
        unique_papers = []
        for paper in papers:
            key = self.duplicate_key(paper)
            if key not in seen:
                seen.add(key)
                unique_papers.append(paper)
        return unique_papers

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

    def run(self, input_path: str):
        raw_papers = self.load_jsonl(input_path)
        cleaned_papers = []
        for paper in raw_papers:
            cleaned = self.clean_paper(paper)
            if cleaned:
                cleaned_papers.append(cleaned)
        unique_papers = self.remove_duplicates(cleaned_papers)
        print(f"After cleaning: {len(cleaned_papers)}")
        print(f"After deduplication: {len(unique_papers)}")
        self.save_jsonl(unique_papers)
        return unique_papers


if __name__ == "__main__":
    preprocessor = Preprocessor(
        output_path="data/processed/cleaned_papers.jsonl")
    preprocessor.run(input_path="data/processed/merged_papers.jsonl")
