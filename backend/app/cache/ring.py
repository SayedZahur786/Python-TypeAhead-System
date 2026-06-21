import hashlib
from bisect import bisect_right

from app.cache.node import CacheNode


class ConsistentHashRing:
    """Consistent hashing ring with virtual nodes for even key distribution."""

    def __init__(self, nodes: list[CacheNode] | None = None, virtual_nodes: int = 150):
        self.virtual_nodes = virtual_nodes
        self.ring: dict[int, str] = {}
        self.sorted_keys: list[int] = []
        self.nodes: dict[str, CacheNode] = {}
        if nodes:
            for node in nodes:
                self.add_node(node)

    def _hash(self, key: str) -> int:
        return int(hashlib.md5(key.encode()).hexdigest(), 16)

    def add_node(self, node: CacheNode) -> None:
        if node.name in self.nodes:
            return
        self.nodes[node.name] = node
        for i in range(self.virtual_nodes):
            vnode_key = f"{node.name}:vnode:{i}"
            h = self._hash(vnode_key)
            self.ring[h] = node.name
        self.sorted_keys = sorted(self.ring.keys())

    def remove_node(self, node_name: str) -> None:
        if node_name not in self.nodes:
            return
        del self.nodes[node_name]
        to_remove = [h for h, name in self.ring.items() if name == node_name]
        for h in to_remove:
            del self.ring[h]
        self.sorted_keys = sorted(self.ring.keys())

    def get_node(self, key: str) -> CacheNode:
        if not self.ring:
            raise RuntimeError("No nodes in hash ring")
        h = self._hash(key)
        idx = bisect_right(self.sorted_keys, h) % len(self.sorted_keys)
        node_name = self.ring[self.sorted_keys[idx]]
        return self.nodes[node_name]

    def get_node_name(self, key: str) -> str:
        return self.get_node(key).name

    def key_distribution(self) -> dict[str, int]:
        """Sample key distribution across nodes for reporting."""
        distribution: dict[str, int] = {name: 0 for name in self.nodes}
        sample_keys = [f"prefix_{i}" for i in range(10000)]
        for key in sample_keys:
            node_name = self.get_node_name(key)
            distribution[node_name] += 1
        return distribution

    def keys_moved_on_add(self, new_node: CacheNode, sample_size: int = 10000) -> int:
        """Count how many keys would move to a new node if added."""
        sample_keys = [f"prefix_{i}" for i in range(sample_size)]
        before = {key: self.get_node_name(key) for key in sample_keys}
        self.add_node(new_node)
        moved = sum(1 for key in sample_keys if self.get_node_name(key) != before[key])
        return moved
