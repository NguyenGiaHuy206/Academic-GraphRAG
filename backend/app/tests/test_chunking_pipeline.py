"""Tests for chunking utilities and pipeline."""
import json

from backend.app.chunking.chunk_pipeline import ChunkPipeline
from backend.app.chunking.semantic_chunker import SemanticChunker
from backend.app.tests.test_helpers import make_test_dir, remove_test_dir
from backend.app.utils.tokenizer import Tokenizer


def test_tokenizer_counts_stable_word_tokens():
    tokenizer = Tokenizer()

    assert tokenizer.get_tokens("Graph-RAG v1.5 works.") == [
        "Graph-RAG",
        "v1.5",
        "works",
    ]
    assert tokenizer.count_tokens("Graph-RAG v1.5 works.") == 3


def test_semantic_chunker_preserves_sections_and_metadata():
    paper = {
        "id": "paper-1",
        "full_text": (
            "Abstract\n"
            "This paper studies graph retrieval. It uses citation evidence.\n\n"
            "Introduction\n"
            "Retrieval augmented generation uses external context. "
            "Graph retrieval adds structured paths. "
            "The chunker should preserve sections.\n\n"
            "Methods\n"
            "We split text by sentence. We add overlap between chunks."
        ),
    }

    chunks = SemanticChunker(
        max_tokens=14,
        overlap_tokens=4,
        min_chunk_tokens=3,
    ).chunk_paper(paper)

    assert chunks
    assert {chunk["section"] for chunk in chunks} >= {
        "abstract",
        "introduction",
        "methods",
    }
    assert all(chunk["paper_id"] == "paper-1" for chunk in chunks)
    assert all(chunk["chunk_id"].startswith("paper-1::chunk_") for chunk in chunks)
    assert all(chunk["text"] for chunk in chunks)
    assert [chunk["chunk_index"] for chunk in chunks] == list(range(len(chunks)))


def test_chunk_pipeline_writes_jsonl():
    test_dir = make_test_dir("chunk_pipeline")
    try:
        input_path = test_dir / "full_papers.jsonl"
        output_path = test_dir / "paper_chunks.jsonl"
        paper = {
            "id": "paper-2",
            "title": "Pipeline Test",
            "full_text": (
                "Introduction\n"
                "This is the first sentence. This is the second sentence.\n\n"
                "Conclusion\n"
                "This is the final sentence."
            ),
        }
        input_path.write_text(json.dumps(paper) + "\n", encoding="utf-8")

        chunks = ChunkPipeline(
            input_path=str(input_path),
            output_path=str(output_path),
            max_tokens=10,
            overlap_tokens=2,
        ).run()

        saved_chunks = [
            json.loads(line)
            for line in output_path.read_text(encoding="utf-8").splitlines()
        ]
        assert saved_chunks == chunks
        assert len(saved_chunks) >= 2
        assert {chunk["paper_id"] for chunk in saved_chunks} == {"paper-2"}
    finally:
        remove_test_dir(test_dir)
