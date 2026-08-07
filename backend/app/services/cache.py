import hashlib
import time
from collections import OrderedDict
from typing import Any, Optional


class PredictionCache:
    """In-memory LRU prediction cache with TTL support."""

    def __init__(self, max_size: int = 500, ttl_seconds: int = 3600) -> None:
        self.max_size = max_size
        self.ttl_seconds = ttl_seconds
        self._cache: OrderedDict[str, dict[str, Any]] = OrderedDict()

    @staticmethod
    def generate_hash(image_bytes: bytes) -> str:
        return hashlib.sha256(image_bytes).hexdigest()

    def get(self, image_hash: str) -> Optional[dict[str, Any]]:
        if image_hash not in self._cache:
            return None

        entry = self._cache[image_hash]
        current_time = time.time()

        if current_time - entry["timestamp"] > self.ttl_seconds:
            del self._cache[image_hash]
            return None

        self._cache.move_to_end(image_hash)
        return entry["result"]

    def set(self, image_hash: str, result: dict[str, Any]) -> None:
        if image_hash not in self._cache and len(self._cache) >= self.max_size:
            self._cache.popitem(last=False)

        self._cache[image_hash] = {
            "hash": image_hash,
            "result": result,
            "timestamp": time.time(),
        }
        self._cache.move_to_end(image_hash)

    def clear(self) -> None:
        self._cache.clear()
