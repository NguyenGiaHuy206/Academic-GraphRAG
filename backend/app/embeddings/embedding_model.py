"""Embedding model wrapper."""
from typing import List, Union
import numpy as np


class EmbeddingModel:
    """Wrapper for embedding models."""

    def __init__(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2"):
        self.model_name = model_name
        self.model = None
        self._load_model()

    def _load_model(self):
        """Load embedding model."""
        # TODO: Implement model loading
        pass

    def embed(self, texts: Union[str, List[str]]) -> Union[np.ndarray, List[np.ndarray]]:
        """Generate embeddings for texts."""
        # TODO: Implement embedding generation
        pass
