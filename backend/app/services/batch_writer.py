import logging
import threading
import time
from typing import Callable

from app.config import settings

logger = logging.getLogger(__name__)


class BatchWriteAggregator:
    """Accumulates search count updates and flushes to DB periodically."""

    def __init__(
        self,
        flush_callback: Callable[[dict[str, tuple[int, float]]], None],
        flush_interval: float | None = None,
        max_updates: int | None = None,
    ):
        self.flush_callback = flush_callback
        self.flush_interval = flush_interval or settings.batch_flush_interval_seconds
        self.max_updates = max_updates or settings.batch_flush_max_updates
        self._buffer: dict[str, tuple[int, float]] = {}
        self._lock = threading.Lock()
        self._total_buffered = 0
        self._total_flushes = 0
        self._total_writes = 0
        self._running = False
        self._thread: threading.Thread | None = None

    @property
    def buffer_size(self) -> int:
        with self._lock:
            return len(self._buffer)

    @property
    def total_flushes(self) -> int:
        return self._total_flushes

    @property
    def total_writes(self) -> int:
        return self._total_writes

    def add(self, query: str, count_inc: int = 1, recent_inc: float = 1.0) -> None:
        with self._lock:
            current = self._buffer.get(query, (0, 0.0))
            self._buffer[query] = (current[0] + count_inc, current[1] + recent_inc)
            self._total_buffered += 1
            should_flush = self._total_buffered >= self.max_updates

        if should_flush:
            logger.info("Batch flush triggered: max updates (%d) reached", self.max_updates)
            self.flush()

    def flush(self) -> int:
        with self._lock:
            if not self._buffer:
                return 0
            batch = dict(self._buffer)
            self._buffer.clear()
            self._total_buffered = 0

        self.flush_callback(batch)
        self._total_flushes += 1
        self._total_writes += len(batch)
        logger.info("Batch flush completed: %d queries written", len(batch))
        return len(batch)

    def start(self) -> None:
        if self._running:
            return
        self._running = True
        self._thread = threading.Thread(target=self._worker, daemon=True)
        self._thread.start()
        logger.info("Batch write worker started (interval=%ss, max=%d)", self.flush_interval, self.max_updates)

    def stop(self) -> None:
        self._running = False
        if self._thread:
            self._thread.join(timeout=2)
        self.flush()

    def _worker(self) -> None:
        while self._running:
            time.sleep(self.flush_interval)
            if self._buffer:
                logger.info("Batch flush triggered: interval (%.0fs) reached", self.flush_interval)
                self.flush()
