import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.config import settings


def get_db_path() -> Path:
    path = Path(settings.database_path)
    if not path.is_absolute():
        path = Path(__file__).resolve().parent.parent.parent / path
    return path


@contextmanager
def get_connection():
    conn = sqlite3.connect(str(get_db_path()))
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    db_path = get_db_path()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with get_connection() as conn:
        conn.executescript("""
            PRAGMA journal_mode=WAL;
            CREATE TABLE IF NOT EXISTS queries (
                query TEXT PRIMARY KEY,
                count INTEGER NOT NULL DEFAULT 0,
                recent_count REAL NOT NULL DEFAULT 0,
                updated_at TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_queries_count ON queries(count DESC);
            CREATE INDEX IF NOT EXISTS idx_queries_query ON queries(query);
            CREATE TABLE IF NOT EXISTS metrics (
                metric_name TEXT PRIMARY KEY,
                value REAL NOT NULL DEFAULT 0
            );
        """)


def load_csv_to_db(csv_path: Path | None = None) -> int:
    csv_path = csv_path or Path(settings.csv_path)
    if not csv_path.is_absolute():
        csv_path = Path(__file__).resolve().parent.parent.parent / csv_path

    import csv

    init_db()
    now = datetime.now(timezone.utc).isoformat()
    loaded = 0

    with get_connection() as conn:
        conn.execute("DELETE FROM queries")
        with open(csv_path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            batch: list[tuple[str, int, str]] = []
            for row in reader:
                batch.append((row["query"], int(row["count"]), now))
                if len(batch) >= 5000:
                    conn.executemany(
                        "INSERT INTO queries (query, count, recent_count, updated_at) VALUES (?, ?, 0, ?)",
                        batch,
                    )
                    loaded += len(batch)
                    batch = []
            if batch:
                conn.executemany(
                    "INSERT INTO queries (query, count, recent_count, updated_at) VALUES (?, ?, 0, ?)",
                    batch,
                )
                loaded += len(batch)

    return loaded


def get_suggestions(prefix: str, limit: int = 10) -> list[dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT query, count FROM queries
            WHERE query LIKE ? ESCAPE '\\'
            ORDER BY count DESC
            LIMIT ?
            """,
            (f"{prefix}%", limit),
        ).fetchall()
    return [{"query": r["query"], "score": r["count"]} for r in rows]


def get_query_count(query: str) -> int | None:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT count FROM queries WHERE query = ?", (query,)
        ).fetchone()
    return row["count"] if row else None


def increment_query(query: str, increment: int = 1, recent_increment: float = 1.0) -> None:
    now = datetime.now(timezone.utc).isoformat()
    with get_connection() as conn:
        row = conn.execute(
            "SELECT count FROM queries WHERE query = ?", (query,)
        ).fetchone()
        if row:
            conn.execute(
                """
                UPDATE queries SET count = count + ?, recent_count = recent_count + ?, updated_at = ?
                WHERE query = ?
                """,
                (increment, recent_increment, now, query),
            )
        else:
            conn.execute(
                "INSERT INTO queries (query, count, recent_count, updated_at) VALUES (?, ?, ?, ?)",
                (query, increment, recent_increment, now),
            )


def batch_increment_updates(updates: dict[str, tuple[int, float]]) -> None:
    if not updates:
        return
    now = datetime.now(timezone.utc).isoformat()
    with get_connection() as conn:
        for query, (count_inc, recent_inc) in updates.items():
            row = conn.execute(
                "SELECT count FROM queries WHERE query = ?", (query,)
            ).fetchone()
            if row:
                conn.execute(
                    """
                    UPDATE queries SET count = count + ?, recent_count = recent_count + ?, updated_at = ?
                    WHERE query = ?
                    """,
                    (count_inc, recent_inc, now, query),
                )
            else:
                conn.execute(
                    "INSERT INTO queries (query, count, recent_count, updated_at) VALUES (?, ?, ?, ?)",
                    (query, count_inc, recent_inc, now),
                )


def get_trending(limit: int = 10) -> list[dict[str, Any]]:
    cw = settings.trending_count_weight
    rw = settings.trending_recent_weight
    with get_connection() as conn:
        rows = conn.execute(
            f"""
            SELECT query, count, recent_count,
                   (count * {cw} + recent_count * {rw}) AS score
            FROM queries
            ORDER BY score DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
    return [
        {"query": r["query"], "score": round(r["score"], 2), "count": r["count"], "recent_count": round(r["recent_count"], 2)}
        for r in rows
    ]


def get_historical_ranking(limit: int = 10) -> list[dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT query, count FROM queries ORDER BY count DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return [{"query": r["query"], "score": r["count"]} for r in rows]


def apply_trending_decay() -> int:
    factor = settings.trending_decay_factor
    with get_connection() as conn:
        cursor = conn.execute(
            "UPDATE queries SET recent_count = recent_count * ? WHERE recent_count > 0",
            (factor,),
        )
        return cursor.rowcount


def get_query_count_total() -> int:
    with get_connection() as conn:
        row = conn.execute("SELECT COUNT(*) AS cnt FROM queries").fetchone()
    return row["cnt"]


def get_metric(name: str) -> float:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT value FROM metrics WHERE metric_name = ?", (name,)
        ).fetchone()
    return row["value"] if row else 0.0


def set_metric(name: str, value: float) -> None:
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO metrics (metric_name, value) VALUES (?, ?) "
            "ON CONFLICT(metric_name) DO UPDATE SET value = excluded.value",
            (name, value),
        )
