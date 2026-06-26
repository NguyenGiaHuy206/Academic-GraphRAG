"""Sentence and section aware chunking for academic papers."""
from __future__ import annotations

import re
from typing import Any, Dict, List, Tuple

try:
    from app.chunking.base_chunker import BaseChunker
    from app.utils.tokenizer import Tokenizer
except ImportError:
    from backend.app.chunking.base_chunker import BaseChunker
    from backend.app.utils.tokenizer import Tokenizer


class SemanticChunker(BaseChunker):
    """Create stable, sentence-aware chunks while preserving section labels."""

    SECTION_PATTERN = re.compile(
        r"(?im)^\s*(?:\d+(?:\.\d+)*\.?\s+)?"
        r"(abstract|introduction|background|related work|methodology|methods?|"
        r"experiments?|results?|discussion|limitations?|conclusion|future work)"
        r"\s*$"
    )

    SENTENCE_PATTERN = re.compile(
        r"(?<=[.!?])\s+(?=[A-Z0-9(])"
    )

    def __init__(
        self,
        max_tokens: int = 350,
        overlap_tokens: int = 60,
        min_chunk_tokens: int = 40
    ):
        super().__init__(max_tokens=max_tokens, overlap_tokens=overlap_tokens)
        self.min_chunk_tokens = min_chunk_tokens
        self.tokenizer = Tokenizer()

    def chunk_paper(self, paper: Dict[str, Any]) -> List[Dict[str, Any]]:
        text = paper.get("full_text") or ""
        if not text.strip():
            return []

        paper_id = str(paper.get("id") or paper.get("paper_id") or "unknown")
        sections = self.split_sections(text)
        chunks = []

        for section_name, section_text in sections:
            section_chunks = self.chunk_section(
                text=section_text,
                section=section_name,
                paper_id=paper_id,
                start_index=len(chunks)
            )
            for chunk in section_chunks:
                chunk.update(self.paper_metadata(paper))
            chunks.extend(section_chunks)

        return chunks

    def paper_metadata(self, paper: Dict[str, Any]) -> Dict[str, Any]:
        """Metadata copied onto every chunk for citation and filtering."""
        return {
            "title": paper.get("title", ""),
            "abstract": paper.get("abstract", ""),
            "authors": paper.get("authors", []) or [],
            "concepts": paper.get("concepts", []) or [],
            "year": paper.get("year"),
            "source": paper.get("source", ""),
            "pdf_url": paper.get("pdf_url", ""),
            "citations": paper.get("citations", 0),
        }

    def split_sections(self, text: str) -> List[Tuple[str, str]]:
        """Split text into coarse academic sections."""
        normalized_text = self.normalize_text(text)
        matches = list(self.SECTION_PATTERN.finditer(normalized_text))
        if not matches:
            return [("unknown", normalized_text)]

        sections = []
        preface = normalized_text[:matches[0].start()].strip()
        if preface:
            sections.append(("front_matter", preface))

        for index, match in enumerate(matches):
            section = self.normalize_section_name(match.group(1))
            start = match.end()
            end = matches[index + 1].start() if index + 1 < len(matches) else len(normalized_text)
            section_text = normalized_text[start:end].strip()
            if section_text:
                sections.append((section, section_text))

        return sections or [("unknown", normalized_text)]

    def chunk_section(
        self,
        text: str,
        section: str,
        paper_id: str,
        start_index: int
    ) -> List[Dict[str, Any]]:
        sentences = self.split_sentences(text)
        chunks = []
        current_sentences = []
        current_tokens = 0

        for sentence in sentences:
            sentence_tokens = self.tokenizer.count_tokens(sentence)
            if sentence_tokens == 0:
                continue

            if sentence_tokens > self.max_tokens:
                if current_sentences:
                    chunks.append(self.make_chunk(
                        paper_id,
                        section,
                        current_sentences,
                        start_index + len(chunks)
                    ))
                    current_sentences = self.overlap_sentences(current_sentences)
                    current_tokens = self.count_sentences(current_sentences)

                long_chunks = self.split_long_sentence(
                    sentence,
                    paper_id,
                    section,
                    start_index + len(chunks)
                )
                chunks.extend(long_chunks)
                current_sentences = []
                current_tokens = 0
                continue

            would_exceed = current_tokens + sentence_tokens > self.max_tokens
            if would_exceed and current_sentences:
                chunks.append(self.make_chunk(
                    paper_id,
                    section,
                    current_sentences,
                    start_index + len(chunks)
                ))
                current_sentences = self.overlap_sentences(current_sentences)
                current_tokens = self.count_sentences(current_sentences)

            current_sentences.append(sentence)
            current_tokens += sentence_tokens

        if current_sentences:
            if chunks and current_tokens < self.min_chunk_tokens:
                chunks[-1]["text"] = f"{chunks[-1]['text']} {' '.join(current_sentences)}".strip()
                chunks[-1]["token_count"] = self.tokenizer.count_tokens(chunks[-1]["text"])
            else:
                chunks.append(self.make_chunk(
                    paper_id,
                    section,
                    current_sentences,
                    start_index + len(chunks)
                ))

        return chunks

    def split_sentences(self, text: str) -> List[str]:
        parts = self.SENTENCE_PATTERN.split(text)
        return [part.strip() for part in parts if part.strip()]

    def split_long_sentence(
        self,
        sentence: str,
        paper_id: str,
        section: str,
        start_index: int
    ) -> List[Dict[str, Any]]:
        tokens = self.tokenizer.get_tokens(sentence)
        chunks = []
        step = self.max_tokens - self.overlap_tokens

        for offset in range(0, len(tokens), step):
            chunk_tokens = tokens[offset: offset + self.max_tokens]
            if not chunk_tokens:
                continue
            chunk_text = " ".join(chunk_tokens)
            chunk_index = start_index + len(chunks)
            chunks.append({
                "chunk_id": f"{paper_id}::chunk_{chunk_index}",
                "paper_id": paper_id,
                "section": section,
                "text": chunk_text,
                "chunk_index": chunk_index,
                "token_count": len(chunk_tokens)
            })

        return chunks

    def overlap_sentences(self, sentences: List[str]) -> List[str]:
        if not sentences or self.overlap_tokens == 0:
            return []

        selected = []
        token_count = 0
        for sentence in reversed(sentences):
            sentence_tokens = self.tokenizer.count_tokens(sentence)
            if selected and token_count + sentence_tokens > self.overlap_tokens:
                break
            selected.append(sentence)
            token_count += sentence_tokens

        return list(reversed(selected))

    def count_sentences(self, sentences: List[str]) -> int:
        return sum(self.tokenizer.count_tokens(sentence) for sentence in sentences)

    def make_chunk(
        self,
        paper_id: str,
        section: str,
        sentences: List[str],
        chunk_index: int
    ) -> Dict[str, Any]:
        chunk_text = " ".join(sentences).strip()
        return {
            "chunk_id": f"{paper_id}::chunk_{chunk_index}",
            "paper_id": paper_id,
            "section": section,
            "text": chunk_text,
            "chunk_index": chunk_index,
            "token_count": self.tokenizer.count_tokens(chunk_text)
        }

    def normalize_text(self, text: str) -> str:
        text = str(text).replace("\r\n", "\n").replace("\r", "\n")
        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r"\n{3,}", "\n\n", text)
        return text.strip()

    def normalize_section_name(self, section: str) -> str:
        return re.sub(r"\s+", "_", section.lower().strip())
