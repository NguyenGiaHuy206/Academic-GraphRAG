"""Answer generation from retrieved academic context."""
import re
from typing import Any, Dict, List

try:
    from app.config import settings
    from app.llm.citation_reasoning import CitationReasoning
    from app.llm.llm_client import LLMClient
except ImportError:
    from backend.app.config import settings
    from backend.app.llm.citation_reasoning import CitationReasoning
    from backend.app.llm.llm_client import LLMClient


class AnswerGenerator:
    """Generate English academic answers using an LLM or deterministic synthesis."""

    def __init__(self, llm_client: LLMClient = None):
        self.llm_client = llm_client or LLMClient(
            api_key=settings.openai_api_key,
            model=settings.openai_model,
            temperature=settings.openai_temperature,
        )
        self.citation_reasoning = CitationReasoning()

    async def generate_answer(
        self,
        query: str,
        context: str,
        sources: List[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Generate an answer from query and retrieved context."""
        if context and settings.openai_api_key:
            answer = await self.llm_client.generate_with_context(query, context)
        else:
            answer = self._synthesized_answer(query, context, sources or [])
        return {
            "answer": answer,
            "confidence": 0.8 if context else 0.2,
            "reasoning": "Generated from retrieved context." if context else "No context was available.",
        }

    async def generate_answer_with_citations(
        self,
        query: str,
        context: str,
        sources: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Generate an answer and attach citation metadata."""
        result = await self.generate_answer(query, context, sources)
        citations = await self.citation_reasoning.extract_citations(
            result["answer"],
            context,
        )
        if not citations:
            citations = [
                {
                    "source": str(source.get("paper_id") or source.get("id") or source.get("source", "")),
                    "title": self._clean_title(source.get("title") or source.get("source") or "Retrieved source"),
                    "url": source.get("metadata", {}).get("pdf_url") if isinstance(source.get("metadata"), dict) else None,
                    "relevance": float(source.get("score", 0.0) or 0.0),
                }
                for source in sources[:5]
            ]
        result["citations"] = citations
        return result

    def _synthesized_answer(
        self,
        query: str,
        context: str,
        sources: List[Dict[str, Any]],
    ) -> str:
        if not context:
            return "I could not find enough retrieved context to answer the question."

        blocks = self._parse_context_blocks(context)
        if not blocks:
            return "I found sources, but they did not contain usable text for an answer."

        topic = self._extract_topic(query)
        return "\n\n".join(
            part for part in [
                self._intro(topic, query),
                self._academic_summary(query, blocks),
                self._related_papers(sources, blocks),
            ]
            if part
        )

    def _intro(self, topic: str, query: str) -> str:
        topic = topic or "this topic"
        if self._is_knowledge_graph_topic(topic, query):
            return (
                "A knowledge graph is a structured representation of knowledge in which "
                "entities are modeled as nodes and relationships are modeled as edges. "
                "In academic and industrial settings, knowledge graphs are used to integrate "
                "heterogeneous information, support structured querying, enable reasoning, "
                "perform link prediction, and improve retrieval or question-answering systems."
            )
        return (
            f"{topic} is discussed in the retrieved papers as a research topic with "
            "associated methods, applications, evidence, and open challenges."
        )

    def _academic_summary(self, query: str, blocks: List[Dict[str, str]]) -> str:
        claims = self._evidence_claims(query, blocks)
        if not claims:
            return ""
        lines = ["Summary from the retrieved evidence:"]
        for claim in claims:
            lines.append(f"- {claim}")
        return "\n".join(lines)

    def _evidence_claims(self, query: str, blocks: List[Dict[str, str]], limit: int = 4) -> List[str]:
        query_terms = set(re.findall(r"[a-z0-9]+", query.lower()))
        scored = []
        for block in blocks:
            clean_text = self._clean_text(block["text"])
            terms = set(re.findall(r"[a-z0-9]+", clean_text.lower()))
            score = len(query_terms.intersection(terms))
            scored.append((score, block, clean_text))
        scored.sort(key=lambda item: item[0], reverse=True)

        claims = []
        seen = set()
        for _, block, text in scored:
            sentence = self._first_relevant_sentence(text, query_terms)
            if not sentence:
                continue
            key = sentence.lower()
            if key in seen:
                continue
            seen.add(key)
            claims.append(f"{sentence} [{block['number']}]")
            if len(claims) >= limit:
                break
        return claims

    def _related_papers(
        self,
        sources: List[Dict[str, Any]],
        blocks: List[Dict[str, str]],
        limit: int = 5,
    ) -> str:
        papers = self._collect_related_papers(sources, blocks, limit)
        if not papers:
            return ""
        lines = ["Related papers:"]
        for index, paper in enumerate(papers, start=1):
            lines.append(self._format_paper_line(index, paper))
        return "\n".join(lines)

    def _collect_related_papers(
        self,
        sources: List[Dict[str, Any]],
        blocks: List[Dict[str, str]],
        limit: int,
    ) -> List[Dict[str, Any]]:
        seen = set()
        papers = []
        for source in sources:
            metadata = source.get("metadata") if isinstance(source.get("metadata"), dict) else {}
            paper_id = source.get("paper_id") or source.get("id") or metadata.get("paper_id")
            title = self._clean_title(source.get("title") or metadata.get("title") or "")
            url = source.get("pdf_url") or metadata.get("pdf_url")
            score = float(source.get("score", 0.0) or 0.0)
            if not title:
                continue
            key = paper_id or title
            if key in seen:
                continue
            seen.add(key)
            papers.append({
                "title": title,
                "paper_id": paper_id,
                "url": url,
                "score": score,
            })
            if len(papers) >= limit:
                break

        if papers:
            return papers

        for block in blocks[:limit]:
            papers.append({
                "title": self._clean_title(block["title"]),
                "paper_id": block["source"],
                "url": None,
                "score": None,
            })
        return papers

    def _format_paper_line(self, index: int, paper: Dict[str, Any]) -> str:
        score = paper.get("score")
        score_text = f", score={score:.3f}" if isinstance(score, float) else ""
        url_text = f", URL: {paper['url']}" if paper.get("url") else ""
        return f"{index}. {paper['title']} ({paper.get('paper_id')}{score_text}{url_text})"

    def _parse_context_blocks(self, context: str) -> List[Dict[str, str]]:
        blocks = []
        current = None
        for line in context.splitlines():
            header = re.match(r"^\[(\d+)\]\s+(.+?)\s+\((.+?)\)$", line.strip())
            if header:
                if current:
                    blocks.append(current)
                current = {
                    "number": header.group(1),
                    "title": self._clean_title(header.group(2)),
                    "source": header.group(3),
                    "text": "",
                }
                continue
            if current and line.strip() and not line.startswith("URL:"):
                current["text"] = f"{current['text']} {line.strip()}".strip()
        if current:
            blocks.append(current)
        return blocks

    def _extract_topic(self, query: str) -> str:
        text = query.strip()
        patterns = [
            r"what\s+is\s+(.+?)(?:\?|$)",
            r"what\s+are\s+(.+?)(?:\?|$)",
            r"define\s+(.+?)(?:\?|$)",
            r"explain\s+(.+?)(?:\?|$)",
        ]
        for pattern in patterns:
            match = re.search(pattern, text, flags=re.IGNORECASE)
            if match:
                return match.group(1).strip(" ?.,")
        return text.strip(" ?.,")

    def _first_relevant_sentence(self, text: str, query_terms: set) -> str:
        sentences = re.split(r"(?<=[.!?])\s+", text.strip())
        best = ""
        best_score = -1
        for sentence in sentences:
            sentence = self._clean_sentence(sentence)
            if not self._is_useful_sentence(sentence):
                continue
            terms = set(re.findall(r"[a-z0-9]+", sentence.lower()))
            score = len(query_terms.intersection(terms))
            if score > best_score:
                best = sentence
                best_score = score
        return best[:500].strip()

    def _clean_text(self, text: str) -> str:
        text = re.sub(r"[\x00-\x1f\x7f]", " ", text or "")
        text = re.sub(r"\s+", " ", text)
        return text.strip()

    def _clean_sentence(self, sentence: str) -> str:
        sentence = self._clean_text(sentence)
        sentence = re.sub(r"^\d+(?:\.\d+)*\s*", "", sentence)
        sentence = re.sub(r"^[^\w]+", "", sentence)
        return sentence.strip()

    def _is_useful_sentence(self, sentence: str) -> bool:
        if len(sentence.split()) < 8:
            return False
        if sentence.endswith("?"):
            return False
        if re.match(r"^(what|which|how|why|when|where)\b", sentence.lower()):
            return False
        if len(set(sentence.lower().split())) < 5:
            return False
        return True

    def _clean_title(self, title: str) -> str:
        title = self._clean_text(str(title or ""))
        if not title:
            return ""
        return title[:1].upper() + title[1:]

    def _is_knowledge_graph_topic(self, topic: str, query: str) -> bool:
        text = f"{topic} {query}".lower()
        return "knowledge graph" in text or "knowledge graphs" in text
