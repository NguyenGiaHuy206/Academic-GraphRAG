# This module is responsible for building the paper objects from the raw data extracted from the PDFs. It takes the raw data and processes it to create structured paper objects that can be used for further analysis and querying.
# {id": "...",
#  "title": "...",
#  "abstract": "...",
#   "full_text": "...",
#   "authors": [...],
#  "concepts": [...],
#   "references": [...]
#}

import os
import json
from pathlib import Path
from typing import List, Dict, Any, Optional
from urllib.parse import urlparse

class PaperBuilder:
    def __init__(
        self,
        input_dir: str,
        output_path: str,
        metadata_path: Optional[str] = None
    ):
        self.input_dir = input_dir
        self.output_path = output_path
        self.metadata_path = metadata_path

    def load_metadata(self) -> Dict[str, Dict[str, Any]]:
        """Load metadata keyed by the same stable file id used for PDFs."""
        if not self.metadata_path:
            return {}

        metadata = {}
        with open(self.metadata_path, "r", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                paper = json.loads(line)
                metadata[self.file_stem_for_paper(paper)] = paper
        return metadata

    def file_stem_for_paper(self, paper: Dict[str, Any]) -> str:
        paper_id = paper.get("id") or paper.get("title") or "unknown"
        parsed_id = urlparse(str(paper_id))
        stable_id = parsed_id.path.strip("/") or str(paper_id)
        safe_name = "".join(
            char if char.isalnum() or char in ("-", "_", ".") else "_"
            for char in stable_id
        ).strip("_")
        return safe_name or "unknown"

    def load_texts(self, metadata: Dict[str, Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Load extracted texts from the input directory."""
        papers = []
        for filename in os.listdir(self.input_dir):
            if not filename.endswith(".txt"):
                continue
            paper_id = filename.replace(".txt", "")
            with open(os.path.join(self.input_dir, filename), "r", encoding="utf-8") as f:
                full_text = f.read()
            paper = dict(metadata.get(paper_id, {}))
            paper["id"] = paper.get("id") or paper_id
            paper["full_text"] = full_text.strip()
            papers.append(paper)
        return papers

    def build_paper_objects(self, papers: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Build structured paper objects."""
        required_defaults = {
            "title": "",
            "abstract": "",
            "authors": [],
            "concepts": [],
            "references": [],
            "citations": 0,
            "institutions": [],
            "source": "",
            "pdf_url": ""
        }
        complete_papers = []
        for paper in papers:
            if not paper.get("full_text"):
                continue
            for key, default in required_defaults.items():
                paper.setdefault(key, default.copy() if isinstance(default, list) else default)
            complete_papers.append(paper)
        return complete_papers

    def save_papers(self, papers: List[Dict[str, Any]]):
        """Save structured paper objects to JSONL file."""
        Path(self.output_path).parent.mkdir(parents=True, exist_ok=True)
        with open(self.output_path, "w", encoding="utf-8") as f:
            for paper in papers:
                f.write(json.dumps(paper, ensure_ascii=False) + "\n")

    def run(self):
        metadata = self.load_metadata()
        raw_papers = self.load_texts(metadata)
        structured_papers = self.build_paper_objects(raw_papers)
        self.save_papers(structured_papers)
        return structured_papers

if __name__ == "__main__":
    input_dir = "data/cleaned_texts"
    output_path = "data/processed/full_papers.jsonl"
    metadata_path = "data/processed/filtered_papers.jsonl"
    builder = PaperBuilder(input_dir, output_path, metadata_path)
    builder.run()
