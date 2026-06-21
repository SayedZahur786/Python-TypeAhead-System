# Consistent Hashing Report

Generated: 2026-06-21T21:39:50.259161+00:00

## Key Distribution (10,000 sample prefixes)

| Node | Keys | Percentage |
|------|------|------------|
| node-1 | 3355 | 33.6% |
| node-2 | 3422 | 34.2% |
| node-3 | 3223 | 32.2% |

## Node Addition Impact

When adding `node-4` to a 3-node ring:

- Keys moved: 2482 / 10,000 (24.8%)
- Keys unchanged: 7518 / 10,000 (75.2%)

Virtual nodes per physical node: 150
