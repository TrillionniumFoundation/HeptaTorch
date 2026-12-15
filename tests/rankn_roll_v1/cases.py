"""Frozen input recipes for native roll; no Torch or numerical native execution."""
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
MAX = (1 << 63) - 1
MIN = -(1 << 63)
CASE_COUNT = 4602
POPULATION_SHA256 = "c254082feb64c23ca68264249eb4f7ab8caa490c9242244441f18d45d12288be"


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def source(dtype, shape, strides, offset=0, storage=None):
    count = math.prod(shape)
    if storage is None:
        storage = offset + 1 + sum((n - 1) * stride for n, stride in zip(shape, strides)) if count else offset
    width = DTYPES[dtype][1]
    raw = b"".join(WORDS[dtype][i % len(WORDS[dtype])].to_bytes(width, "little") for i in range(storage))
    return dict(dtype=dtype, shape=list(shape), strides=list(strides), offset=offset,
                storage_elements=storage, physical_hex=raw.hex())


def layouts():
    rows = [
        ("scalar", [], [], 1),
        ("empty", [0], [7], 0),
        ("empty-offset", [0], [MAX], 3),
        ("empty-middle", [2, 0, 3], [8, 4, 1], 2),
        ("singleton", [1], [17], 1),
        ("vector", [5], [2], 1),
        ("dense", [3, 4], [4, 1], 1),
        ("transpose", [4, 3], [1, 4], 1),
        ("overlap", [3, 3], [1, 1], 1),
        ("broadcast", [3, 4], [0, 1], 1),
        ("all-zero-stride", [3, 4], [0, 0], 0),
        ("singleton-strides", [1, 3, 1, 2], [97, 4, 59, 1], 1),
        ("gapped-rows", [2, 3], [10, 1], 1),
        ("channels-last", [2, 3, 2, 2], [12, 1, 6, 3], 1),
        ("channels-last-3d", [2, 2, 2, 2, 2], [16, 1, 8, 4, 2], 1),
        ("channels-last-singletons", [2, 1, 3, 1], [3, 1, 1, 1], 1),
        ("channels-last-gapped", [2, 3, 2, 2], [25, 1, 12, 6], 1),
        ("dense-permutation", [2, 3, 2], [1, 4, 2], 1),
        ("empty-rank64", [1] * 63 + [0], [3] * 64, 1),
    ]
    for rank in (5, 8, 32, 64):
        rows.append(("rank" + str(rank), [1] * (rank - 1) + [3], [7] * (rank - 1) + [1], 1))
    return rows


def cases():
    rows = []
    for dtype in DTYPES:
        for label, shape, strides, offset in layouts():
            rank = len(shape)
            operations = [([shift], []) for shift in (0, 1, -1, 7, -7, MAX, -MAX, MIN)]
            axes = list(range(rank)) if rank <= 5 else [0, rank // 2, rank - 1]
            for axis in axes:
                operations.extend((([1], [axis]), ([-1], [axis - rank]), ([0], [axis]),
                                   ([shape[axis] + 1], [axis]), ([MIN], [axis])))
            operations.extend((([1], [rank]), ([1], [-rank - 1]), ([1], [MIN]),
                               ([], []), ([1, 2], []), ([1], [0, 0]), ([1, 2], [0])))
            if rank:
                operations.extend((([1, 2], [0, 0]), ([1, -1], [0, -rank]),
                                   ([2, -3, 4], [0, rank // 2, -1]),
                                   ([1] * rank, list(range(rank))),
                                   ([-MAX + shape[0]], [0]), ([-MAX + shape[0] - 1], [0])))
            else:
                operations.extend((([1], [0]), ([1], [-1])))
            unique = list(dict.fromkeys((tuple(shifts), tuple(dims)) for shifts, dims in operations))
            for index, (shifts, dims) in enumerate(unique):
                rows.append(dict(id=f"d{dtype}:{label}:{index}",
                    input=source(dtype, shape, strides, offset), shifts=list(shifts), dims=list(dims),
                    retained_view=bool(index % 2)))
    if CASE_COUNT:
        if len(rows) != CASE_COUNT or digest(rows) != POPULATION_SHA256:
            raise ValueError("entire frozen roll population changed")
    return rows


def logical(row, shape=None, strides=None):
    shape = row["shape"] if shape is None else shape
    strides = row["strides"] if strides is None else strides
    raw = bytes.fromhex(row["physical_hex"])
    width = DTYPES[row["dtype"]][1]
    return b"".join(raw[(row["offset"] + sum(i * s for i, s in zip(coordinate, strides))) * width:
                            (row["offset"] + sum(i * s for i, s in zip(coordinate, strides))) * width + width]
                    for coordinate in itertools.product(*(range(n) for n in shape)))


def coverage(rows):
    return dict(cases=len(rows), dtypes=sorted({r["input"]["dtype"] for r in rows}),
        input_ranks=sorted({len(r["input"]["shape"]) for r in rows}),
        flatten_cases=sum(not r["dims"] for r in rows),
        empty_source_cases=sum(math.prod(r["input"]["shape"]) == 0 for r in rows),
        retained_view_cases=sum(r["retained_view"] for r in rows),
        repeated_dimension_cases=sum(len(set(r["dims"])) != len(r["dims"]) for r in rows),
        minimum_signed_shift_cases=sum(MIN in r["shifts"] for r in rows),
        middle_axes_included=True, raw_bool_and_nan_bits=True)
