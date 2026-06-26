"""Reranking retrieved results."""
from typing import List, Dict, Any


class Reranker:
    """Rerank retrieval results."""

    def __init__(self, model_name: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"):
        self.model_name = model_name
        self.model = None
        self._load_model()

    def _load_model(self):
        """Load reranking model."""
        try:
            from sentence_transformers import CrossEncoder
        except ImportError:
            self.model = None
            return

        try:
            self.model = CrossEncoder(self.model_name)
        except Exception:
            self.model = None

    async def rerank(self, query: str, documents: List[Dict[str, Any]], top_k: int = 5) -> List[Dict[str, Any]]:
        """Rerank documents for query."""
        if not documents:
            return []

        if self.model is not None:
            pairs = [
                (query, document.get("content") or document.get("text") or "")
                for document in documents
            ]
            scores = self.model.predict(pairs)
        else:
            query_terms = set(query.lower().split())
            scores = []
            for document in documents:
                text = (document.get("content") or document.get("text") or "").lower()
                terms = set(text.split())
                scores.append(len(query_terms.intersection(terms)) / max(len(query_terms), 1))

        reranked = []
        for document, score in zip(documents, scores):
            item = dict(document)
            item["rerank_score"] = float(score)
            item["score"] = float(score)
            reranked.append(item)

        return sorted(reranked, key=lambda item: item["rerank_score"], reverse=True)[:top_k]
