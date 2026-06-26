"""Tests for PDF text cleaning and paper object building."""
import json

from backend.pdf_processing.paper_builder import PaperBuilder
from backend.pdf_processing.pdf_cleaner import PDFCleaner
from backend.app.tests.test_helpers import make_test_dir, remove_test_dir


def test_pdf_cleaner_removes_tail_sections():
    text = (
        "Introduction\n"
        "Useful body text.\n\n"
        "References\n"
        "[1] This should be removed.\n\n"
        "Appendix\n"
        "This should also be removed."
    )

    cleaned = PDFCleaner(input_dir=".", output_dir=".").clean_text(text)

    assert cleaned == "Introduction\nUseful body text."
    assert "References" not in cleaned
    assert "Appendix" not in cleaned


def test_paper_builder_merges_metadata_with_cleaned_text():
    test_dir = make_test_dir("paper_builder")
    try:
        input_dir = test_dir / "cleaned_texts"
        input_dir.mkdir()
        metadata_path = test_dir / "filtered_papers.jsonl"
        output_path = test_dir / "full_papers.jsonl"

        metadata = {
            "id": "http://arxiv.org/abs/2401.12345",
            "title": "A Test Paper",
            "abstract": "A useful abstract.",
            "authors": ["Ada Lovelace"],
            "concepts": ["GraphRAG"],
            "references": ["ref-1"],
            "citations": 7,
            "institutions": ["Example University"],
            "source": "arxiv",
            "pdf_url": "http://arxiv.org/pdf/2401.12345",
        }
        metadata_path.write_text(json.dumps(metadata) + "\n", encoding="utf-8")
        (input_dir / "abs_2401.12345.txt").write_text(
            "Cleaned full text.",
            encoding="utf-8",
        )

        papers = PaperBuilder(
            input_dir=str(input_dir),
            output_path=str(output_path),
            metadata_path=str(metadata_path),
        ).run()

        assert len(papers) == 1
        assert papers[0]["title"] == "A Test Paper"
        assert papers[0]["authors"] == ["Ada Lovelace"]
        assert papers[0]["full_text"] == "Cleaned full text."

        saved = [
            json.loads(line)
            for line in output_path.read_text(encoding="utf-8").splitlines()
        ]
        assert saved == papers
    finally:
        remove_test_dir(test_dir)
