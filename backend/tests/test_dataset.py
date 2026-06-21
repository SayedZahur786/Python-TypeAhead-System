import csv
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent.parent
CSV_PATH = ROOT / "data" / "search_queries.csv"


@pytest.fixture(scope="module")
def csv_rows():
    if not CSV_PATH.exists():
        pytest.skip("Dataset not generated yet")
    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def test_row_count_over_100k(csv_rows):
    assert len(csv_rows) >= 100_000


def test_no_empty_queries(csv_rows):
    for row in csv_rows:
        assert row["query"].strip(), f"Empty query found: {row}"


def test_no_duplicate_queries(csv_rows):
    queries = [row["query"] for row in csv_rows]
    assert len(queries) == len(set(queries))


def test_counts_positive(csv_rows):
    for row in csv_rows:
        assert int(row["count"]) > 0


def test_csv_has_required_columns(csv_rows):
    assert "query" in csv_rows[0]
    assert "count" in csv_rows[0]
