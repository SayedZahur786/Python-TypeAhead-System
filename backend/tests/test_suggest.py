import sqlite3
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

    from app.database import init_db, load_csv_to_db
    init_db()
    load_csv_to_db(CSV_PATH)

    from app.main import app
    with TestClient(app) as c:
        yield c

    if DB_PATH.exists():
        DB_PATH.unlink()


def test_suggest_iphone(client):
    resp = client.get("/suggest?q=iphone")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) <= 10
    assert all("query" in item and "score" in item for item in data)
    for i in range(len(data) - 1):
        assert data[i]["score"] >= data[i + 1]["score"]
    assert all("iphone" in item["query"].lower() for item in data)


def test_suggest_empty_input(client):
    resp = client.get("/suggest?q=")
    assert resp.status_code == 200
    assert resp.json() == []


def test_suggest_missing_input(client):
    resp = client.get("/suggest")
    assert resp.status_code == 200
    assert resp.json() == []


def test_suggest_mixed_case(client):
    resp = client.get("/suggest?q=IPHONE")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) > 0


def test_suggest_no_matches(client):
    resp = client.get("/suggest?q=zzzznonexistent12345")
    assert resp.status_code == 200
    assert resp.json() == []


def test_suggest_max_10_results(client):
    resp = client.get("/suggest?q=a")
    assert resp.status_code == 200
    assert len(resp.json()) <= 10
