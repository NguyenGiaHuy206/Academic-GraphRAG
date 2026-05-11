import os
import requests
import json
import time

from pathlib import Path
from dotenv import load_dotenv

load_dotenv()


class OpenAlexLoader:

    BASE_URL = "https://api.openalex.org/works"
    topics = [
        "large language model",
        "retrieval augmented generation",
        "knowledge graph reasoning",
        "graph neural network",
        "multi agent llm",
        "tool augmented llm",
        "llm reasoning"
    ]

    def __init__(
        self,
        per_page=200,
        max_pages=5,
        output_path="data/raw/openalex/papers.jsonl"
    ):

        self.per_page = per_page
        self.max_pages = max_pages
        self.output_path = output_path
        self.email = os.getenv("OPENALEX_EMAIL")

    def fetch_papers(self):
        all_papers = []
        seen_ids = set()
        for topic in self.topics:
            print(f"\nFetching topic: {topic}")
            for page in range(1, self.max_pages + 1):
                params = {
                    "search": topic,
                    "per-page": self.per_page,
                    "page": page,
                    "mailto": self.email,
                    "select": ",".join([
                        "id",
                        "title",
                        "abstract_inverted_index",
                        "publication_year",
                        "referenced_works",
                        "cited_by_count",
                        "concepts",
                        "authorships"
                    ])
                }
                try:
                    response = requests.get(
                        self.BASE_URL,
                        params=params,
                        timeout=30
                    )
                    response.raise_for_status()
                except requests.exceptions.RequestException as e:

                    print(
                        f"Request failed "
                        f"for topic {topic}, page {page}: {e}"
                    )
                    continue
                data = response.json()
                papers = data["results"]
                print(
                    f"Fetched topic={topic}, "
                    f"page={page}, "
                    f"papers={len(papers)}"
                )
                for paper in papers:
                    paper_id = paper.get("id")
                    if paper_id not in seen_ids:
                        seen_ids.add(paper_id)
                        all_papers.append(paper)
                time.sleep(1)

        print(f"\nTotal unique papers: {len(all_papers)}")

        return all_papers

    def reconstruct_abstract(self, inverted_index):
        if not inverted_index:
            return ""

        words = []

        for word, positions in inverted_index.items():
            for pos in positions:
                words.append((pos, word))

        words.sort()

        abstract = " ".join([word for pos, word in words])

        return abstract

    def normalize_paper(self, paper):
        abstract = self.reconstruct_abstract(
            paper.get("abstract_inverted_index")
        )

        if not abstract:
            return None

        authors = []

        for author in paper.get("authorships", []):
            if author.get("author"):
                authors.append(
                    author["author"]["display_name"]
                )

        concepts = []

        for concept in paper.get("concepts", []):
            if concept.get("score", 0) > 0.5:
                concepts.append(concept["display_name"])

        normalized = {
            "id": paper.get("id"),
            "title": paper.get("title"),
            "abstract": abstract,
            "year": paper.get("publication_year"),
            "authors": authors,
            "concepts": concepts,
            "citations": paper.get("cited_by_count"),
            "references": paper.get("referenced_works")
        }

        return normalized

    def save_jsonl(self, papers):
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

    def run(self):

        raw_papers = self.fetch_papers()

        normalized_papers = []

        for paper in raw_papers:

            normalized = self.normalize_paper(paper)

            if normalized:
                normalized_papers.append(normalized)

        self.save_jsonl(normalized_papers)

        return normalized_papers


if __name__ == "__main__":
    loader = OpenAlexLoader(
        per_page=200,
        max_pages=30,
        output_path="data/raw/openalex/papers.jsonl"
    )
    loader.run()
