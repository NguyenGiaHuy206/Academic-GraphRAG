# remove_references() remove_appendix() remove_acknowledgement()

import os
import re

class PDFCleaner:
    def __init__(self, input_dir: str, output_dir: str):
        self.input_dir = input_dir
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def clean_text(self, text: str) -> str:
        """Clean extracted text."""
        text = text.replace("\r\n", "\n").replace("\r", "\n")
        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r"\n{3,}", "\n\n", text)

        stop_section = re.search(
            r"(?im)^\s*(references|bibliography|appendix|acknowledg(e)?ments?)\s*$",
            text
        )
        if stop_section:
            text = text[:stop_section.start()]

        return text.strip()

    def process_texts(self):
        for filename in os.listdir(self.input_dir):
            if not filename.endswith(".txt"):
                continue
            input_path = os.path.join(self.input_dir, filename)
            with open(input_path, "r", encoding="utf-8") as f:
                text = f.read()
            cleaned_text = self.clean_text(text)
            save_path = os.path.join(self.output_dir, filename)
            with open(save_path, "w", encoding="utf-8") as f:
                f.write(cleaned_text)

    def run(self):
        self.process_texts()

if __name__ == "__main__":
    input_dir = "data/full_texts"
    output_dir = "data/cleaned_texts"
    cleaner = PDFCleaner(input_dir, output_dir)
    cleaner.run()
