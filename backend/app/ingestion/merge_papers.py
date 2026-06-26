"""Merge papers from multiple sources and remove duplicates."""
import json
from pathlib import Path
from typing import List, Dict, Any


class PaperMerger:

    SOURCE_PRIORITY = {
        "openalex": 1,
        "arxiv": 2
    }

    def __init__(
        self,
        input_paths: List[str],
        output_path: str
    ):
        self.input_paths = input_paths
        self.output_path = output_path

    def load_jsonl(self, file_path: str) -> List[Dict[str, Any]]:
        papers = []
        with open(file_path, "r", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                papers.append(json.loads(line))
        return papers

    def normalize_title(self, title: str) -> str:
        if not title:
            return ""

        title = title.lower().strip()

        normalized = []

        for char in title:
            if char.isalnum() or char.isspace():
                normalized.append(char)

        return " ".join("".join(normalized).split())

    def get_best_paper(
        self,
        paper_a: Dict[str, Any],
        paper_b: Dict[str, Any]
    ) -> Dict[str, Any]:
        source_a = self.SOURCE_PRIORITY.get(
            paper_a.get("source", ""),
            999
        )
        source_b = self.SOURCE_PRIORITY.get(
            paper_b.get("source", ""),
            999
        )

        if source_a < source_b:
            best = paper_a
            other = paper_b

        elif source_b < source_a:
            best = paper_b
            other = paper_a

        else:
            abstract_a = len(
                paper_a.get("abstract", "").split()
            )

            abstract_b = len(
                paper_b.get("abstract", "").split()
            )

            if abstract_a >= abstract_b:
                best = paper_a
                other = paper_b
            else:
                best = paper_b
                other = paper_a

        for key, value in other.items():

            if (
                key not in best or
                not best[key]
            ):
                best[key] = value

            elif (
                isinstance(best[key], list) and
                isinstance(value, list)
            ):
                merged = list(dict.fromkeys(best[key] + value))
                best[key] = merged

        return best

    def merge_papers(
        self,
        all_papers: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Merge duplicate papers."""
        merged = {}

        for paper in all_papers:

            normalized_title = self.normalize_title(
                paper.get("title", "")
            )

            year = str(
                paper.get("year", "")
            )

            key = f"{normalized_title}_{year}"

            if not normalized_title:
                continue

            if key not in merged:
                merged[key] = paper

            else:
                merged[key] = self.get_best_paper(
                    merged[key],
                    paper
                )

        return list(merged.values())

    def save_jsonl(
        self,
        papers: List[Dict[str, Any]]
    ):
        """Save merged papers."""
        Path(self.output_path).parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with open(
            self.output_path,
            "w",
            encoding="utf-8"
        ) as f:

            for paper in papers:
                f.write(
                    json.dumps(
                        paper,
                        ensure_ascii=False
                    )
                )
                f.write("\n")
        print(
            f"Saved {len(papers)} merged papers"
        )

    def run(self):

        all_papers = []

        for path in self.input_paths:

            papers = self.load_jsonl(path)

            print(
                f"Loaded {len(papers)} papers "
                f"from {path}"
            )

            all_papers.extend(papers)

        print(
            f"\nTotal papers before merge: "
            f"{len(all_papers)}"
        )

        merged_papers = self.merge_papers(
            all_papers
        )

        print(
            f"Total papers after merge: "
            f"{len(merged_papers)}"
        )

        self.save_jsonl(merged_papers)

        return merged_papers


if __name__ == "__main__":

    merger = PaperMerger(
        input_paths=[
            "data/raw/openalex/papers.jsonl",
            "data/raw/arxiv/papers.jsonl"
        ],
        output_path="data/processed/merged_papers.jsonl"
    )

    merger.run()
