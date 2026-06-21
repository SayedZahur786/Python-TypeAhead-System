#!/usr/bin/env python3
"""Load CSV dataset into SQLite database."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from app.database import get_query_count_total, init_db, load_csv_to_db


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    csv_path = root / "data" / "search_queries.csv"

    if not csv_path.exists():
        print(f"CSV not found at {csv_path}. Run generate_dataset.py first.")
        sys.exit(1)

    init_db()
    loaded = load_csv_to_db(csv_path)
    total = get_query_count_total()
    print(f"Loaded {loaded:,} queries. Database total: {total:,}")


if __name__ == "__main__":
    main()
