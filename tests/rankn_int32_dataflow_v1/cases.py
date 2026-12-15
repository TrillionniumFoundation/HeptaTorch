"""Independent bounded strided-Tensor recipes for protocol 147 qualification.

This file generates inputs, not expected native answers. Expected values and
contiguous layouts are produced by the separate pinned PyTorch process.
"""
import hashlib
import json
import math
import struct

DTYPES = {0: ("float32", 4), 1: ("bool", 1), 2: ("int64", 8),
          4: ("float64", 8), 5: ("float16", 2), 6: ("bfloat16", 2), 7: ("int32", 4)}
BITS = {
    0: [0, 0x80000000, 1, 0x3f800000, 0xbf800000, 0x7f800000,
        0xff800000, 0x7fc12345, 0x7fa12345, 0x00800000, 0x7f7fffff],
    1: [0, 1, 1, 0],
    7: [0, 1, 0xffffffff, 0x80000000, 0x7fffffff, 0x80000001, 0x7ffffffe, 0xfffffffe],
    2: [0, 1, 2**63-1, 2**63, 2**64-1, 12345678901234567],
    5: [0, 0x8000, 1, 0x3c00, 0xbc00, 0x7c00, 0xfc00, 0x7e55, 0x7d55],
    6: [0, 0x8000, 1, 0x3f80, 0xbf80, 0x7f80, 0xff80, 0x7fc5, 0x7fa5],
    4: [0, 2**63, 1, 0x3ff0000000000000, 0xbff0000000000000,
        0x7ff0000000000000, 0xfff0000000000000, 0x7ff8123456789abc,
        0x7ff0123456789abc, 0x0010000000000000],
}


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def c_strides(shape):
    answer = [0] * len(shape)
    step = 1
    for axis in range(len(shape)-1, -1, -1):
        answer[axis] = step
        step *= max(shape[axis], 1)
    return answer


def storage_data(dtype, elements):
    name, width = DTYPES[dtype]
    values = BITS[dtype]
    return b"".join(values[i % len(values)].to_bytes(width, "little") for i in range(elements))


def recipe(dtype, rank, layout):
    shape = [1] * rank
    if rank:
        shape[-1] = 3
    if rank >= 2:
        shape[0] = 2
    if rank >= 5:
        shape[rank // 2] = 2
    strides = c_strides(shape)
    offset = 0
    if layout == "gapped_offset":
        strides = [s * 2 for s in strides]
        offset = 2
    elif layout == "permuted" and rank >= 2:
        order = list(range(rank))
        order[0], order[-1] = order[-1], order[0]
        step = 1
        for axis in reversed(order):
            strides[axis] = step
            step *= max(shape[axis], 1)
        offset = 1
    elif layout == "broadcast" and rank:
        strides[-1] = 0
        offset = 1
    elif layout == "empty" and rank:
        shape[rank // 2] = 0
        strides = [2**63-1 if n == 1 else s for n, s in zip(shape, strides)]
        offset = 5
    elif layout == "singleton_max_stride":
        shape = [1] * rank
        strides = [2**63-1] * rank
        offset = 1
    count = math.prod(shape)
    elements = (offset + 1 + sum((n-1)*s for n, s in zip(shape, strides))) if count else 2
    raw = storage_data(dtype, elements)
    return dict(id=f"d{dtype}-r{rank}-{layout}", dtype=dtype, dtype_name=DTYPES[dtype][0],
                width=DTYPES[dtype][1], shape=shape, strides=strides, offset=offset,
                storage_elements=elements, physical_hex=raw.hex(), layout=layout)


def cases():
    rows = []
    for rank in range(65):
        for dtype in DTYPES:
            for layout in ("dense", "gapped_offset", "permuted", "broadcast"):
                rows.append(recipe(dtype, rank, layout))
    for rank in (1, 4, 5, 8, 16, 32, 63, 64):
        for dtype in DTYPES:
            for layout in ("empty", "singleton_max_stride"):
                rows.append(recipe(dtype, rank, layout))
    assert len(rows) == 1932
    for index, word in enumerate(BITS[7]):
        row = recipe(7, 0, "dense")
        row.update(id=f"d7-boundary-{index:02d}", layout="boundary", physical_hex=word.to_bytes(4, "little").hex())
        rows.append(row)
    assert len(rows) == 1940 and len({r["id"] for r in rows}) == len(rows)
    return rows


def geometry(row):
    words = [row["dtype"], len(row["shape"]), row["offset"], row["storage_elements"],
             *row["shape"], *row["strides"]]
    return struct.pack("<" + "Q" * len(words), *words)


def alias_recipe(row):
    result = dict(row)
    result["shape"] = list(reversed(row["shape"]))
    result["strides"] = list(reversed(row["strides"]))
    return result
