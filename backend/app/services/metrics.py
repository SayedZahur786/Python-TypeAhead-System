import threading
import time
from collections import deque

from app.config import settings


class MetricsCollector:
    """Tracks cache hits, DB ops, request count, and latency percentiles."""

    def __init__(self):
        self._lock = threading.Lock()
        self.cache_hits = 0
        self.cache_misses = 0
        self.db_reads = 0
        self.db_writes = 0
        self.request_count = 0
        self._latencies: deque[float] = deque(maxlen=10000)

    def record_cache_hit(self) -> None:
        with self._lock:
            self.cache_hits += 1

    def record_cache_miss(self) -> None:
        with self._lock:
            self.cache_misses += 1

    def record_db_read(self) -> None:
        with self._lock:
            self.db_reads += 1

    def record_db_write(self, count: int = 1) -> None:
        with self._lock:
            self.db_writes += count

    def record_request(self, latency_ms: float) -> None:
        with self._lock:
            self.request_count += 1
            self._latencies.append(latency_ms)

    def _percentile(self, data: list[float], p: float) -> float:
        if not data:
            return 0.0
        sorted_data = sorted(data)
        idx = int(len(sorted_data) * p / 100)
        idx = min(idx, len(sorted_data) - 1)
        return round(sorted_data[idx], 2)

    def get_metrics(self) -> dict:
        with self._lock:
            latencies = list(self._latencies)
            total_cache = self.cache_hits + self.cache_misses
            hit_rate = round(self.cache_hits / total_cache * 100, 2) if total_cache else 0.0
            return {
                "cache_hits": self.cache_hits,
                "cache_misses": self.cache_misses,
                "cache_hit_rate_percent": hit_rate,
                "db_reads": self.db_reads,
                "db_writes": self.db_writes,
                "request_count": self.request_count,
                "p50_latency_ms": self._percentile(latencies, 50),
                "p95_latency_ms": self._percentile(latencies, 95),
                "avg_latency_ms": round(sum(latencies) / len(latencies), 2) if latencies else 0.0,
            }

    def reset(self) -> None:
        with self._lock:
            self.cache_hits = 0
            self.cache_misses = 0
            self.db_reads = 0
            self.db_writes = 0
            self.request_count = 0
            self._latencies.clear()
