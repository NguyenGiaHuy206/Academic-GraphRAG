"""Data preprocessing utilities."""
from typing import Dict, Any, List
import re
from envs.file_project.Lib import json


def load_jsonl(file_path: str):
    """Load JSONL file."""
    with open(file_path, "r", encoding="utf-8") as f:
        return [json.loads(line) for line in f]
    
    
def clean_paper(paper: Dict[str, Any]) -> Dict[str, Any]:
    """Clean and normalize paper data."""
    # Example cleaning steps (replace with actual logic):
    # cleaned["title"] = cleaned["title"].strip()
    # cleaned["abstract"] = cleaned["abstract"].strip()
    


def clean_text(text):
    """Clean text by removing extra whitespace and special characters."""
    text = text.lower()
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"\s*\(\s*\)\s*", " ", text)
    text = re.sub(r"[^\w\s]", "", text) 
    return text.strip()

def remove_duplicates(papers: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Remove duplicate papers."""
    seen = set()
    unique_papers = []
    for paper in papers:
        key = paper.get("id") 
        if key not in seen:
            seen.add(key)
            unique_papers.append(paper)
    return unique_papers


def save_jsonl():
    """Save papers to JSONL file."""
