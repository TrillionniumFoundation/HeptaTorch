"""Independent bounded physical operands for protocol-149 qualification."""
import hashlib
import json
import math
import struct

MIN = -(1 << 63)
MAX = (1 << 63)-1
MASK = (1 << 64)-1
DATA_MIN = -(1 << 31)
DATA_MAX = (1 << 31)-1
DATA_MASK = (1 << 32)-1
ACTIONS = {1: "add", 2: "sub", 3: "mul"}
PATTERNS = {
    "mixed": [-7, 3, -2, 5, -11, 13, -17, 19, -23, 29, -31, 37],
    "extrema": [DATA_MIN, DATA_MAX, -1, 1, 2, -2, 0, DATA_MIN+1, DATA_MAX-1],
    "wrap": [DATA_MAX, DATA_MIN, -DATA_MAX, 2, -3, DATA_MIN+1, 17, -19, (1 << 16)+1, (1 << 16)+3, -5, 7],
}
MODES = ("dense", "permuted", "mixed-layout", "zero-and-overlap", "left-scalar", "right-scalar",
         "rank-promotion", "alternating-broadcast", "singleton-max-stride", "same-handle", "shared-alias")


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def c_strides(shape):
    strides, step = [0]*len(shape), 1
    for i in reversed(range(len(shape))):
        strides[i] = step
        step *= max(shape[i], 1)
    return strides


def base_shape(rank):
    shape = [1]*rank
    if rank:
        shape[-1] = 3
    if rank >= 2:
        shape[0] = 2
    if rank >= 5:
        shape[rank//2] = 2
    return shape


def operand(shape, layout, pattern, phase=0):
    strides, offset = c_strides(shape), 0
    if layout == "gapped":
        strides, offset = [s*3 for s in strides], 2
    elif layout == "permuted":
        order = list(range(len(shape)))
        if len(order) >= 2:
            order[0], order[-1] = order[-1], order[0]
        step = 1
        for i in reversed(order):
            strides[i] = step
            step *= max(shape[i], 1)
        offset = 1
    elif layout == "zero":
        if shape:
            strides[-1] = 0
        offset = 1
    elif layout == "overlap":
        strides, offset = [1]*len(shape), 2
    elif layout == "max-stride":
        assert all(n == 1 for n in shape)
        strides, offset = [MAX]*len(shape), 1
    else:
        assert layout == "dense"
    if math.prod(shape):
        elements = offset+1+sum((n-1)*s for n, s in zip(shape, strides))
    else:
        elements, offset = 2, 5
    pool = PATTERNS[pattern]
    raw = b"".join((pool[(i+phase) % len(pool)] & DATA_MASK).to_bytes(4, "little") for i in range(elements))
    return dict(dtype=7, width=4, shape=list(shape), strides=strides, offset=offset,
                storage_elements=elements, physical_hex=raw.hex(), layout=layout)


def recipe(rank, mode, pattern):
    shape = base_shape(rank)
    left_shape, right_shape = shape[:], shape[:]
    left_layout = right_layout = "dense"
    relation = "independent"
    if mode == "permuted":
        left_layout = right_layout = "permuted"
    elif mode == "mixed-layout":
        left_layout, right_layout = "gapped", "permuted"
    elif mode == "zero-and-overlap":
        left_layout, right_layout = "zero", "overlap"
    elif mode == "left-scalar":
        left_shape, right_layout = [], "permuted"
    elif mode == "right-scalar":
        right_shape, left_layout = [], "permuted"
    elif mode == "rank-promotion":
        right_shape = shape[-min(rank, 3):] if rank else []
        left_layout, right_layout = "gapped", "zero"
    elif mode == "alternating-broadcast":
        left_shape = [size if i % 2 == 0 else 1 for i, size in enumerate(shape)]
        right_shape = [1 if i % 2 == 0 else size for i, size in enumerate(shape)]
        left_layout, right_layout = "gapped", "permuted"
    elif mode == "singleton-max-stride":
        left_shape = right_shape = [1]*rank
        left_layout = right_layout = "max-stride"
    elif mode == "same-handle":
        relation, left_layout = "same-handle", "permuted"
    elif mode == "shared-alias":
        relation, left_layout = "shared-storage", "gapped"
        left_shape = [2 if n > 1 else n for n in shape]
    elif mode in ("empty-left", "empty-right", "empty-both"):
        assert rank > 0
        axis = rank//2
        if mode != "empty-right":
            left_shape[axis] = 0
        if mode != "empty-left":
            right_shape[axis] = 0
        if mode == "empty-left":
            right_shape[axis] = 1
        if mode == "empty-right":
            left_shape[axis] = 1
        left_layout, right_layout = "gapped", "permuted"
    elif mode == "incompatible":
        assert rank > 0
        left_shape[-1], right_shape[-1] = 2, 3
    else:
        assert mode == "dense"
    left = operand(left_shape, left_layout, pattern)
    right = operand(right_shape, right_layout, pattern, 3)
    if relation == "same-handle":
        right = dict(left)
    elif relation == "shared-storage":
        right = dict(left, shape=left["shape"][::-1], strides=left["strides"][::-1], layout="reverse-axis-alias")
    return dict(id=f"r{rank:02d}-{mode}-{pattern}", rank=rank, mode=mode, pattern=pattern,
                relation=relation, left=left, right=right)


def cases():
    rows = [recipe(rank, mode, pattern) for rank in range(65) for mode in MODES for pattern in PATTERNS]
    rows += [recipe(rank, mode, "extrema") for rank in range(1, 65)
             for mode in ("empty-left", "empty-right", "empty-both", "incompatible")]
    assert len(rows) == 2401 and len({r["id"] for r in rows}) == len(rows)
    return rows


def geometry(row):
    values = [row["dtype"], len(row["shape"]), row["offset"], row["storage_elements"], *row["shape"], *row["strides"]]
    return struct.pack("<"+"Q"*len(values), *values)
