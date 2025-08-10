from __future__ import annotations
import hashlib, json
from typing import Iterable, Tuple

# Simple Merkle tree over (name, bytes) leaves. Deterministic and minimal.

def h(x: bytes) -> bytes:
    return hashlib.sha256(x).digest()

def leaf_hash(name: str, content: bytes) -> bytes:
    return h(name.encode("utf-8") + b"\x00" + content)

def merkle_root(leaves: Iterable[Tuple[str, bytes]]) -> str:
    nodes = [leaf_hash(n, b) for (n, b) in leaves]
    if not nodes:
        return hashlib.sha256(b"").hexdigest()
    while len(nodes) > 1:
        if len(nodes) % 2 == 1:
            nodes.append(nodes[-1])  # duplicate last
        it = iter(nodes)
        nodes = [h(a + b) for a, b in zip(it, it)]
    return nodes[0].hex()