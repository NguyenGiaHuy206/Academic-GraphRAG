"""ArXiv data loader."""
from typing import List, Dict, Any
import feedparser


class ArxivLoader:
    """Load papers from ArXiv API."""

    def __init__(self, base_url: str = "http://export.arxiv.org/api/query"):
        self.base_url = base_url

    async def search_papers(self, query: str, limit: int = 100) -> List[Dict[str, Any]]:
        """Search for papers in ArXiv."""
        # TODO: Implement search logic
        pass

    async def get_paper_by_id(self, arxiv_id: str) -> Dict[str, Any]:
        """Get paper details by ArXiv ID."""
        # TODO: Implement retrieval logic
        pass
