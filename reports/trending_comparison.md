# Trending Comparison Report

Generated: 2026-06-21T21:40:38.879145+00:00

## Historical Ranking (by count only)

| Rank | Query | Score |
|------|-------|-------|
| 1 | 13 5g network 131 | 1000041 |
| 2 | 13 5g network 144 | 574357 |
| 3 | 13 5g network 176 | 415245 |
| 4 | 13 5g network 22 | 329924 |
| 5 | 13 5g network 54 | 275963 |
| 6 | 13 5g network 67 | 238510 |
| 7 | 13 5g network 86 | 210839 |
| 8 | 13 5g network 9 | 189473 |
| 9 | 13 5g network 99 | 172475 |
| 10 | 13 acer aspire 108 | 158496 |

## Trending Ranking (count * 0.7 + recent_count * 0.3)

| Rank | Query | Score | Count | Recent Count |
|------|-------|-------|-------|-------------|
| 1 | 13 5g network 131 | 700028.7 | 1000041 | 0.0 |
| 2 | 13 5g network 144 | 402049.9 | 574357 | 0.0 |
| 3 | 13 5g network 176 | 290671.5 | 415245 | 0.0 |
| 4 | 13 5g network 22 | 230946.8 | 329924 | 0.0 |
| 5 | 13 5g network 54 | 193174.1 | 275963 | 0.0 |
| 6 | 13 5g network 67 | 166957.0 | 238510 | 0.0 |
| 7 | 13 5g network 86 | 147587.3 | 210839 | 0.0 |
| 8 | 13 5g network 9 | 132631.1 | 189473 | 0.0 |
| 9 | 13 5g network 99 | 120732.5 | 172475 | 0.0 |
| 10 | 13 acer aspire 108 | 110947.2 | 158496 | 0.0 |

## How Recent Activity Is Tracked

- Each search increments `recent_count` by 1
- Periodic decay: `recent_count *= 0.8` every 60 seconds
- Trending score = `count * 0.7 + recent_count * 0.3`

## Freshness Tradeoffs

- Higher recent_count weight → more responsive to spikes
- Decay prevents stale trends from dominating
- Historical count ensures established queries retain relevance
