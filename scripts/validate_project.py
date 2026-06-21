#!/usr/bin/env python3
"""Automated project validation script."""

import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPORT_PATH = ROOT / "reports" / "validation_report.md"

results: list[dict] = []


def record(name: str, passed: bool, detail: str = "") -> None:
    results.append({"name": name, "passed": passed, "detail": detail})
    status = "PASS" if passed else "FAIL"
    print(f"  [{status}] {name}" + (f" — {detail}" if detail else ""))


def curl_get(url: str) -> tuple[int, str]:
    try:
        result = subprocess.run(
            ["curl", "-s", "-w", "\n%{http_code}", url],
            capture_output=True, text=True, timeout=30,
        )
        lines = result.stdout.strip().rsplit("\n", 1)
        body = lines[0] if len(lines) > 1 else ""
        code = int(lines[-1]) if lines else 0
        return code, body
    except Exception as e:
        return 0, str(e)


def curl_post(url: str, data: dict) -> tuple[int, str]:
    try:
        result = subprocess.run(
            ["curl", "-s", "-w", "\n%{http_code}", "-X", "POST", url,
             "-H", "Content-Type: application/json", "-d", json.dumps(data)],
            capture_output=True, text=True, timeout=30,
        )
        lines = result.stdout.strip().rsplit("\n", 1)
        body = lines[0] if len(lines) > 1 else ""
        code = int(lines[-1]) if lines else 0
        return code, body
    except Exception as e:
        return 0, str(e)


def validate_dataset() -> None:
    csv_path = ROOT / "data" / "search_queries.csv"
    record("Dataset file exists", csv_path.exists())
    if csv_path.exists():
        import csv
        with open(csv_path, newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        record("Dataset row count >= 100000", len(rows) >= 100_000, f"{len(rows):,} rows")
        record("No empty queries", all(r["query"].strip() for r in rows))
        queries = [r["query"] for r in rows]
        record("No duplicate queries", len(queries) == len(set(queries)))
        record("All counts > 0", all(int(r["count"]) > 0 for r in rows))


def validate_database() -> None:
    db_path = ROOT / "data" / "typeahead.db"
    if not db_path.exists():
        csv_path = ROOT / "data" / "search_queries.csv"
        if csv_path.exists():
            sys.path.insert(0, str(ROOT / "backend"))
            from app.database import init_db, load_csv_to_db
            init_db()
            load_csv_to_db(csv_path)
    record("Database file exists", db_path.exists())
    if db_path.exists():
        import sqlite3
        conn = sqlite3.connect(str(db_path))
        count = conn.execute("SELECT COUNT(*) FROM queries").fetchone()[0]
        conn.close()
        record("Database records loaded", count > 100_000, f"{count:,} records")


def validate_apis(base: str) -> None:
    code, body = curl_get(f"{base}/suggest?q=iphone")
    record("GET /suggest status 200", code == 200, f"status={code}")
    if code == 200:
        data = json.loads(body)
        record("Suggest returns array", isinstance(data, list))
        record("Suggest max 10 results", len(data) <= 10)
        if len(data) >= 2:
            record("Suggest sorted by score", data[0]["score"] >= data[1]["score"])

    code, body = curl_get(f"{base}/suggest?q=")
    record("Suggest empty input", code == 200 and json.loads(body) == [])

    code, body = curl_get(f"{base}/suggest?q=ZZZNOMATCH")
    record("Suggest no matches", code == 200 and json.loads(body) == [])

    code, body = curl_post(f"{base}/search", {"query": "validation test query"})
    record("POST /search status 200", code == 200, f"status={code}")
    if code == 200:
        record("Search response message", json.loads(body).get("message") == "Searched")

    code, body = curl_get(f"{base}/trending")
    record("GET /trending status 200", code == 200)
    if code == 200:
        data = json.loads(body)
        record("Trending returns results", len(data) > 0)

    code, body = curl_get(f"{base}/cache/debug?prefix=iphone")
    record("GET /cache/debug status 200", code == 200)
    if code == 200:
        data = json.loads(body)
        record("Cache debug has cacheNode", "cacheNode" in data)
        record("Cache debug has hit", "hit" in data)

    code, body = curl_get(f"{base}/metrics")
    record("GET /metrics status 200", code == 200)
    if code == 200:
        data = json.loads(body)
        for key in ["cache_hits", "cache_misses", "db_reads", "db_writes", "request_count", "p50_latency_ms", "p95_latency_ms"]:
            record(f"Metrics has {key}", key in data)


def main() -> None:
    print("=" * 60)
    print("Search Typeahead System — Validation")
    print("=" * 60)

    print("\n[1/4] Validating dataset...")
    validate_dataset()

    print("\n[2/4] Validating database...")
    validate_database()

    print("\n[3/4] Starting backend...")
    backend_proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8765"],
        cwd=str(ROOT / "backend"),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )

    base = "http://127.0.0.1:8765"
    ready = False
    for _ in range(30):
        time.sleep(1)
        code, _ = curl_get(f"{base}/metrics")
        if code == 200:
            ready = True
            break
    print("\n[4/4] Validating APIs...")
    try:
        if ready:
            validate_apis(base)
    finally:
        backend_proc.terminate()
        backend_proc.wait(timeout=5)

    passed = sum(1 for r in results if r["passed"])
    total = len(results)
    all_pass = passed == total

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        f.write("# Validation Report\n\n")
        f.write(f"Generated: {datetime.now(timezone.utc).isoformat()}\n\n")
        f.write(f"**Result: {'ALL PASS' if all_pass else 'FAILURES DETECTED'}** ({passed}/{total})\n\n")
        f.write("| Check | Status | Detail |\n")
        f.write("|-------|--------|--------|\n")
        for r in results:
            status = "PASS" if r["passed"] else "FAIL"
            f.write(f"| {r['name']} | {status} | {r['detail']} |\n")

    print(f"\n{'=' * 60}")
    print(f"Validation: {passed}/{total} passed")
    print(f"Report: {REPORT_PATH}")
    sys.exit(0 if all_pass else 1)


if __name__ == "__main__":
    main()
