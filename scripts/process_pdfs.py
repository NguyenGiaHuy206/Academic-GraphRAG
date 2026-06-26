"""Production PDF processing pipeline.

Runs:
filtered_papers.jsonl -> PDFs -> raw text -> cleaned text -> full_papers.jsonl
"""
import argparse
import json
import sys
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

def count_jsonl(path: str) -> int:
    file_path = Path(path)
    if not file_path.exists():
        return 0
    with open(file_path, "r", encoding="utf-8") as f:
        return sum(1 for line in f if line.strip())


def count_files(path: str, suffix: str) -> int:
    directory = Path(path)
    if not directory.exists():
        return 0
    return sum(1 for item in directory.glob(f"*{suffix}") if item.is_file())


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Download, extract, clean, and merge PDF full text.")
    parser.add_argument("--metadata", default="data/processed/filtered_papers.jsonl")
    parser.add_argument("--pdf-dir", default="data/pdfs")
    parser.add_argument("--raw-text-dir", default="data/full_texts")
    parser.add_argument("--clean-text-dir", default="data/cleaned_texts")
    parser.add_argument("--output", default="data/processed/full_papers.jsonl")
    parser.add_argument("--skip-download", action="store_true")
    parser.add_argument("--skip-extract", action="store_true")
    parser.add_argument("--skip-clean", action="store_true")
    return parser


def main():
    load_dotenv()
    args = build_parser().parse_args()

    from backend.pdf_processing.paper_builder import PaperBuilder
    from backend.pdf_processing.pdf_cleaner import PDFCleaner
    from backend.pdf_processing.pdf_downloader import PDFDownloader

    if not args.skip_extract:
        try:
            from backend.pdf_processing.pdf_extractor import PDFExtractor
        except ImportError as exc:
            raise ImportError(
                "PyMuPDF is required for PDF extraction. Install it with: "
                "python -m pip install PyMuPDF"
            ) from exc
    else:
        PDFExtractor = None

    if not Path(args.metadata).exists():
        raise FileNotFoundError(
            f"Missing metadata file: {args.metadata}. Run scripts/download_data.py first."
        )

    if not args.skip_download:
        print("Downloading PDFs...")
        PDFDownloader(args.metadata, args.pdf_dir).run()

    if not args.skip_extract:
        print("Extracting PDF text...")
        PDFExtractor(args.pdf_dir, args.raw_text_dir).run()

    if not args.skip_clean:
        print("Cleaning extracted text...")
        PDFCleaner(args.raw_text_dir, args.clean_text_dir).run()

    print("Building full paper objects...")
    papers = PaperBuilder(
        input_dir=args.clean_text_dir,
        output_path=args.output,
        metadata_path=args.metadata,
    ).run()

    summary = {
        "metadata": count_jsonl(args.metadata),
        "pdfs": count_files(args.pdf_dir, ".pdf"),
        "raw_texts": count_files(args.raw_text_dir, ".txt"),
        "clean_texts": count_files(args.clean_text_dir, ".txt"),
        "full_papers": len(papers),
        "output": args.output,
    }
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
