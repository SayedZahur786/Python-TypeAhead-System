import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "backend"))

CSV_PATH = ROOT / "data" / "search_queries.csv"
DB_PATH = ROOT / "data" / "typeahead.db"


@pytest.fixture(scope="module")
def setup_db():
    if not CSV_PATH.exists():
        pytest.skip("Dataset not generated")
    if DB_PATH.exists():
        DB_PATH.unlink()
    from app.database import init_db, load_csv_to_db, get_trending, get_historical_ranking, apply_trending_decay, increment_query
    init_db()
    load_csv_to_db(CSV_PATH)
    yield
    if DB_PATH.exists():
        DB_PATH.unlink()


def test_trending_returns_results(setup_db):
    from app.database import get_trending
    results = get_trending(10)
    assert len(results) <= 10
    assert all("query" in r and "score" in r for r in results)


def test_recent_count_affects_ranking(setup_db):
    from app.database import increment_query, get_trending, get_historical_ranking

    increment_query("obscure query for trending test", increment=2_000_000, recent_increment=2_000_000)

    trending = get_trending(10)
    historical = get_historical_ranking(10)
    trending_queries = [r["query"] for r in trending]
    assert "obscure query for trending test" in trending_queries


def test_decay_reduces_recent_count(setup_db):
    from app.database import increment_query, apply_trending_decay
    import sqlite3
    from app.database import get_connection

    increment_query("decay test query", recent_increment=100.0)
    with get_connection() as conn:
        before = conn.execute(
            "SELECT recent_count FROM queries WHERE query = ?", ("decay test query",)
        ).fetchone()["recent_count"]

    apply_trending_decay()

    with get_connection() as conn:
        after = conn.execute(
            "SELECT recent_count FROM queries WHERE query = ?", ("decay test query",)
        ).fetchone()["recent_count"]

    assert after < before


def test_trending_api():
    if not CSV_PATH.exists():
        pytest.skip("Dataset not generated")
    if DB_PATH.exists():
        DB_PATH.unlink()

    from app.database import init_db, load_csv_to_db
    init_db()
    load_csv_to_db(CSV_PATH)

    from fastapi.testclient import TestClient
    from app.main import app
    with TestClient(app) as client:
        resp = client.get("/trending")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) <= 10

    if DB_PATH.exists():
        DB_PATH.unlink()
