"""Tests for vector indexing artifact loading."""
import json

import numpy as np

from backend.app.tests.test_helpers import make_test_dir, remove_test_dir
from backend.app.vectorstore.index_vectors import VectorIndexPipeline


def test_vector_index_pipeline_splits_embeddings_and_metadata():
    test_dir = make_test_dir("vector_index")
    try:
        input_path = test_dir / "chunk_embeddings.jsonl"
        rows = [
            {
                "chunk_id": "paper-1::chunk_0",
                "paper_id": "paper-1",
                "section": "abstract",
                "text": "Evidence text.",
                "embedding": [0.1, 0.2, 0.3],
            },
            {
                "chunk_id": "paper-1::chunk_1",
                "paper_id": "paper-1",
                "section": "methods",
                "text": "More evidence.",
                "embedding": [0.4, 0.5, 0.6],
            },
        ]
        input_path.write_text(
            "\n".join(json.dumps(row) for row in rows) + "\n",
            encoding="utf-8",
        )

        pipeline = VectorIndexPipeline(
            input_path=str(input_path),
            collection="paper_chunks",
        )
        loaded_rows = pipeline.load_embedding_rows()
        vectors, metadata = pipeline.split_vectors_and_metadata(loaded_rows)

        assert len(vectors) == 2
        assert all(isinstance(vector, np.ndarray) for vector in vectors)
        assert vectors[0].dtype == np.float32
        assert metadata[0]["chunk_id"] == "paper-1::chunk_0"
        assert "embedding" not in metadata[0]
    finally:
        remove_test_dir(test_dir)
