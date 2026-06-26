"""Build knowledge graph."""
import re
from typing import List, Dict, Any


def _node(node_id: str, label: str, node_type: str, **properties) -> Dict[str, Any]:
    return {
        "id": node_id,
        "label": label,
        "node_type": node_type,
        "properties": properties,
    }


def _edge(source: str, target: str, relation_type: str, **properties) -> Dict[str, Any]:
    return {
        "source": source,
        "target": target,
        "relation_type": relation_type,
        "properties": properties,
    }


def _slug(value: str) -> str:
    value = re.sub(r"[^a-zA-Z0-9]+", "_", str(value).strip().lower())
    return value.strip("_") or "unknown"


async def build_graph_from_papers(papers: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Build knowledge graph from papers."""
    nodes: Dict[str, Dict[str, Any]] = {}
    edges: List[Dict[str, Any]] = []

    for paper in papers:
        paper_id = str(paper.get("id") or paper.get("paper_id") or paper.get("title"))
        if not paper_id:
            continue

        nodes[paper_id] = _node(
            paper_id,
            paper.get("title") or paper_id,
            "Paper",
            year=paper.get("year"),
            source=paper.get("source"),
            citations=paper.get("citations", 0),
        )

        for author in paper.get("authors", []) or []:
            author_id = f"author:{_slug(author)}"
            nodes.setdefault(author_id, _node(author_id, author, "Author"))
            edges.append(_edge(paper_id, author_id, "AUTHORED_BY"))

        for concept in paper.get("concepts", []) or []:
            concept_id = f"concept:{_slug(concept)}"
            nodes.setdefault(concept_id, _node(concept_id, concept, "Concept"))
            edges.append(_edge(paper_id, concept_id, "HAS_TOPIC"))

        for institution in paper.get("institutions", []) or []:
            institution_id = f"institution:{_slug(institution)}"
            nodes.setdefault(
                institution_id,
                _node(institution_id, institution, "Institution"),
            )
            edges.append(_edge(paper_id, institution_id, "AFFILIATED_WITH"))

        for reference in paper.get("references", []) or []:
            if not reference:
                continue
            reference_id = str(reference)
            nodes.setdefault(reference_id, _node(reference_id, reference_id, "Paper"))
            edges.append(_edge(paper_id, reference_id, "CITES"))

    return {
        "nodes": list(nodes.values()),
        "edges": edges,
    }


async def extract_entities(text: str) -> List[Dict[str, Any]]:
    """Extract entities from text."""
    candidates = re.findall(
        r"\b(?:[A-Z][A-Za-z0-9-]+(?:\s+[A-Z][A-Za-z0-9-]+){0,4})\b",
        text or "",
    )
    seen = set()
    entities = []
    for candidate in candidates:
        normalized = candidate.strip()
        if len(normalized) < 3 or normalized in seen:
            continue
        seen.add(normalized)
        entities.append({
            "id": f"entity:{_slug(normalized)}",
            "label": normalized,
            "entity_type": "Mention",
        })
    return entities


async def extract_relationships(text: str, entities: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Extract relationships between entities."""
    relationships = []
    labels = [entity["label"] for entity in entities]
    for index, source in enumerate(labels):
        for target in labels[index + 1:]:
            if source in text and target in text:
                relationships.append({
                    "source": f"entity:{_slug(source)}",
                    "target": f"entity:{_slug(target)}",
                    "relation_type": "CO_MENTIONED_WITH",
                })
    return relationships
