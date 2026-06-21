import time
from typing import Any

from app.cache.ring import ConsistentHashRing
from app.database import get_suggestions
from app.services.metrics import MetricsCollector


class SuggestionService:
    """Handles suggestion lookups with cache-aside pattern."""

    def __init__(self, cache_ring: ConsistentHashRing, metrics: MetricsCollector):
        self.cache_ring = cache_ring
        self.metrics = metrics

    def _cache_key(self, prefix: str) -> str:
        return f"suggest:{prefix.lower()}"

    def get_suggestions(self, prefix: str, limit: int = 10) -> list[dict[str, Any]]:
        if not prefix:
            return []

        prefix = prefix.lower().strip()
        cache_key = self._cache_key(prefix)
        node = self.cache_ring.get_node(cache_key)

        cached = node.get(cache_key)
        if cached is not None:
            self.metrics.record_cache_hit()
            return cached

        self.metrics.record_cache_miss()
        self.metrics.record_db_read()
        results = get_suggestions(prefix, limit)
        node.set(cache_key, results)
        return results

    def invalidate_prefixes(self, query: str) -> None:
        """Invalidate cache entries for all prefixes of a query."""
        query = query.lower()
        for i in range(1, len(query) + 1):
            prefix = query[:i]
            cache_key = self._cache_key(prefix)
            node = self.cache_ring.get_node(cache_key)
            node.delete(cache_key)

    def get_cache_debug(self, prefix: str) -> dict[str, Any]:
        prefix = prefix.lower().strip()
        cache_key = self._cache_key(prefix)
        node = self.cache_ring.get_node(cache_key)
        hit = node.get(cache_key) is not None
        return {"cacheNode": node.name, "hit": hit}
