#Input: data/pdfs/ 
# Output: full text of the papers in data/full_texts/
# Task:
# extract text from PDFs
import os
from pathlib import Path

try:
    import pymupdf
except ImportError:
    import fitz as pymupdf

class PDFExtractor:
    def __init__(self, input_dir: str, output_dir: str):
        self.input_dir = input_dir
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def extract_text(self, pdf_path: str) -> str:
        """Extract text from a PDF file."""
        doc = None
        try:
            doc = pymupdf.open(pdf_path)
            pages = []
            for page in doc:
                pages.append(page.get_text())
            return "\n".join(pages)
        except Exception as e:
            print(f"Error extracting {pdf_path}: {e}")
            return ""
        finally:
            if doc is not None:
                doc.close()

    def process_pdfs(self):
        pdf_files = Path(self.input_dir).glob("*.pdf")
        for pdf_file in pdf_files:
            text = self.extract_text(str(pdf_file))
            if text:
                output_path = os.path.join(self.output_dir, f"{pdf_file.stem}.txt")
                with open(output_path, "w", encoding="utf-8") as f:
                    f.write(text)

    def run(self):
        self.process_pdfs()

if __name__ == "__main__":
    input_dir = "data/pdfs"
    output_dir = "data/full_texts"
    extractor = PDFExtractor(input_dir, output_dir)
    extractor.run()
