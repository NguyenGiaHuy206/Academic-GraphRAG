"""Base classes for text chunking."""
from abc import ABC, abstractmethod
from typing import Any, Dict, List


class BaseChunker(ABC):
    """Common interface for paper chunkers."""

    def __init__(
        self,
        max_tokens: int = 350,
        overlap_tokens: int = 60
    ):
        if max_tokens <= 0:
            raise ValueError("max_tokens must be greater than 0")
        if overlap_tokens < 0:
            raise ValueError("overlap_tokens cannot be negative")
        if overlap_tokens >= max_tokens:
            raise ValueError("overlap_tokens must be smaller than max_tokens")

        self.max_tokens = max_tokens
        self.overlap_tokens = overlap_tokens

    @abstractmethod
    def chunk_paper(self, paper: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Split one paper into chunks."""
