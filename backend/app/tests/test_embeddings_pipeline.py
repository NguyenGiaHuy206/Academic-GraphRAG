"""Tests for embedding artifact storage."""
import asyncio
import json

import numpy as np
import pytest

from backend.app.embeddings.generate_embeddings import store_embeddings
from backend.app.tests.test_helpers import make_test_dir, remove_test_dir


def test_store_embeddings_writes_jsonl_and_numpy():
    test_dir = make_test_dir("embeddings")
    try:
        output_path = test_dir / "chunk_embeddings.jsonl"
        vectors_path = test_dir / "embeddings.npy"
        metadata = [
            {
                "chunk_id": "paper-1::chunk_0",
                "paper_id": "paper-1",
                "section": "introduction",
                "text": "Some evidence text.",
            }
        ]
        embeddings = [np.array([0.1, 0.2, 0.3], dtype=np.float32)]

        asyncio.run(store_embeddings(
            embeddings=embeddings,
            metadata=metadata,
            output_path=str(output_path),
            vectors_path=str(vectors_path),
        ))

        rows = [
            json.loads(line)
            for line in output_path.read_text(encoding="utf-8").splitlines()
        ]
        vector_array = np.load(vectors_path)

        assert vector_array.shape == (1, 3)
        assert rows[0]["chunk_id"] == "paper-1::chunk_0"
        assert rows[0]["embedding_index"] == 0
        assert rows[0]["embedding"] == pytest.approx([0.1, 0.2, 0.3])
    finally:
        remove_test_dir(test_dir)


def test_store_embeddings_rejects_length_mismatch():
    test_dir = make_test_dir("embedding_mismatch")
    try:
        with pytest.raises(ValueError, match="same length"):
            asyncio.run(store_embeddings(
                embeddings=[],
                metadata=[{"chunk_id": "missing-vector"}],
                output_path=str(test_dir / "chunk_embeddings.jsonl"),
                vectors_path=str(test_dir / "embeddings.npy"),
            ))
    finally:
        remove_test_dir(test_dir)
