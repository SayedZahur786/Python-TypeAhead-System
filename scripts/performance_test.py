#!/usr/bin/env python3
"""Performance testing using in-process TestClient for reliable measurement."""

import statistics
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "backend"))

PERF_REPORT = ROOT / "reports" / "performance_report.md"
CACHE_REPORT = ROOT / "reports" / "cache_report.md"

QUERIES = ["iphone", "python", "laptop", "travel", "food", "movie", "book", "job", "ai", "tech"]


def percentile(data: list[float], p: float) -> float:
    if not data:
        return 0.0
    sorted_data = sorted(data)
    idx = int(len(sorted_data) * p / 100)
    return sorted_data[min(idx, len(sorted_data) - 1)]


def main() -> None:
    from fastapi.testclient import TestClient
    from app.main import app

    print("=" * 60)
    print("Performance Testing")
    print("=" * 60)

    latencies: list[float] = []
    num_requests = 200

    with TestClient(app) as client:
        print(f"Sending {num_requests} suggest requests...")
        for i in range(num_requests):
            q = QUERIES[i % len(QUERIES)]
            prefix = q[: max(3, len(q) - i % 3)]
            start = time.perf_counter()
            resp = client.get("/suggest", params={"q": prefix})
            latencies.append((time.perf_counter() - start) * 1000)
            resp.raise_for_status()

        for q in QUERIES:
            client.post("/search", json={"query": q})

        from app.main import app_state
        app_state.batch_writer.flush()
        time.sleep(0.5)
        metrics = client.get("/metrics").json()

    avg_lat = round(statistics.mean(latencies), 2) if latencies else 0
    p50 = round(percentile(latencies, 50), 2)
    p95 = round(percentile(latencies, 95), 2)

    PERF_REPORT.parent.mkdir(parents=True, exist_ok=True)

    with open(PERF_REPORT, "w", encoding="utf-8") as f:
        f.write("# Performance Report\n\n")
        f.write(f"Generated: {datetime.now(timezone.utc).isoformat()}\n\n")
        f.write("## Latency\n\n")
        f.write("| Metric | Value (ms) |\n|--------|------------|\n")
        f.write(f"| Average | {avg_lat} |\n")
        f.write(f"| P50 | {p50} |\n")
        f.write(f"| P95 | {p95} |\n")
        f.write(f"| Total Requests | {num_requests} |\n\n")
        f.write("## System Metrics\n\n")
        f.write("| Metric | Value |\n|--------|-------|\n")
        for k, v in metrics.items():
            f.write(f"| {k} | {v} |\n")

    with open(CACHE_REPORT, "w", encoding="utf-8") as f:
        f.write("# Cache Report\n\n")
        f.write(f"Generated: {datetime.now(timezone.utc).isoformat()}\n\n")
        f.write("| Metric | Value |\n|--------|-------|\n")
        f.write(f"| Total Requests | {metrics.get('request_count', 'N/A')} |\n")
        f.write(f"| Cache Hits | {metrics.get('cache_hits', 'N/A')} |\n")
        f.write(f"| Cache Misses | {metrics.get('cache_misses', 'N/A')} |\n")
        f.write(f"| Hit Rate | {metrics.get('cache_hit_rate_percent', 'N/A')}% |\n")
        f.write(f"| DB Reads | {metrics.get('db_reads', 'N/A')} |\n")
        f.write(f"| DB Writes | {metrics.get('db_writes', 'N/A')} |\n")

    print(f"\nAverage latency: {avg_lat}ms")
    print(f"P50: {p50}ms, P95: {p95}ms")
    print(f"Cache hit rate: {metrics.get('cache_hit_rate_percent', 'N/A')}%")
    print(f"Reports: {PERF_REPORT}, {CACHE_REPORT}")


if __name__ == "__main__":
    main()
