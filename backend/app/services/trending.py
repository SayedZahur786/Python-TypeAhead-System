import logging
import threading
import time

from app.config import settings
from app.database import apply_trending_decay

logger = logging.getLogger(__name__)


class TrendingDecayWorker:
    """Periodically decays recent_count for all queries."""

    def __init__(self, interval: float | None = None):
        self.interval = interval or settings.trending_decay_interval_seconds
        self._running = False
        self._thread: threading.Thread | None = None

    def start(self) -> None:
        if self._running:
            return
        self._running = True
        self._thread = threading.Thread(target=self._worker, daemon=True)
        self._thread.start()
        logger.info("Trending decay worker started (interval=%ss, factor=%s)", self.interval, settings.trending_decay_factor)

    def stop(self) -> None:
        self._running = False
        if self._thread:
            self._thread.join(timeout=2)

    def _worker(self) -> None:
        while self._running:
            time.sleep(self.interval)
            affected = apply_trending_decay()
            logger.info("Trending decay applied to %d queries", affected)
