"""Citation reasoning and extraction."""
import re
from typing import Dict, Any, List


class CitationReasoning:
    """Extract and reason about citations."""

    async def extract_citations(self, answer: str, context: str) -> List[Dict[str, Any]]:
        """Extract citations from answer."""
        cited_numbers = sorted(set(re.findall(r"\[(\d+)\]", answer or "")))
        context_sources = self._parse_context_sources(context)
        citations = []

        for number in cited_numbers:
            source = context_sources.get(number)
            if source:
                citations.append(source)

        if citations:
            return citations

        return list(context_sources.values())[:3]

    async def verify_citations(self, answer: str, citations: List[Dict[str, Any]], context: str) -> List[Dict[str, Any]]:
        """Verify citations against context."""
        context_lower = (context or "").lower()
        verified = []
        for citation in citations:
            title = str(citation.get("title") or citation.get("source") or "")
            source = str(citation.get("source") or "")
            is_supported = (
                bool(title and title.lower() in context_lower)
                or bool(source and source.lower() in context_lower)
            )
            item = dict(citation)
            item["verified"] = is_supported
            item["confidence"] = citation.get("confidence", 0.8 if is_supported else 0.3)
            verified.append(item)
        return verified

    def _parse_context_sources(self, context: str) -> Dict[str, Dict[str, Any]]:
        sources = {}
        lines = (context or "").splitlines()
        for index, line in enumerate(lines):
            match = re.match(r"^\[(\d+)\]\s+(.+?)\s+\((.+?)\)$", line)
            if not match:
                continue
            number, title, source = match.groups()
            url = None
            if index + 1 < len(lines) and lines[index + 1].startswith("URL:"):
                url = lines[index + 1].replace("URL:", "", 1).strip() or None
            sources[number] = {
                "source": source,
                "title": title,
                "url": url,
                "relevance": 1.0 / max(int(number), 1),
            }
        return sources
