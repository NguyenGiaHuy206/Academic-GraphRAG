"""Batch processing utilities for embeddings."""
from typing import List, Iterator, Any


class EmbeddingBatcher:
    """Batch processing for embeddings."""

    def __init__(self, batch_size: int = 32):
        self.batch_size = batch_size

    def batch_texts(self, texts: List[str]) -> Iterator[List[str]]:
        """Yield batches of texts."""
        for i in range(0, len(texts), self.batch_size):
            yield texts[i: i + self.batch_size]

    def batch_ids(self, ids: List[Any]) -> Iterator[List[Any]]:
        """Yield batches of IDs."""
        for i in range(0, len(ids), self.batch_size):
            yield ids[i: i + self.batch_size]
