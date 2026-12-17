"""Independent physical inputs; expected results come from real pinned Torch."""
import hashlib
import json
import math
import struct

MIN = -(1 << 31)
MAX = (1 << 31) - 1
MASK = (1 << 32) - 1
GEOMETRY_MIN = -(1 << 63)
GEOMETRY_MAX = (1 << 63) - 1
GEOMETRY_MASK = (1 << 64) - 1
ACTIONS = {1: "sum", 2: "prod", 3: "amin", 4: "amax"}
PATTERNS = {
    "mixed": [-7, 3, -2, 5, -11, 13, -17, 19, -23, 29, -31, 37],
    "extrema": [MIN, MAX, -1, 1, 2, -2, 0, MIN + 1, MAX - 1],
    "wrap": [MAX, MAX, -MAX, 2, -3, MIN + 1, 17, -19,
             (1 << 16) + 1, (1 << 16) + 3, -5, 7],
}
LAYOUTS = ("dense", "gapped", "permuted", "broadcast", "overlap", "singleton")


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def c_strides(shape):
    answer = [0] * len(shape)
    step = 1
    for axis in reversed(range(len(shape))):
        answer[axis] = step
        step *= max(shape[axis], 1)
    return answer


def data(values):
    return b"".join((v & MASK).to_bytes(4, "little") for v in values)


def recipe(rank, layout, pattern):
    shape = [1] * rank
    if rank:
        shape[-1] = 3
    if rank >= 2:
        shape[0] = 2
    if rank >= 5:
        shape[rank // 2] = 2
    strides = c_strides(shape)
    offset = 0
    if layout == "gapped":
        strides = [3 * s for s in strides]
        offset = 2
    elif layout == "permuted":
        order = list(range(rank))
        if rank >= 2:
            order[0], order[-1] = order[-1], order[0]
        step = 1
        for axis in reversed(order):
            strides[axis] = step
            step *= shape[axis]
        offset = 1
    elif layout == "broadcast":
        if rank:
            strides[-1] = 0
        offset = 1
    elif layout == "overlap":
        strides = [1] * rank
        offset = 2
    elif layout == "singleton":
        shape, strides, offset = [1] * rank, [GEOMETRY_MAX] * rank, 1
    elif layout == "empty":
        assert rank > 0
        shape[rank // 2] = 0
        strides = [GEOMETRY_MAX if size == 1 else stride for size, stride in zip(shape, strides)]
        offset = 5
    else:
        assert layout == "dense"
    elements = offset + 1 + sum((n-1)*s for n, s in zip(shape, strides)) if math.prod(shape) else 2
    pool = PATTERNS[pattern]
    physical = data([pool[i % len(pool)] for i in range(elements)])
    return dict(id=f"r{rank:02d}-{layout}-{pattern}", dtype=7, width=4, shape=shape,
                strides=strides, offset=offset, storage_elements=elements,
                physical_hex=physical.hex(), layout=layout, pattern=pattern)


def cases():
    rows = [recipe(rank, layout, pattern) for rank in range(65)
            for layout in LAYOUTS for pattern in PATTERNS]
    rows += [recipe(rank, "empty", "extrema") for rank in range(1, 65)]
    special = [[], [0], [1], [-1], [MIN], [MAX], [MIN, MAX], [MIN, -1],
               [MAX, 1], [MAX, MAX], [MIN, MIN], [-2, 3, -4],
               [1 << 16, 1 << 16], [MIN + 1, -3, 7], [0, MIN, MAX],
               [-5, -2, -9], [2, 7, 4], [MAX, -1, 1, MIN],
               [-1] * 13, [-1] * 14, [MAX] * 13, [MIN + 1] * 14]
    for index, values in enumerate(special):
        physical = data(values if values else [MIN, MAX])
        rows.append(dict(id=f"edge-vector-{index:02d}", dtype=7, width=4,
                         shape=[len(values)], strides=[1], offset=0,
                         storage_elements=len(values) if values else 2,
                         physical_hex=physical.hex(), layout="edge-vector", pattern="explicit"))
    for index, value in enumerate((MIN, MIN+1, -1, 0, 1, MAX-1, MAX)):
        rows.append(dict(id=f"edge-scalar-{index:02d}", dtype=7, width=4,
                         shape=[], strides=[], offset=0, storage_elements=1,
                         physical_hex=data([value]).hex(), layout="edge-scalar", pattern="explicit"))
    assert len(rows) == 1263 and len({r["id"] for r in rows}) == len(rows)
    return rows


def geometry(row):
    words = [row["dtype"], len(row["shape"]), row["offset"], row["storage_elements"],
             *row["shape"], *row["strides"]]
    return struct.pack("<" + "Q" * len(words), *words)


def alias_recipe(row):
    return dict(row, shape=row["shape"][::-1], strides=row["strides"][::-1])
