"""Fixed view inputs and requests, independent of the HIA implementation."""
import hashlib
import importlib.util
import json
from pathlib import Path

BASE = Path(__file__).resolve().parents[1] / "rankn_tensor/cases.py"
BASE_SHA = "9b816817a214ec2f9af90d106e213bdffa03f608578282cdab49aaa3206fd432"
assert hashlib.sha256(BASE.read_bytes()).hexdigest() == BASE_SHA
spec = importlib.util.spec_from_file_location("rankn_view_tensor_inputs", BASE)
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
DTYPES = base.DTYPES


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def operations(rank):
    rows, seen = [], set()
    def add(action, dims):
        key = (action, tuple(dims))
        if key not in seen:
            rows.append(dict(action=action, dims=list(dims)))
            seen.add(key)
    if rank == 0:
        for first in (-2, -1, 0, 1):
            for second in (-2, -1, 0, 1):
                add(1, [first, second])
    else:
        axes = list(range(rank)) if rank <= 4 else sorted({0, rank // 2, rank - 1})
        for first in axes:
            for second in axes:
                add(1, [first, second])
                add(1, [first - rank, second - rank])
                add(1, [first, second - rank])
                add(1, [first - rank, second])
        for invalid in (rank, -rank - 1, -(1 << 63), (1 << 63) - 1):
            add(1, [invalid, 0])
            add(1, [0, invalid])
    identity = list(range(rank))
    reversed_axes = list(reversed(identity))
    add(2, identity)
    add(2, reversed_axes)
    add(2, identity[1:] + identity[:1])
    add(2, [axis - rank for axis in reversed_axes])
    add(2, [axis - rank if index % 2 else axis for index, axis in enumerate(reversed_axes)])
    if rank > 1:
        exchanged = identity[:]
        exchanged[0], exchanged[-1] = exchanged[-1], exchanged[0]
        add(2, exchanged)
        add(2, [0] * rank)
        duplicate = identity[:]
        duplicate[-1] = -rank
        add(2, duplicate)
    if rank:
        add(2, identity[:-1])
        for invalid in (rank, -rank - 1, -(1 << 63), (1 << 63) - 1):
            add(2, [invalid] + identity[1:])
    add(2, identity + [0])
    return rows


def cases():
    rows = base.cases()
    for rank in (4, 5):
        shape = [2, 3, 2, 3] if rank == 4 else [2, 3, 2, 2, 3]
        strides = [18, 1, 9, 3] if rank == 4 else [36, 1, 18, 9, 3]
        for dtype in DTYPES:
            row = base.recipe(dtype, rank, "dense")
            elements = 40 if rank == 4 else 76
            row.update(id=f"d{dtype}-r{rank}-channels-last", shape=shape, strides=strides,
                       offset=2, storage_elements=elements,
                       physical_hex=base.storage_data(dtype, elements).hex(), layout="channels-last")
            rows.append(row)
    for rank in (0, 1, 4, 5, 64):
        for layout in ("dense", "gapped_offset"):
            row = base.recipe(1, rank, layout)
            row["id"] += "-noncanonical-bool"
            row["physical_hex"] = bytes([0, 2, 128, 255][i % 4] for i in range(row["storage_elements"])).hex()
            rows.append(row)
    for rank in (2, 3, 4, 5, 8, 16, 32, 63, 64):
        for dtype in DTYPES:
            row = base.recipe(dtype, rank, "dense")
            shape = [2, 3] + [1] * (rank - 2)
            row.update(id=f"d{dtype}-r{rank}-overlapping", shape=shape, strides=[1] * rank,
                       offset=2, storage_elements=6, physical_hex=base.storage_data(dtype, 6).hex(),
                       layout="overlapping")
            rows.append(row)
    assert len(rows) == 1732 and len({row["id"] for row in rows}) == len(rows)
    return [dict(input=row, operations=operations(len(row["shape"]))) for row in rows]
