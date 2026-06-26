"""Index vectors in vector store."""
import json
from typing import List, Dict, Any
import numpy as np

try:
    from app.config import settings
    from app.vectorstore.qdrant_client import QdrantClient
except ImportError:
    from backend.app.config import settings
    from backend.app.vectorstore.qdrant_client import QdrantClient


async def index_vectors(
    collection: str,
    vectors: List[np.ndarray],
    metadata: List[Dict[str, Any]],
    batch_size: int = 128,
):
    """Index vectors in vector store."""
    client = QdrantClient(
        url=settings.qdrant_url,
        api_key=settings.qdrant_api_key
    )
    client.upsert_vectors(collection, vectors, metadata, batch_size=batch_size)


async def update_index(collection: str, vector_ids: List[str], new_vectors: List[np.ndarray]):
    """Update existing vectors in index."""
    metadata = [{"chunk_id": vector_id} for vector_id in vector_ids]
    await index_vectors(collection, new_vectors, metadata)


class VectorIndexPipeline:
    """Load embedding artifacts and index them into Qdrant."""

    def __init__(
        self,
        input_path: str = "data/processed/chunk_embeddings.jsonl",
        collection: str = "paper_chunks",
        batch_size: int = 128,
    ):
        self.input_path = input_path
        self.collection = collection
        self.batch_size = batch_size

    def load_embedding_rows(self) -> List[Dict[str, Any]]:
        with open(self.input_path, "r", encoding="utf-8") as f:
            return [json.loads(line) for line in f if line.strip()]

    def split_vectors_and_metadata(
        self,
        rows: List[Dict[str, Any]]
    ) -> tuple[List[np.ndarray], List[Dict[str, Any]]]:
        vectors = []
        metadata = []

        for row in rows:
            embedding = row.get("embedding")
            if not embedding:
                continue

            payload = dict(row)
            payload.pop("embedding", None)
            vectors.append(np.asarray(embedding, dtype=np.float32))
            metadata.append(payload)

        return vectors, metadata

    async def run(self):
        rows = self.load_embedding_rows()
        vectors, metadata = self.split_vectors_and_metadata(rows)
        await index_vectors(
            self.collection,
            vectors,
            metadata,
            batch_size=self.batch_size,
        )
        print(f"Indexed {len(vectors)} vectors into Qdrant collection '{self.collection}'")
        return len(vectors)


if __name__ == "__main__":
    import asyncio

    asyncio.run(VectorIndexPipeline().run())
