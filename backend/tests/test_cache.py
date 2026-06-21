import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "backend"))

from app.cache.node import CacheNode
from app.cache.ring import ConsistentHashRing


def test_same_prefix_same_node():
    nodes = [CacheNode(f"node-{i}") for i in range(1, 4)]
    ring = ConsistentHashRing(nodes, virtual_nodes=150)
    node1 = ring.get_node_name("suggest:iphone")
    node2 = ring.get_node_name("suggest:iphone")
    assert node1 == node2


def test_cache_hit():
    node = CacheNode("node-1", ttl_seconds=300)
    node.set("key1", [{"query": "test", "score": 100}])
    assert node.get("key1") is not None


def test_cache_miss():
    node = CacheNode("node-1")
    assert node.get("nonexistent") is None


def test_ttl_expiration():
    node = CacheNode("node-1", ttl_seconds=1)
    node.set("key1", "value")
    assert node.get("key1") == "value"
    time.sleep(1.1)
    assert node.get("key1") is None


def test_node_addition_rebalance():
    nodes = [CacheNode(f"node-{i}") for i in range(1, 4)]
    ring = ConsistentHashRing(nodes, virtual_nodes=150)
    new_node = CacheNode("node-4")
    moved = ring.keys_moved_on_add(new_node, sample_size=10000)
    assert 0 < moved < 10000
    assert "node-4" in ring.nodes


def test_add_remove_node():
    ring = ConsistentHashRing(virtual_nodes=50)
    n1 = CacheNode("node-1")
    n2 = CacheNode("node-2")
    ring.add_node(n1)
    ring.add_node(n2)
    assert len(ring.nodes) == 2
    ring.remove_node("node-1")
    assert len(ring.nodes) == 1
    assert ring.get_node_name("test") == "node-2"


def test_key_distribution():
    nodes = [CacheNode(f"node-{i}") for i in range(1, 4)]
    ring = ConsistentHashRing(nodes, virtual_nodes=150)
    dist = ring.key_distribution()
    assert sum(dist.values()) == 10000
    for count in dist.values():
        assert 2000 < count < 5000
