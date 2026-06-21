import sys
import time
from pathlib import Path
from unittest.mock import MagicMock

import pytest

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "backend"))

from app.services.batch_writer import BatchWriteAggregator


def test_batch_accumulates_updates():
    flushed = {}

    def callback(batch):
        flushed.update(batch)

    agg = BatchWriteAggregator(callback, flush_interval=60, max_updates=100)
    agg.add("iphone", 1, 1.0)
    agg.add("iphone", 2, 1.0)
    agg.add("java tutorial", 1, 1.0)

    assert agg.buffer_size == 2
    written = agg.flush()
    assert written == 2
    assert flushed["iphone"] == (3, 2.0)
    assert flushed["java tutorial"] == (1, 1.0)


def test_batch_flush_on_max_updates():
    flushed_count = [0]

    def callback(batch):
        flushed_count[0] += len(batch)

    agg = BatchWriteAggregator(callback, flush_interval=60, max_updates=5)
    for i in range(5):
        agg.add(f"query_{i}")

    time.sleep(0.2)
    assert flushed_count[0] == 5


def test_batch_flush_on_interval():
    flushed = [False]

    def callback(batch):
        flushed[0] = True

    agg = BatchWriteAggregator(callback, flush_interval=0.5, max_updates=1000)
    agg.start()
    agg.add("test query")
    time.sleep(1.0)
    agg.stop()
    assert flushed[0] is True
