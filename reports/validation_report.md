# Validation Report

Generated: 2026-06-22T04:42:00.787992+00:00

**Result: ALL PASS** (28/28)

| Check | Status | Detail |
|-------|--------|--------|
| Dataset file exists | PASS |  |
| Dataset row count >= 100000 | PASS | 100,001 rows |
| No empty queries | PASS |  |
| No duplicate queries | PASS |  |
| All counts > 0 | PASS |  |
| Database file exists | PASS |  |
| Database records loaded | PASS | 100,001 records |
| GET /suggest status 200 | PASS | status=200 |
| Suggest returns array | PASS |  |
| Suggest max 10 results | PASS |  |
| Suggest sorted by score | PASS |  |
| Suggest empty input | PASS |  |
| Suggest no matches | PASS |  |
| POST /search status 200 | PASS | status=200 |
| Search response message | PASS |  |
| GET /trending status 200 | PASS |  |
| Trending returns results | PASS |  |
| GET /cache/debug status 200 | PASS |  |
| Cache debug has cacheNode | PASS |  |
| Cache debug has hit | PASS |  |
| GET /metrics status 200 | PASS |  |
| Metrics has cache_hits | PASS |  |
| Metrics has cache_misses | PASS |  |
| Metrics has db_reads | PASS |  |
| Metrics has db_writes | PASS |  |
| Metrics has request_count | PASS |  |
| Metrics has p50_latency_ms | PASS |  |
| Metrics has p95_latency_ms | PASS |  |
