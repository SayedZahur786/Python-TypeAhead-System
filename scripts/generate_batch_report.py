#!/usr/bin/env python3
"""Generate batch write comparison report."""

import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "backend"))

REPORT = ROOT / "reports" / "batch_write_report.md"


def simulate_without_batching(num_searches: int) -> int:
    """Each search = 1 DB write."""
    return num_searches


def simulate_with_batching(num_searches: int, max_updates: int = 100, interval_queries: int = 50) -> int:
    """Simulate batch flush every max_updates."""
    writes = 0
    buffer = 0
    for i in range(num_searches):
        buffer += 1
        if buffer >= max_updates:
            writes += 1
            buffer = 0
    if buffer > 0:
        writes += 1
    return writes


def main() -> None:
    num_searches = 1000
    without = simulate_without_batching(num_searches)
    with_batch = simulate_with_batching(num_searches)
    reduction = round((1 - with_batch / without) * 100, 1)

    REPORT.parent.mkdir(parents=True, exist_ok=True)
    with open(REPORT, "w", encoding="utf-8") as f:
        f.write("# Batch Write Report\n\n")
        f.write(f"Generated: {datetime.now(timezone.utc).isoformat()}\n\n")
        f.write("## Simulation Results\n\n")
        f.write(f"| Scenario | Searches | DB Writes |\n")
        f.write(f"|----------|----------|----------|\n")
        f.write(f"| Without batching | {num_searches} | {without} |\n")
        f.write(f"| With batching (flush every 100) | {num_searches} | {with_batch} |\n\n")
        f.write(f"**Write reduction: {reduction}%**\n\n")
        f.write("## Configuration\n\n")
        f.write("- Flush interval: 10 seconds\n")
        f.write("- Max updates before flush: 100\n")
        f.write("- Whichever threshold is reached first triggers a flush\n")

    print(f"Batch write report: {REPORT}")
    print(f"Write reduction: {reduction}%")


if __name__ == "__main__":
    main()
