# Input: filtered_papers.jsonl get the pdfs from arxiv from the urls in the jsonl file and save them to the output directory.
# Output:data/pdfs/
# Task:
# download PDF from arXiv
# download PDF from OpenAlex if OA link is available
# retry if error occurs
# skip if already exists
import os
import json
import time
import requests
from tqdm import tqdm
from urllib.parse import urlparse


class PDFDownloader:

    def __init__(self, input_path: str, output_dir: str):
        self.input_path = input_path
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def load_jsonl(self):
        """Load JSONL file."""
        with open(self.input_path, "r", encoding="utf-8") as f:
            return [json.loads(line) for line in f if line.strip()]

    def make_filename(self, paper):
        paper_id = paper.get("id") or paper.get("title") or "unknown"
        parsed_id = urlparse(str(paper_id))
        stable_id = parsed_id.path.strip("/") or str(paper_id)
        safe_name = "".join(
            char if char.isalnum() or char in ("-", "_", ".") else "_"
            for char in stable_id
        ).strip("_")
        return f"{safe_name or 'unknown'}.pdf"

    def download_pdf(self, url: str, save_path: str, retries: int = 3):
        """Download PDF from URL."""
        headers = {
            "User-Agent": "Academic-GraphRAG/1.0"
        }
        tmp_path = f"{save_path}.part"

        for attempt in range(1, retries + 1):
            try:
                with requests.get(
                    url,
                    stream=True,
                    timeout=30,
                    headers=headers
                ) as response:
                    response.raise_for_status()
                    content_type = response.headers.get("content-type", "")
                    if "pdf" not in content_type.lower() and not url.lower().endswith(".pdf"):
                        print(f"Skipping non-PDF response for {url}: {content_type}")
                        return False

                    with open(tmp_path, "wb") as f:
                        for chunk in response.iter_content(chunk_size=8192):
                            if not chunk:
                                continue
                            f.write(chunk)

                if os.path.getsize(tmp_path) == 0:
                    raise ValueError("downloaded file is empty")

                os.replace(tmp_path, save_path)
                return True

            except Exception as e:
                if os.path.exists(tmp_path):
                    os.remove(tmp_path)
                print(f"Attempt {attempt}/{retries} failed for {url}: {e}")
                if attempt < retries:
                    time.sleep(2 ** attempt)

        return False

    def process_papers(self):
        papers = self.load_jsonl()
        for paper in tqdm(papers, desc="Downloading PDFs"):
            pdf_url = paper.get("pdf_url")
            if not pdf_url:
                continue
            filename = self.make_filename(paper)
            save_path = os.path.join(self.output_dir, filename)
            if os.path.exists(save_path):
                continue  # Skip if already exists
            success = self.download_pdf(pdf_url, save_path)
            if not success:
                print(f"Failed to download {pdf_url}")

    def run(self):
        self.process_papers()


if __name__ == "__main__":
    input_path = "data/processed/filtered_papers.jsonl"
    output_dir = "data/pdfs"
    downloader = PDFDownloader(input_path, output_dir)
    downloader.run()
