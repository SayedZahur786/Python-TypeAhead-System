import sys
import time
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

    from app.database import init_db, load_csv_to_db, get_query_count
    init_db()
    load_csv_to_db(CSV_PATH)

    from app.main import app
    with TestClient(app) as c:
        yield c

    if DB_PATH.exists():
        DB_PATH.unlink()


def test_search_existing_query(client):
    from app.database import get_query_count
    before = get_query_count("iphone") or 0
    resp = client.post("/search", json={"query": "iphone"})
    assert resp.status_code == 200
    assert resp.json() == {"message": "Searched"}

    from app.main import app_state
    app_state.batch_writer.flush()
    time.sleep(0.1)

    after = get_query_count("iphone")
    assert after == before + 1


def test_search_new_query(client):
    new_query = "brand new unique query xyz123"
    resp = client.post("/search", json={"query": new_query})
    assert resp.status_code == 200

    from app.main import app_state
    app_state.batch_writer.flush()
    time.sleep(0.1)

    from app.database import get_query_count
    assert get_query_count(new_query) == 1


def test_search_empty_query(client):
    resp = client.post("/search", json={"query": "  "})
    assert resp.status_code == 200
    assert resp.json() == {"message": "Searched"}
