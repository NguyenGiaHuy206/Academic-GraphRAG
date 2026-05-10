"""Download data from sources."""
import asyncio
import logging
from app.ingestion.openalex_loader import OpenAlexLoader
from app.ingestion.arxiv_loader import ArxivLoader

logger = logging.getLogger(__name__)


async def download_data():
    """Download papers from OpenAlex and ArXiv."""

    # Download from OpenAlex
    logger.info("Downloading data from OpenAlex...")
    openalex_loader = OpenAlexLoader(email="user@example.com")
    openalex_papers = await openalex_loader.search_papers("machine learning", limit=1000)
    logger.info(f"Downloaded {len(openalex_papers)} papers from OpenAlex")

    # Download from ArXiv
    logger.info("Downloading data from ArXiv...")
    arxiv_loader = ArxivLoader()
    arxiv_papers = await arxiv_loader.search_papers("machine learning", limit=1000)
    logger.info(f"Downloaded {len(arxiv_papers)} papers from ArXiv")

    return openalex_papers, arxiv_papers


if __name__ == "__main__":
    asyncio.run(download_data())
