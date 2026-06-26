"""Pipeline for converting full paper objects into retrieval chunks."""
import json
from pathlib import Path
from typing import Any, Dict, List

try:
    from app.chunking.semantic_chunker import SemanticChunker
except ImportError:
    from backend.app.chunking.semantic_chunker import SemanticChunker


class ChunkPipeline:
    """Read full papers, chunk them, and save JSONL artifacts."""

    def __init__(
        self,
        input_path: str = "data/processed/full_papers.jsonl",
        output_path: str = "data/processed/paper_chunks.jsonl",
        max_tokens: int = 350,
        overlap_tokens: int = 60
    ):
        self.input_path = input_path
        self.output_path = output_path
        self.chunker = SemanticChunker(
            max_tokens=max_tokens,
            overlap_tokens=overlap_tokens
        )

    def load_jsonl(self, path: str) -> List[Dict[str, Any]]:
        with open(path, "r", encoding="utf-8") as f:
            return [json.loads(line) for line in f if line.strip()]

    def save_jsonl(self, chunks: List[Dict[str, Any]]):
        Path(self.output_path).parent.mkdir(parents=True, exist_ok=True)
        with open(self.output_path, "w", encoding="utf-8") as f:
            for chunk in chunks:
                f.write(json.dumps(chunk, ensure_ascii=False) + "\n")
        print(f"Saved {len(chunks)} chunks to {self.output_path}")

    def run(self) -> List[Dict[str, Any]]:
        papers = self.load_jsonl(self.input_path)
        chunks = []
        for paper in papers:
            chunks.extend(self.chunker.chunk_paper(paper))
        self.save_jsonl(chunks)
        return chunks


if __name__ == "__main__":
    pipeline = ChunkPipeline()
    pipeline.run()
