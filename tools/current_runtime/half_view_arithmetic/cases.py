"""Actual Half view geometries for pointwise square and reciprocal."""
import itertools
import math


def geometries(dtype):
    rows = []
    def add(name, shape, strides, offset, *, nan_words=False):
        count = math.prod(shape)
        required = offset + 1 + sum((n - 1) * s for n, s in zip(shape, strides)) if count else 8
        rows.append({"name": name, "shape": tuple(shape), "strides": tuple(strides),
                     "offset": offset, "backing": max(8, required), "nan_words": nan_words})
    for offset in (0, 3):
        add("scalar", (), (), offset)
        for n in (0, 1, 15, 16, 17, 31, 32, 33, 63, 64, 65):
            for stride in (0, 1, 2, 3):
                add("vector", (n,), (stride,), offset)
    for offset in (7, 8, 9, 10, 11, 12):
        for n in (31, 32, 33, 64, 65):
            add("nan-zero-stride", (n,), (0,), offset)
    add("nan-inner-broadcast", (3, 33), (1, 0), 7)
    add("nan-multi-broadcast", (2, 3, 33), (0, 1, 0), 7)
    for shape in ((2, 17), (2, 33), (2, 3, 17), (2, 3, 5, 7)):
        for permutation in itertools.permutations(range(len(shape))):
            strides = [0] * len(shape)
            step = 1
            for axis in reversed(permutation):
                strides[axis] = step
                step *= shape[axis]
            for offset in (0, 3):
                add("dense-permutation", shape, strides, offset)
    for shape, strides in (
        ((3, 17), (1, 0)), ((3, 33), (0, 1)), ((3, 33), (67, 2)),
        ((3, 5), (2, 1)), ((2, 3, 4, 5), (3, 1, 1, 0)),
        ((2, 1, 17, 1), (17, 139, 1, 97)), ((1, 3, 1, 33), (99, 1, 99, 3)),
        ((2, 3, 17), (0, 17, 1)), ((3, 2, 17), (17, 0, 1)),
        ((2, 3, 17), (130, 37, 2)), ((2, 3, 5, 7), (200, 50, 9, 1)),
    ):
        add("gap-broadcast-overlap-singleton", shape, strides, 3)
    for shape, strides in (((0,), (3,)), ((2, 0), (5, 1)), ((0, 3, 2), (7, 2, 1)),
                           ((2, 0, 3, 4), (40, 12, 4, 1))):
        for offset in (3, (1 << 63) - 1):
            add("empty", shape, strides, offset)
    count = 2046 if dtype == 5 else 254
    for stride in (1, 2):
        add("all-nan-encodings", (count,), (stride,), 3, nan_words=True)
    return rows


def input_words(row, dtype):
    inf = 0x7c00 if dtype == 5 else 0x7f80
    finite = (0x4000, 0xc200, 0x3800, 0xb800) if dtype == 5 else (0x4000, 0xc040, 0x3f00, 0xbf00)
    special = (0, 0x8000, 1, 0x8001, inf - 1, inf, inf | 0x8000,
               inf + 1, (inf + 1) | 0x8000, inf + 3, (inf + 3) | 0x8000, inf + 49, 0xffff) + finite
    words = [special[i % len(special)] for i in range(row["backing"])]
    if row["nan_words"]:
        nans = [word for word in range(65536) if (word & 0x7fff) > inf]
        for i, word in enumerate(nans):
            words[row["offset"] + i * row["strides"][0]] = word
    return words
