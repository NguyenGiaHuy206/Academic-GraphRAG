"""Rebuild vector embeddings."""
import asyncio
import logging
from app.embeddings.generate_embeddings import generate_embeddings, store_embeddings

logger = logging.getLogger(__name__)


async def rebuild_vectors():
    """Rebuild all vector embeddings."""
    logger.info("Starting vector rebuild...")

    # TODO: Load papers from data directory
    papers = []
    texts = [paper.get("abstract", "") for paper in papers]

    # Generate embeddings
    embeddings = await generate_embeddings(texts)

    # Store embeddings
    await store_embeddings(embeddings, papers)

    logger.info("Vector rebuild completed!")


if __name__ == "__main__":
    asyncio.run(rebuild_vectors())
