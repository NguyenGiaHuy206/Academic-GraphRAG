"""Helper utilities."""
from typing import Any, Dict, List
import json


def flatten_dict(d: Dict[str, Any], parent_key: str = '', sep: str = '_') -> Dict[str, Any]:
    """Flatten nested dictionary."""
    items = []
    for k, v in d.items():
        new_key = f"{parent_key}{sep}{k}" if parent_key else k
        if isinstance(v, dict):
            items.extend(flatten_dict(v, new_key, sep=sep).items())
        else:
            items.append((new_key, v))
    return dict(items)


def safe_json_dumps(obj: Any, **kwargs) -> str:
    """Safely serialize object to JSON."""
    try:
        return json.dumps(obj, **kwargs)
    except (TypeError, ValueError):
        return str(obj)


def truncate_text(text: str, max_length: int = 1000) -> str:
    """Truncate text to max length."""
    if len(text) <= max_length:
        return text
    return text[:max_length-3] + "..."
