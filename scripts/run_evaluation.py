"""Run evaluation of the system."""
import asyncio
import logging
from app.evaluation.evaluate_rag import evaluate_rag
from app.evaluation.evaluate_graphrag import evaluate_graphrag
from app.evaluation.compare_results import compare_results

logger = logging.getLogger(__name__)


async def run_evaluation():
    """Run evaluation of RAG and GraphRAG systems."""
    logger.info("Starting evaluation...")

    # TODO: Load benchmark questions and expected answers
    questions = []
    expected_answers = []

    # Evaluate RAG
    rag_results = await evaluate_rag(questions, expected_answers)
    logger.info(f"RAG Results: {rag_results}")

    # Evaluate GraphRAG
    graphrag_results = await evaluate_graphrag(questions, expected_answers)
    logger.info(f"GraphRAG Results: {graphrag_results}")

    # Compare results
    comparison = await compare_results(rag_results, graphrag_results)
    logger.info(f"Comparison: {comparison}")


if __name__ == "__main__":
    asyncio.run(run_evaluation())
