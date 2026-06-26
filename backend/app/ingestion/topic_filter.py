"""Topic filtering and categorization."""
from pathlib import Path
from typing import Dict, Any, List
import json
import re

try:
    from app.ingestion.preprocess import Preprocessor
except ImportError:
    from backend.app.ingestion.preprocess import Preprocessor


class TopicFilter:
    """Filter papers by topic."""
    NEGATIVE_KEYWORDS = [
        "biology",
        "protein",
        "genome",
        "psychology",
        "clinical",
        "medical",
        "chemistry",
        "econometrics"
    ]

    def __init__(self, topics: List[str]):
        self.topics = topics
        self.preprocessor = Preprocessor()

    def load_jsonl(self, file_path: str):
        """Load JSONL file."""
        with open(file_path, "r", encoding="utf-8") as f:
            return [json.loads(line) for line in f if line.strip()]

    def keyword_match_score(self, text, keywords):

        text = self.preprocessor.normalize_text(text)

        score = 0

        for keyword in keywords:

            pattern = r"\b" + re.escape(keyword.lower()) + r"\b"

            if re.search(pattern, text):
                score += 1

        return score

    def is_relevant_paper(self, paper, threshold: int) -> bool:

        title = self.preprocessor.normalize_text(
            paper.get("title", "")
        )

        abstract = self.preprocessor.normalize_text(
            paper.get("abstract", "")
        )

        concepts = self.preprocessor.normalize_text(
            " ".join(paper.get("concepts", []))
        )

        for neg in self.NEGATIVE_KEYWORDS:
            pattern = r"\b" + re.escape(neg) + r"\b"

            if (
                re.search(pattern, title) or
                re.search(pattern, abstract) or
                re.search(pattern, concepts)
            ):
                return False

        title_score = self.keyword_match_score(
            title,
            self.topics
        )

        abstract_score = self.keyword_match_score(
            abstract,
            self.topics
        )

        concept_score = self.keyword_match_score(
            concepts,
            self.topics
        )

        final_score = (
            title_score * 3 +
            abstract_score * 1 +
            concept_score * 2
        )

        return final_score >= threshold

    def filter_papers(self, papers: List[Dict[str, Any]], threshold: int = 3) -> List[Dict[str, Any]]:
        filtered = []
        for paper in papers:
            if self.is_relevant_paper(paper, threshold):
                filtered.append(paper)
        return filtered

    def save_jsonl(self, papers):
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

    def run(self, input_path: str, output_path: str, threshold: int):
        self.output_path = output_path
        raw_papers = self.load_jsonl(input_path)
        filtered_papers = self.filter_papers(raw_papers, threshold)
        self.save_jsonl(filtered_papers)
        print(f"Original papers: {len(raw_papers)}")
        print(f"Filtered papers: {len(filtered_papers)}")
        return filtered_papers


if __name__ == "__main__":
    topics = [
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
    topic_filter = TopicFilter(topics=topics)
    filtered_papers = topic_filter.run(
        input_path="../data/processed/merged_papers.jsonl",
        output_path="../data/processed/filtered_papers.jsonl",
        threshold=3
    )
