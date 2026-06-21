import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "backend"))

CSV_PATH = ROOT / "data" / "search_queries.csv"
DB_PATH = ROOT / "data" / "typeahead.db"


@pytest.fixture(scope="module")
def client():
    if not CSV_PATH.exists():
        pytest.skip("Dataset not generated")
    if DB_PATH.exists():
        DB_PATH.unlink()

    from app.database import init_db, load_csv_to_db
    init_db()
    load_csv_to_db(CSV_PATH)

    from app.main import app
    with TestClient(app) as c:
        yield c

    if DB_PATH.exists():
        DB_PATH.unlink()


def test_metrics_endpoint(client):
    client.get("/suggest?q=iphone")
    client.get("/suggest?q=iphone")
    resp = client.get("/metrics")
    assert resp.status_code == 200
    data = resp.json()
    assert "cache_hits" in data
    assert "cache_misses" in data
    assert "db_reads" in data
    assert "db_writes" in data
    assert "request_count" in data
    assert "p50_latency_ms" in data
    assert "p95_latency_ms" in data


def test_metrics_update_on_requests(client):
    from app.main import app_state
    app_state.metrics.reset()

    for _ in range(5):
        client.get("/suggest?q=test")

    metrics = client.get("/metrics").json()
    assert metrics["request_count"] >= 5
    assert metrics["cache_misses"] >= 1 or metrics["cache_hits"] >= 1
