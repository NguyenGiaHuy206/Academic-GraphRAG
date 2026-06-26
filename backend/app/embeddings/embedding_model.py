"""Embedding model wrapper."""
from typing import List, Union
import numpy as np


_MODEL_CACHE = {}


class EmbeddingModel:
    """Wrapper for embedding models."""

    def __init__(self, model_name: str = "BAAI/bge-large-en-v1.5"):
        self.model_name = model_name
        self.model = None
        self._load_model()

    def _load_model(self):
        """Load embedding model."""
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError as exc:
            raise ImportError(
                "sentence-transformers is required for embedding generation. "
                "Install project requirements before running this pipeline."
            ) from exc

        if self.model_name not in _MODEL_CACHE:
            _MODEL_CACHE[self.model_name] = SentenceTransformer(self.model_name)
        self.model = _MODEL_CACHE[self.model_name]

    def embed(self, texts: Union[str, List[str]]) -> Union[np.ndarray, List[np.ndarray]]:
        """Generate embeddings for texts."""
        single_input = isinstance(texts, str)
        input_texts = [texts] if single_input else texts

        embeddings = self.model.encode(
            input_texts,
            normalize_embeddings=True,
            show_progress_bar=False
        )
        embeddings = np.asarray(embeddings, dtype=np.float32)

        if single_input:
            return embeddings[0]
        return [embedding for embedding in embeddings]
