#!/usr/bin/env python3
"""Generate dataset validation report."""

import csv
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / "data" / "search_queries.csv"
REPORT = ROOT / "reports" / "dataset_validation.md"


def main() -> None:
    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    queries = [r["query"] for r in rows]
    counts = [int(r["count"]) for r in rows]

    checks = [
        ("Row count > 100,000", len(rows) > 100_000, f"{len(rows):,}"),
        ("No empty queries", all(q.strip() for q in queries), ""),
        ("No duplicate rows", len(queries) == len(set(queries)), ""),
        ("All counts > 0", all(c > 0 for c in counts), f"min={min(counts)}, max={max(counts)}"),
    ]

    REPORT.parent.mkdir(parents=True, exist_ok=True)
    with open(REPORT, "w", encoding="utf-8") as f:
        f.write("# Dataset Validation Report\n\n")
        f.write(f"Generated: {datetime.now(timezone.utc).isoformat()}\n\n")
        f.write(f"**File:** `{CSV_PATH}`\n\n")
        f.write("| Check | Result | Detail |\n")
        f.write("|-------|--------|--------|\n")
        for name, passed, detail in checks:
            f.write(f"| {name} | {'PASS' if passed else 'FAIL'} | {detail} |\n")

        f.write(f"\n## Statistics\n\n")
        f.write(f"- Total queries: {len(rows):,}\n")
        f.write(f"- Count range: {min(counts):,} – {max(counts):,}\n")
        f.write(f"- Mean count: {sum(counts)/len(counts):,.0f}\n")

    print(f"Dataset validation report: {REPORT}")


if __name__ == "__main__":
    main()
