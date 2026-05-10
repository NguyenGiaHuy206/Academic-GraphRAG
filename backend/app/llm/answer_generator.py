"""Answer generation from context."""
from typing import Dict, Any, List


class AnswerGenerator:
    """Generate answers using LLM and context."""

    async def generate_answer(self, query: str, context: str) -> Dict[str, Any]:
        """Generate answer from query and context."""
        # TODO: Implement answer generation
        pass

    async def generate_answer_with_citations(self, query: str, context: str, sources: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate answer with citations."""
        # TODO: Implement cited answer generation
        pass
