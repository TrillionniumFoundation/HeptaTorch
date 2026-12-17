"""Twelve literal F64 clone-chain recipes; no calculated gradient expectations."""
import hashlib
import json
import struct


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def cases():
    rows = []
    for kind, shape, strides, physical, seed, first in (
        ("vector", [2], [1], struct.pack("<2d", 1.0, -2.0).hex(), "held-explicit", 18),
        ("scalar", [], [], struct.pack("<d", 1.0).hex(), "implicit", 143),
    ):
        for depth in (2, 3):
            for mode in ("none", "root", "all"):
                retained = [] if mode == "none" else ([depth-1] if mode == "root" else list(range(depth)))
                rows.append(dict(id="%s/depth%d/retain-%s" % (kind, depth, mode),
                    target="clone-chain", seed=seed, depth=depth, retained=retained,
                    opcodes=[first if index % 2 == 0 else (143 if first == 18 else 18) for index in range(depth)],
                    memory_format=1, release_order="parent-first",
                    recipe=dict(shape=shape, strides=strides, offset=0, physical_hex=physical),
                    actions=["backward0", "backward1", "clear", "backward2"]))
    return rows
