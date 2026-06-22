# Search Typeahead System

A complete search typeahead system built with FastAPI, React, SQLite, and a distributed in-memory cache with consistent hashing.

## Project Overview

This system provides real-time search suggestions as users type. It includes:

- **100,000+ programmatically generated search queries** with Zipf-distributed popularity
- **Prefix-based suggestion API** with case-insensitive matching
- **Distributed cache layer** using consistent hashing with virtual nodes
- **Batch write aggregation** to reduce SQLite write load
- **Trending searches** with recency-aware ranking
- **Metrics endpoint** tracking latency, cache hits, and DB operations
- **React frontend** with debounced search, keyboard navigation, and error handling

## Architecture

```mermaid
graph TD
    Frontend --> FastAPI
    FastAPI --> Cache
    Cache --> SQLite
```

See [docs/architecture.md](docs/architecture.md) for detailed component responsibilities.

## Setup Instructions

### Prerequisites

- Python 3.10+
- Node.js 18+
- curl (for validation scripts)

### Quick Start

```bash
make setup    # Install deps, generate dataset, load database
make run      # Start backend (port 8000) and frontend (port 5173)
```

### Manual Setup

```bash
# Backend
python -m venv .venv
.venv/Scripts/pip install -r backend/requirements.txt   # Windows
# source .venv/bin/activate && pip install -r backend/requirements.txt  # Linux/Mac

# Generate dataset and load database
python scripts/generate_dataset.py
python scripts/load_database.py

# Start backend
cd backend && python -m uvicorn app.main:app --reload --port 8000

# Frontend (separate terminal)
cd frontend && npm install && npm run dev
```

## Folder Structure

```
Typeahead/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI entry point
│   │   ├── config.py            # Settings
│   │   ├── database.py          # SQLite operations
│   │   ├── cache/               # CacheNode + ConsistentHashRing
│   │   ├── services/            # Business logic
│   │   └── routes/              # API endpoints
│   └── tests/                   # pytest test suite
├── frontend/
│   └── src/                     # React + TypeScript app
├── scripts/                     # Dataset, validation, performance
├── data/                        # Generated CSV + SQLite DB
├── docs/                        # Architecture and tradeoff docs
├── reports/                     # Generated validation/performance reports
└── Makefile                     # One-command setup & run
```

## API Documentation

### GET /suggest?q=\<prefix\>

Returns up to 10 suggestions matching the prefix, sorted by popularity.

```bash
curl "http://localhost:8000/suggest?q=iphone"
```

Response:
```json
[
  {"query": "iphone", "score": 1000000},
  {"query": "iphone 15", "score": 500000}
]
```

### POST /search

Records a search query, incrementing its count.

```bash
curl -X POST http://localhost:8000/search \
  -H "Content-Type: application/json" \
  -d '{"query": "iphone"}'
```

Response: `{"message": "Searched"}`

### GET /trending

Returns top 10 trending queries using weighted scoring.

```bash
curl http://localhost:8000/trending
```

### GET /cache/debug?prefix=\<prefix\>

Shows which cache node handles a prefix and whether it's cached.

```bash
curl "http://localhost:8000/cache/debug?prefix=iphone"
```

### GET /metrics

Returns system metrics including cache hits, DB operations, and latency percentiles.

```bash
curl http://localhost:8000/metrics
```

## Dataset

Dataset was programmatically generated using template-based query generation and Zipf-distributed popularity counts.

- **File:** `data/search_queries.csv`
- **Rows:** 100,000+ unique queries
- **Categories:** Phones, Laptops, Programming, Tutorials, Shopping, Travel, Food, Movies, Books, Jobs, AI, Technology
- **Distribution:** Zipf-style (top queries have exponentially higher counts)

Generate with: `python scripts/generate_dataset.py`

## Cache Explanation

The system uses an in-memory distributed cache with 3 logical nodes. Each prefix lookup is routed to a specific node via consistent hashing:

1. Request arrives with prefix (e.g., "iph")
2. Cache key `suggest:iph` is hashed onto the ring
3. If cached → return immediately (cache hit)
4. If not cached → query SQLite → store in cache → return (cache miss)

TTL: 300 seconds. Cache is invalidated when a search modifies query counts.

## Consistent Hashing

- **Virtual nodes:** 150 per physical node for even distribution
- **Deterministic routing:** Same prefix always maps to the same node
- **Minimal rebalancing:** Adding a node moves only ~25% of keys

See [reports/consistent_hashing_report.md](reports/consistent_hashing_report.md) for distribution data.

## Trending Explanation

Trending score formula: `score = count × 0.7 + recent_count × 0.3`

- Each search increments `recent_count`
- Decay worker applies `recent_count × 0.8` every 60 seconds
- Balances historical popularity with recent activity

See [reports/trending_comparison.md](reports/trending_comparison.md) for ranking comparison.

## Batch Write Explanation

Search count updates are buffered in memory and flushed to SQLite every 10 seconds OR every 100 updates. See [docs/batch_write_tradeoffs.md](docs/batch_write_tradeoffs.md) for durability tradeoffs.

## Performance Results

Run performance tests: `make performance`

See [reports/performance_report.md](reports/performance_report.md) and [reports/cache_report.md](reports/cache_report.md).

## Tradeoffs

| Decision | Benefit | Cost |
|----------|---------|------|
| Batch writes | 99% fewer DB writes | Data loss window on crash |
| In-memory cache | Sub-ms cache hits | Lost on restart |
| SQLite | Zero-config deployment | Single-writer limit |
| Zipf dataset | Realistic popularity skew | Synthetic, not real user data |

## Testing

```bash
make test                    # Run all backend + frontend tests
make validate                # Full automated validation
make performance             # Performance benchmarks
```

## Screenshots

Typeahead suggestions appear as you type (debounced), without needing to search first:

![Search Typeahead — typing "iph" shows 10 suggestions sorted by popularity](image.png)

To reproduce locally:

```powershell
.\start.ps1 run
```

Open http://localhost:5173, type `iph` or `iphone`, and use arrow keys to navigate suggestions.

## License

MIT
