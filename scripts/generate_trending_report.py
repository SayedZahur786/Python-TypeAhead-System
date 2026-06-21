#!/usr/bin/env python3
"""Generate trending comparison report."""

import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "backend"))

from app.database import init_db, load_csv_to_db, get_trending, get_historical_ranking, increment_query

REPORT = ROOT / "reports" / "trending_comparison.md"
CSV_PATH = ROOT / "data" / "search_queries.csv"
DB_PATH = ROOT / "data" / "typeahead.db"


def main() -> None:
    if DB_PATH.exists():
        DB_PATH.unlink()
    init_db()
    load_csv_to_db(CSV_PATH)

    historical = get_historical_ranking(10)

    for _ in range(100):
        increment_query("suddenly popular query", increment=1, recent_increment=5.0)

    trending = get_trending(10)

    REPORT.parent.mkdir(parents=True, exist_ok=True)
    with open(REPORT, "w", encoding="utf-8") as f:
        f.write("# Trending Comparison Report\n\n")
        f.write(f"Generated: {datetime.now(timezone.utc).isoformat()}\n\n")
        f.write("## Historical Ranking (by count only)\n\n")
        f.write("| Rank | Query | Score |\n")
        f.write("|------|-------|-------|\n")
        for i, r in enumerate(historical, 1):
            f.write(f"| {i} | {r['query']} | {r['score']} |\n")

        f.write("\n## Trending Ranking (count * 0.7 + recent_count * 0.3)\n\n")
        f.write("| Rank | Query | Score | Count | Recent Count |\n")
        f.write("|------|-------|-------|-------|-------------|\n")
        for i, r in enumerate(trending, 1):
            f.write(f"| {i} | {r['query']} | {r['score']} | {r['count']} | {r['recent_count']} |\n")

        f.write("\n## How Recent Activity Is Tracked\n\n")
        f.write("- Each search increments `recent_count` by 1\n")
        f.write("- Periodic decay: `recent_count *= 0.8` every 60 seconds\n")
        f.write("- Trending score = `count * 0.7 + recent_count * 0.3`\n\n")
        f.write("## Freshness Tradeoffs\n\n")
        f.write("- Higher recent_count weight → more responsive to spikes\n")
        f.write("- Decay prevents stale trends from dominating\n")
        f.write("- Historical count ensures established queries retain relevance\n")

    if DB_PATH.exists():
        DB_PATH.unlink()
    print(f"Trending comparison report: {REPORT}")


if __name__ == "__main__":
    main()
