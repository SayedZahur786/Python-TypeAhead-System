# Search Typeahead System — Roadmap

## Overview

Build a complete search typeahead system with FastAPI backend, React frontend, SQLite persistence, distributed in-memory cache, batch writes, and trending search ranking.

## Milestones

| Phase | Milestone | Status |
|-------|-----------|--------|
| 1 | Architecture & Roadmap | Complete |
| 2 | Dataset Generation (100k+ queries) | Complete |
| 3 | SQLite Database & Loader | Complete |
| 4 | Suggestion API (`GET /suggest`) | Complete |
| 5 | React Frontend | Complete |
| 6 | Search Submission API (`POST /search`) | Complete |
| 7 | Batch Write Aggregation | Complete |
| 8 | Distributed Cache (Consistent Hashing) | Complete |
| 9 | Trending Searches | Complete |
| 10 | Metrics Endpoint | Complete |
| 11 | Automated Validation Script | Complete |
| 12 | Performance Testing | Complete |
| 13 | Documentation | Complete |
| 14 | Local Run Experience (Makefile) | Complete |
| 15 | Final Submission Reports | Complete |

## Implementation Plan

### Phase 1 — Architecture
- Define component responsibilities
- Create architecture diagram
- Plan file structure

### Phase 2 — Dataset
- Generate 100,000+ unique queries programmatically
- Zipf-distributed popularity counts
- Validation tests and report

### Phase 3 — Database
- SQLite schema: `queries`, `metrics`
- Loader script to import CSV
- Integration tests

### Phase 4 — Suggestion API
- Prefix matching, case-insensitive
- Top 10 results sorted by count
- Unit and integration tests

### Phase 5 — Frontend
- React + TypeScript + Vite
- Debounced search, keyboard navigation
- Loading and error states

### Phase 6 — Search Submission
- Increment or create query counts
- Batch write integration

### Phase 7 — Batch Writes
- In-memory aggregation buffer
- Flush every 10s or 100 updates
- Performance comparison report

### Phase 8 — Distributed Cache
- CacheNode with TTL
- ConsistentHashRing with virtual nodes
- Cache debug endpoint

### Phase 9 — Trending
- recent_count tracking with decay
- Weighted trending score formula
- Comparison report

### Phase 10 — Metrics
- Track hits, misses, latency percentiles
- `/metrics` endpoint

### Phase 11–15 — Validation, Performance, Docs
- Automated validation script
- Performance benchmarks
- README and submission reports
- One-command local run

## Success Criteria

- All tests pass (pytest + vitest)
- Validation script reports PASS
- Performance report generated
- Dataset > 100,000 rows
- All APIs functional
- Frontend builds and integrates with backend
