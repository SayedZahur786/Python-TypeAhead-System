# Batch Write Tradeoffs

## Overview

Search submissions are aggregated in an in-memory buffer before being flushed to SQLite. This reduces write amplification under high traffic at the cost of durability.

## Configuration

| Setting | Default | Description |
|---------|---------|-------------|
| `batch_flush_interval_seconds` | 10 | Maximum time between flushes |
| `batch_flush_max_updates` | 100 | Maximum buffered updates before flush |

Whichever threshold is reached first triggers a flush.

## Crash Before Flush

If the server crashes before a flush completes, all buffered updates since the last flush are **lost**. For example, if 80 searches were buffered and the server crashes, those 80 count increments are never written to SQLite.

**Mitigation options (not implemented — simplicity first):**
- Write-ahead log (WAL)
- Smaller flush intervals
- Synchronous writes for critical queries

## Data Loss Window

The maximum data loss window equals the flush interval (10 seconds) OR the time to accumulate 100 updates, whichever is shorter. Under heavy load, the 100-update threshold dominates; under light load, the 10-second timer dominates.

## Durability Tradeoff

| Approach | Durability | Write Load |
|----------|-----------|------------|
| Write on every search | Full durability | 1 write per search |
| Batch writes (10s / 100) | Eventual durability | ~1 write per 100 searches |

For a typeahead system, losing a few seconds of search counts is acceptable because:
- Suggestion rankings are approximate by nature
- Historical counts dominate the score (70% weight)
- The system self-heals as new searches arrive

## Write Reduction Benefit

With batching enabled (flush every 100 updates):
- **1,000 searches → ~10 DB writes** (99% reduction)
- **10,000 searches → ~100 DB writes** (99% reduction)

This dramatically reduces SQLite lock contention and disk I/O, enabling higher throughput on a single-writer database.

## Aggregation Logs

The batch writer logs every flush event:
```
INFO: Batch flush triggered: max updates (100) reached
INFO: Batch flush completed: 87 queries written
INFO: Batch flush triggered: interval (10s) reached
INFO: Batch flush completed: 12 queries written
```

These logs enable monitoring of flush frequency and buffer behavior in production.
