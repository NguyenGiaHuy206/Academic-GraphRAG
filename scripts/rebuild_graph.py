"""Rebuild knowledge graph from scratch."""
import asyncio
import logging
from app.graph.build_graph import build_graph_from_papers

logger = logging.getLogger(__name__)


async def rebuild_graph():
    """Rebuild the knowledge graph."""
    logger.info("Starting graph rebuild...")

    # TODO: Load papers from data directory
    papers = []

    # Build graph
    await build_graph_from_papers(papers)

    logger.info("Graph rebuild completed!")


if __name__ == "__main__":
    asyncio.run(rebuild_graph())
