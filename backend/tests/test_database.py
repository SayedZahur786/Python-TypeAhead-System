import csv
import sqlite3
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "backend"))

from app.database import get_query_count_total, init_db, load_csv_to_db

CSV_PATH = ROOT / "data" / "search_queries.csv"
DB_PATH = ROOT / "data" / "typeahead.db"


@pytest.fixture(scope="module")
def loaded_db():
    if not CSV_PATH.exists():
        pytest.skip("Dataset not generated")
    if DB_PATH.exists():
        DB_PATH.unlink()
    init_db()
    count = load_csv_to_db(CSV_PATH)
    yield count
    if DB_PATH.exists():
        DB_PATH.unlink()


def test_database_exists(loaded_db):
    assert DB_PATH.exists()


def test_records_loaded(loaded_db):
    assert loaded_db >= 100_000


def test_row_count_matches_csv(loaded_db):
    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        csv_count = sum(1 for _ in csv.DictReader(f))
    db_count = get_query_count_total()
    assert db_count == csv_count
    assert db_count == loaded_db
