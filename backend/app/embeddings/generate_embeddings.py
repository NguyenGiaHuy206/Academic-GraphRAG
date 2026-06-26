"""Generate and store embeddings."""
from typing import List, Dict, Any
from pathlib import Path
import json
import numpy as np

try:
    from app.config import settings
    from app.embeddings.batching import EmbeddingBatcher
    from app.embeddings.embedding_model import EmbeddingModel
except ImportError:
    from backend.app.config import settings
    from backend.app.embeddings.batching import EmbeddingBatcher
    from backend.app.embeddings.embedding_model import EmbeddingModel


async def generate_embeddings(
    texts: List[str],
    batch_size: int = 32,
    model_name: str = None
) -> List[np.ndarray]:
    """Generate embeddings for a list of texts."""
    model = EmbeddingModel(model_name or settings.embedding_model)
    batcher = EmbeddingBatcher(batch_size=batch_size)
    embeddings = []

    for batch in batcher.batch_texts(texts):
        embeddings.extend(model.embed(batch))

    return embeddings


async def store_embeddings(
    embeddings: List[np.ndarray],
    metadata: List[Dict[str, Any]],
    output_path: str = "data/processed/chunk_embeddings.jsonl",
    vectors_path: str = "data/processed/embeddings.npy"
):
    """Store embeddings in vector store."""
    if len(embeddings) != len(metadata):
        raise ValueError("embeddings and metadata must have the same length")

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    vector_array = np.asarray(embeddings, dtype=np.float32)
    np.save(vectors_path, vector_array)

    with open(output_path, "w", encoding="utf-8") as f:
        for index, item in enumerate(metadata):
            row = dict(item)
            row["embedding_index"] = index
            row["embedding"] = vector_array[index].tolist()
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    print(f"Saved {len(metadata)} embeddings to {output_path}")


class EmbeddingPipeline:
    """Generate embedding artifacts from chunk JSONL files."""

    def __init__(
        self,
        input_path: str = "data/processed/paper_chunks.jsonl",
        output_path: str = "data/processed/chunk_embeddings.jsonl",
        vectors_path: str = "data/processed/embeddings.npy",
        model_name: str = None,
        batch_size: int = None
    ):
        self.input_path = input_path
        self.output_path = output_path
        self.vectors_path = vectors_path
        self.model_name = model_name or settings.embedding_model
        self.batch_size = batch_size or settings.embedding_batch_size

    def load_chunks(self) -> List[Dict[str, Any]]:
        with open(self.input_path, "r", encoding="utf-8") as f:
            return [json.loads(line) for line in f if line.strip()]

    async def run(self) -> List[np.ndarray]:
        chunks = self.load_chunks()
        texts = [chunk.get("text", "") for chunk in chunks]
        metadata = [
            {
                "chunk_id": chunk.get("chunk_id"),
                "paper_id": chunk.get("paper_id"),
                "title": chunk.get("title", ""),
                "section": chunk.get("section"),
                "chunk_index": chunk.get("chunk_index"),
                "token_count": chunk.get("token_count"),
                "text": chunk.get("text", ""),
                "authors": chunk.get("authors", []),
                "concepts": chunk.get("concepts", []),
                "year": chunk.get("year"),
                "source": chunk.get("source", ""),
                "pdf_url": chunk.get("pdf_url", ""),
                "citations": chunk.get("citations", 0),
            }
            for chunk in chunks
        ]
        embeddings = await generate_embeddings(
            texts,
            batch_size=self.batch_size,
            model_name=self.model_name
        )
        await store_embeddings(
            embeddings,
            metadata,
            output_path=self.output_path,
            vectors_path=self.vectors_path
        )
        return embeddings


if __name__ == "__main__":
    import asyncio

    asyncio.run(EmbeddingPipeline().run())
