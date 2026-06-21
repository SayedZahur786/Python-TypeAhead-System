import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.cache.node import CacheNode
from app.cache.ring import ConsistentHashRing
from app.config import settings
from app.database import batch_increment_updates, init_db, load_csv_to_db
from app.routes import api
from app.services.batch_writer import BatchWriteAggregator
from app.services.metrics import MetricsCollector
from app.services.suggest import SuggestionService
from app.services.trending import TrendingDecayWorker

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AppState:
    def __init__(self):
        self.metrics = MetricsCollector()
        self.cache_ring = ConsistentHashRing(virtual_nodes=settings.cache_virtual_nodes)
        for i in range(1, settings.cache_node_count + 1):
            self.cache_ring.add_node(CacheNode(f"node-{i}", settings.cache_ttl_seconds))
        self.suggestion_service = SuggestionService(self.cache_ring, self.metrics)
        self.batch_writer = BatchWriteAggregator(self._on_batch_flush)
        self.trending_worker = TrendingDecayWorker()

    def _on_batch_flush(self, updates: dict) -> None:
        batch_increment_updates(updates)
        self.metrics.record_db_write(len(updates))


app_state = AppState()
api.router.app_state = app_state


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    app_state.batch_writer.start()
    app_state.trending_worker.start()
    logger.info("Application started")
    yield
    app_state.batch_writer.stop()
    app_state.trending_worker.stop()
    logger.info("Application stopped")


app = FastAPI(title="Search Typeahead System", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api.router)
