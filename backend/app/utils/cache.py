"""Caching utilities."""
from typing import Any, Dict, Optional
import json


class Cache:
    """Simple in-memory cache."""

    def __init__(self, max_size: int = 1000):
        self.cache: Dict[str, Any] = {}
        self.max_size = max_size

    def get(self, key: str) -> Optional[Any]:
        """Get value from cache."""
        return self.cache.get(key)

    def set(self, key: str, value: Any):
        """Set value in cache."""
        if len(self.cache) >= self.max_size:
            # Remove oldest entry
            first_key = next(iter(self.cache))
            del self.cache[first_key]
        self.cache[key] = value

    def clear(self):
        """Clear cache."""
        self.cache.clear()
