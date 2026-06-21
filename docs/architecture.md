# Architecture

## System Overview

The Search Typeahead System provides real-time search suggestions as users type. It combines a React frontend, FastAPI backend, distributed in-memory cache, and SQLite persistence.

```mermaid
graph TD
    Frontend --> FastAPI
    FastAPI --> Cache
    Cache --> SQLite
```

## Component Responsibilities

### Frontend (React + TypeScript + Vite)
- Search input with 300ms debounce
- Suggestion dropdown with keyboard navigation
- Loading and error states
- Calls backend `/suggest` and `/search` APIs

### FastAPI Backend
- REST API endpoints: `/suggest`, `/search`, `/trending`, `/metrics`, `/cache/debug`
- Request routing and validation via Pydantic
- Orchestrates cache, database, batch writer, and metrics

### Distributed Cache Layer
- Multiple logical cache nodes (`node-1`, `node-2`, `node-3`)
- Consistent hashing ring with virtual nodes for even key distribution
- TTL-based expiration (default 300 seconds)
- Stores prefix → suggestions mapping

### SQLite Database
- `queries` table: query text, count, recent_count, updated_at
- `metrics` table: persistent metric snapshots
- Loaded from programmatically generated CSV dataset

### Batch Write Aggregator
- In-memory buffer accumulates search count increments
- Flushes to SQLite every 10 seconds OR every 100 updates
- Reduces write amplification under high traffic

### Trending Engine
- Tracks `recent_count` on each search
- Periodic decay: `recent_count *= 0.8`
- Trending score: `count * 0.7 + recent_count * 0.3`

### Metrics Collector
- Tracks cache hits/misses, DB reads/writes, request count
- Records latency for p50/p95 calculation

## Request Flow — Suggest

```
User types "iph"
  → Frontend debounces 300ms
  → GET /suggest?q=iph
  → Hash prefix → ConsistentHashRing → CacheNode
  → Cache HIT → return cached suggestions
  → Cache MISS → SQLite prefix query → cache result → return
  → Metrics updated
```

## Request Flow — Search

```
User submits "iphone"
  → POST /search {"query": "iphone"}
  → Batch buffer += 1 for "iphone"
  → recent_count += 1 in buffer
  → Cache invalidated for affected prefixes
  → Background flush writes to SQLite
```

## File Structure

```
Typeahead/
├── backend/
│   ├── app/
│   │   ├── main.py           # FastAPI app entry
│   │   ├── config.py         # Settings
│   │   ├── database.py       # SQLite operations
│   │   ├── cache/            # CacheNode + ConsistentHashRing
│   │   ├── services/         # Business logic
│   │   └── routes/           # API endpoints
│   └── tests/                # pytest suite
├── frontend/                 # React + Vite app
├── scripts/                  # Dataset, validation, performance
├── data/                     # Generated CSV
├── docs/                     # Documentation
├── reports/                  # Generated reports
└── Makefile                  # One-command setup & run
```

## Design Decisions

1. **SQLite over PostgreSQL** — Simple, zero-config, sufficient for assignment scale
2. **In-memory cache over Redis** — Meets distributed cache requirements without external dependencies
3. **Batch writes** — Trade durability for write reduction under load
4. **Consistent hashing** — Deterministic routing, minimal key movement on node changes
5. **Zipf dataset** — Realistic popularity skew mimics real search logs

## Tradeoffs

| Decision | Benefit | Cost |
|----------|---------|------|
| Batch writes | 10-100x fewer DB writes | Data loss window on crash |
| In-memory cache | Sub-ms cache hits | Lost on restart |
| SQLite | Simple deployment | Single-writer limitation |
| Trending decay | Fresh results | Historical queries fade |
