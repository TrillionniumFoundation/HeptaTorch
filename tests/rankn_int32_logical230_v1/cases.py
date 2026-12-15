"""Physical input recipes for the seven-dtype, rank-N logical gate including native Int32."""
import hashlib
import json
import math
import struct

WIDTH = {0: 4, 1: 1, 2: 8, 4: 8, 5: 2, 6: 2, 7: 4}
NAMES = {0: "float32", 1: "bool", 2: "int64", 4: "float64", 5: "float16", 6: "bfloat16", 7: "int32"}
ACTIONS = {1: "any", 2: "all", 3: "count_nonzero"}
RANKS = (0, 1, 2, 4, 5, 8, 16, 32, 64)
MAX = (1 << 63)-1
MASK = (1 << 64)-1
# Include both zeros, subnormals, finite extrema, infinities and NaN payloads.
WORDS = {
    0: [0, 0x80000000, 1, 0x80000001, 0x3f800000, 0xbf800000,
        0x7f7fffff, 0x7f800000, 0xff800000, 0x7fc00000, 0xffc00001, 0x7f800001],
    1: [0, 1, 2, 128, 255],
    2: [0, 1, MASK, 1 << 63, MAX, 1 << 32, MASK-1],
    4: [0, 1 << 63, 1, (1 << 63)+1, 0x3ff0000000000000, 0xbff0000000000000,
        0x7fefffffffffffff, 0x7ff0000000000000, 0xfff0000000000000,
        0x7ff8000000000000, 0xfff8000000000001, 0x7ff0000000000001],
    5: [0, 0x8000, 1, 0x8001, 0x3c00, 0xbc00, 0x7bff, 0x7c00, 0xfc00, 0x7e00, 0xfe01, 0x7c01],
    6: [0, 0x8000, 1, 0x8001, 0x3f80, 0xbf80, 0x7f7f, 0x7f80, 0xff80, 0x7fc0, 0xffc1, 0x7f81],
    7: [0, 1, 0xffffffff, 0x80000000, 0x7fffffff, 0x80000001, 0x7ffffffe, 0xfffffffe],
}


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                     allow_nan=False).encode()).hexdigest()


def contiguous(shape):
    strides, step = [0]*len(shape), 1
    for axis in reversed(range(len(shape))):
        strides[axis], step = step, step*shape[axis]
    return strides


def recipe(dtype, rank, layout, pattern):
    shape = [] if rank == 0 else [6] if rank == 1 else [2]+[1]*(rank-2)+[3]
    if rank >= 5:
        shape[rank//2] = 2
    strides, offset = contiguous(shape), 0
    if layout == "gapped":
        strides, offset = [3*s for s in strides], 2
    elif layout == "permuted":
        strides, step, offset = [0]*rank, 1, 1
        for axis in range(rank):
            strides[axis], step = step, step*shape[axis]
    elif layout == "broadcast":
        if rank:
            strides[-1] = 0
        offset = 1
    elif layout == "singleton":
        shape, strides, offset = [1]*rank, [MAX]*rank, 1
    elif layout == "empty":
        assert rank
        shape[rank//2] = 0
        strides = [MAX if n == 1 else s for n, s in zip(shape, strides)]
        offset = 5  # Accepted empty descriptor beyond the two-element Storage.
    else:
        assert layout == "dense"
    zeros = WORDS[dtype][:1] if dtype in (1, 2, 7) else WORDS[dtype][:2]
    true = WORDS[dtype][1:] if dtype in (1, 2, 7) else WORDS[dtype][2:]
    pool = {"zeros": zeros, "true": true, "mixed": WORDS[dtype]}[pattern]
    elements = offset+1+sum((n-1)*s for n, s in zip(shape, strides)) if math.prod(shape) else 2
    width = WIDTH[dtype]
    raw = b"".join(pool[i % len(pool)].to_bytes(width, "little") for i in range(elements))
    return dict(id=f"d{dtype}-r{rank:02d}-{layout}-{pattern}", dtype=dtype, width=width,
                shape=shape, strides=strides, offset=offset, storage_elements=elements,
                physical_hex=raw.hex(), layout=layout, pattern=pattern)


def cases():
    rows = []
    for dtype in WIDTH:
        for rank in RANKS:
            rows.extend(recipe(dtype, rank, "dense", pattern) for pattern in ("zeros", "true", "mixed"))
            rows.extend(recipe(dtype, rank, layout, "mixed")
                        for layout in ("gapped", "permuted", "broadcast", "singleton"))
            if rank:
                rows.append(recipe(dtype, rank, "empty", "mixed"))
        for i, word in enumerate(WORDS[dtype]):
            rows.append(dict(id=f"d{dtype}-scalar-word-{i:02d}", dtype=dtype, width=WIDTH[dtype],
                shape=[], strides=[], offset=0, storage_elements=1,
                physical_hex=word.to_bytes(WIDTH[dtype], "little").hex(),
                layout="edge-scalar", pattern="raw-word"))
    for dtype, bound in ((1, 256), (5, 65536), (6, 65536)):
        width = WIDTH[dtype]
        rows.append(dict(id=f"d{dtype}-all-words-vector", dtype=dtype, width=width,
            shape=[bound], strides=[1], offset=0, storage_elements=bound,
            physical_hex=b"".join(i.to_bytes(width, "little") for i in range(bound)).hex(),
            layout="all-words-vector", pattern="raw-word"))
    assert len(rows) == 568 and len({row["id"] for row in rows}) == len(rows)
    return rows


def geometry(row):
    words = [row["dtype"], len(row["shape"]), row["offset"], row["storage_elements"],
             *row["shape"], *row["strides"]]
    return struct.pack("<"+"Q"*len(words), *words)


def alias_recipe(row):
    return dict(row, shape=row["shape"][::-1], strides=row["strides"][::-1])


def grad_input_cases():
    rows = [dict(id="f32-r2-leaf-view", dtype=0, width=4, shape=[2,3], strides=[3,1], offset=0,
                 storage_elements=6, physical_hex=struct.pack("<6f",0.0,-0.0,1.0,-2.0,3.0,4.0).hex(),
                 view_shape=[3,2], view_strides=[1,3], constructor="legacy-f32")]
    for dtype in (5,6):
        for rank in (5,64):
            row = recipe(dtype,rank,"dense","mixed")
            rows.append(dict(row,id=f"d{dtype}-r{rank}-grad-leaf-view",view_shape=row["shape"],
                             view_strides=row["strides"],constructor="typed-rankn"))
    return rows
