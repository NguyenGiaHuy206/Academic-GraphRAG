"""Tokenization utilities."""
from typing import List
import re


class Tokenizer:
    """Simple tokenizer for text processing."""

    TOKEN_PATTERN = re.compile(r"[A-Za-z0-9]+(?:[-_./][A-Za-z0-9]+)*")

    def tokenize(self, text: str) -> List[str]:
        """Tokenize text into words."""
        if not text:
            return []
        return self.TOKEN_PATTERN.findall(str(text))

    def count_tokens(self, text: str) -> int:
        """Count tokens in text."""
        return len(self.tokenize(text))

    def get_tokens(self, text: str) -> List[str]:
        """Get token list."""
        return self.tokenize(text)
