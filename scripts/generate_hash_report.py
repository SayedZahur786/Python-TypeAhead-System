#!/usr/bin/env python3
"""Generate consistent hashing distribution report."""

import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "backend"))

from app.cache.node import CacheNode
from app.cache.ring import ConsistentHashRing

REPORT = ROOT / "reports" / "consistent_hashing_report.md"


def main() -> None:
    nodes = [CacheNode(f"node-{i}") for i in range(1, 4)]
    ring = ConsistentHashRing(nodes, virtual_nodes=150)

    dist = ring.key_distribution()
    new_node = CacheNode("node-4")
    moved = ring.keys_moved_on_add(new_node, sample_size=10000)

    REPORT.parent.mkdir(parents=True, exist_ok=True)
    with open(REPORT, "w", encoding="utf-8") as f:
        f.write("# Consistent Hashing Report\n\n")
        f.write(f"Generated: {datetime.now(timezone.utc).isoformat()}\n\n")
        f.write("## Key Distribution (10,000 sample prefixes)\n\n")
        f.write("| Node | Keys | Percentage |\n")
        f.write("|------|------|------------|\n")
        total = sum(dist.values())
        for node, count in sorted(dist.items()):
            pct = round(count / total * 100, 1)
            f.write(f"| {node} | {count} | {pct}% |\n")

        f.write(f"\n## Node Addition Impact\n\n")
        f.write(f"When adding `node-4` to a 3-node ring:\n\n")
        f.write(f"- Keys moved: {moved} / 10,000 ({round(moved/100, 1)}%)\n")
        f.write(f"- Keys unchanged: {10000 - moved} / 10,000 ({round((10000-moved)/100, 1)}%)\n")
        f.write(f"\nVirtual nodes per physical node: 150\n")

    print(f"Consistent hashing report: {REPORT}")


if __name__ == "__main__":
    main()
