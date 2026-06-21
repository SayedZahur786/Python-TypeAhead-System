import time
from typing import Optional

from fastapi import APIRouter, Query, Request
from pydantic import BaseModel

router = APIRouter()


class SearchRequest(BaseModel):
    query: str


@router.get("/suggest")
def suggest(q: Optional[str] = Query(None)):
    start = time.perf_counter()
    app_state = router.app_state

    if q is None or q.strip() == "":
        results = []
    else:
        results = app_state.suggestion_service.get_suggestions(q.strip())

    latency = (time.perf_counter() - start) * 1000
    app_state.metrics.record_request(latency)
    return results


@router.post("/search")
def search(body: SearchRequest, request: Request):
    start = time.perf_counter()
    app_state = router.app_state
    query = body.query.strip().lower()

    if query:
        app_state.batch_writer.add(query, count_inc=1, recent_inc=1.0)
        app_state.suggestion_service.invalidate_prefixes(query)

    latency = (time.perf_counter() - start) * 1000
    app_state.metrics.record_request(latency)
    return {"message": "Searched"}


@router.get("/trending")
def trending(limit: int = Query(10, ge=1, le=100)):
    from app.database import get_trending

    start = time.perf_counter()
    app_state = router.app_state
    results = get_trending(limit)
    latency = (time.perf_counter() - start) * 1000
    app_state.metrics.record_request(latency)
    return results


@router.get("/cache/debug")
def cache_debug(prefix: str = Query(...)):
    app_state = router.app_state
    return app_state.suggestion_service.get_cache_debug(prefix)


@router.get("/metrics")
def metrics():
    app_state = router.app_state
    m = app_state.metrics.get_metrics()
    m["batch_buffer_size"] = app_state.batch_writer.buffer_size
    m["batch_total_flushes"] = app_state.batch_writer.total_flushes
    m["batch_total_writes"] = app_state.batch_writer.total_writes
    return m
