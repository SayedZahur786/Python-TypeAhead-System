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


def test_cache_debug_miss(client):
    resp = client.get("/cache/debug?prefix=uniqueprefix999")
    assert resp.status_code == 200
    data = resp.json()
    assert "cacheNode" in data
    assert data["hit"] is False
    assert data["cacheNode"].startswith("node-")


def test_cache_debug_hit(client):
    client.get("/suggest?q=iphone")
    resp = client.get("/cache/debug?prefix=iphone")
    assert resp.status_code == 200
    data = resp.json()
    assert data["hit"] is True
