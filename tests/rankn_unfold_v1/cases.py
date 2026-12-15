"""Frozen finite unfold recipes; importing this file executes no Torch or native code."""
import hashlib
import itertools
import json
import math

DTYPES = {0: ("float32", 4), 1: ("bool", 1), 2: ("int64", 8),
          4: ("float64", 8), 5: ("float16", 2), 6: ("bfloat16", 2)}
WORDS = {
  0: (0, 0x80000000, 0x3f800000, 0xbf800000, 0x7f800000, 0x7fc01234, 0x7f800001),
  1: (0, 1, 2, 255, 128, 3),
  2: (0, 1, (1 << 63) - 1, 1 << 63, (1 << 64) - 1, 17),
  4: (0, 1 << 63, 0x3ff0000000000000, 0x7ff0000000000000, 0x7ff8000000001234, 0x7ff0000000000001),
  5: (0, 0x8000, 0x3c00, 0x7c00, 0x7e35, 0x7c01),
  6: (0, 0x8000, 0x3f80, 0x7f80, 0x7fc5, 0x7f81),
}
CASE_COUNT = 1800
POPULATION_SHA256 = "7d4a86af32784b87d23adc614f9029a48ae9ba48d57ae88561f473c697e25cf0"


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def source(dtype, shape, strides, offset=0, storage=None):
    count = math.prod(shape)
    if storage is None:
        storage = offset + 1 + sum((n - 1) * stride for n, stride in zip(shape, strides)) if count else offset
    width = DTYPES[dtype][1]
    raw = b"".join(WORDS[dtype][i % len(WORDS[dtype])].to_bytes(width, "little") for i in range(storage))
    return dict(dtype=dtype, shape=shape, strides=strides, offset=offset,
                storage_elements=storage, physical_hex=raw.hex())


def layouts():
    result = [
        ("scalar", [], [], 1),
        ("empty", [0], [7], 0),
        ("singleton", [1], [17], 1),
        ("vector", [5], [2], 1),
        ("empty-middle", [2, 0, 3], [8, 4, 1], 2),
        ("dense", [3, 4], [4, 1], 1),
        ("transpose", [4, 3], [1, 4], 0),
        ("overlap", [3, 3], [1, 1], 1),
        ("broadcast", [3, 4], [0, 1], 1),
        ("all-zero-stride", [3, 4], [0, 0], 0),
        ("singleton-strides", [1, 3, 1, 2], [97, 4, 59, 1], 1),
    ]
    for rank in (5, 8, 32, 63):
        result.append(("rank" + str(rank), [1] * (rank - 1) + [3], [7] * (rank - 1) + [1], 1))
    return result


def cases():
    rows = []
    for dtype in DTYPES:
        for label, shape, strides, offset in layouts():
            rank = len(shape)
            dims = list(dict.fromkeys((0, -1, -max(rank, 1), max(rank - 1, 0))))
            triples = []
            for dim in dims:
                normalized = dim % max(rank, 1)
                extent = shape[normalized] if rank else 1
                triples.extend((dim, size, step) for size, step in (
                    (0, 1), (min(2, extent), 1), (extent, 2), (0, 2)))
            triples.extend(((max(rank, 1), 0, 1), (-max(rank, 1) - 1, 0, 1),
                            (0, -1, 1), (0, 0, 0), (0, 0, -1),
                            (0, (shape[0] if rank else 1) + 1, 1)))
            for index, (dimension, size, step) in enumerate(dict.fromkeys(triples)):
                rows.append(dict(id=f"d{dtype}:{label}:{index}", input=source(dtype, shape, strides, offset),
                                 dimension=dimension, size=size, step=step, retained_view=bool(index % 2)))
        for label, shape, strides, dimension, size, step in (
            ("scalar-maxstep", [], [], -1, 1, (1 << 63) - 1),
            ("zero-stride-maxstep", [3], [0], -1, 2, (1 << 63) - 1),
            ("maxstride-identity", [1], [(1 << 63) - 1], 0, 1, 1),
            ("minimum-dimension", [1], [1], -(1 << 63), 0, 1),
            ("minimum-size", [1], [1], 0, -(1 << 63), 1),
            ("minimum-step", [1], [1], 0, 0, -(1 << 63)),
        ):
            rows.append(dict(id=f"d{dtype}:{label}", input=source(dtype, shape, strides),
                             dimension=dimension, size=size, step=step, retained_view=True))
    if CASE_COUNT:
        if len(rows) != CASE_COUNT or digest(rows) != POPULATION_SHA256:
            raise ValueError("frozen entire unfold recipe population changed")
    return rows


def coverage(rows):
    return dict(cases=len(rows), dtypes=sorted({r["input"]["dtype"] for r in rows}),
                input_ranks=sorted({len(r["input"]["shape"]) for r in rows}),
                retained_view_cases=sum(r["retained_view"] for r in rows),
                zero_size_cases=sum(r["size"] == 0 for r in rows),
                empty_source_cases=sum(math.prod(r["input"]["shape"]) == 0 for r in rows),
                negative_dimension_cases=sum(r["dimension"] < 0 for r in rows),
                raw_bool_and_nan_bits=True)


def logical(row, shape=None, strides=None):
    shape = row["shape"] if shape is None else shape
    strides = row["strides"] if strides is None else strides
    raw = bytes.fromhex(row["physical_hex"])
    width = DTYPES[row["dtype"]][1]
    indices = (row["offset"] + sum(i * stride for i, stride in zip(index, strides))
               for index in itertools.product(*(range(n) for n in shape)))
    return b"".join(raw[index * width:(index + 1) * width] for index in indices)
