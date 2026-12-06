#!/usr/bin/env python3
"""Actual Half alias inputs; no preserve-format cast materializes these layouts."""
import itertools
import math

OPERATIONS = {5: "relu", 6: "neg", 19: "trunc", 20: "floor", 21: "ceil", 22: "frac", 27: "round"}


def geometry(name, shape, strides, offset=3, word=None):
    span = offset + 1 + sum((n - 1) * s for n, s in zip(shape, strides)) if math.prod(shape) else 4
    row = {"name": name, "shape": tuple(shape), "strides": tuple(strides),
           "offset": offset, "backing": max(16, span + 3)}
    if word is not None:
        row["word"] = word
    return row


def geometries(code, minimal=False):
    inf = 0x7c00 if code == 5 else 0x7f80
    quiet = 0x200 if code == 5 else 0x40
    # Width 32 is an AVX2 Half unary vector plus its boundary tails. Both
    # signs and quiet/signaling payloads must survive the direct input view.
    nan_words = (inf + 1, (inf + 1) | 0x8000, inf | quiet | 3, inf | quiet | 0x8003)
    for word in nan_words:
        for n in (31, 32, 33, 64, 65):
            yield geometry("nan-zero-stride", (n,), (0,), 7, word)
    for name, shape, strides, offset in (
        ("nan-inner-broadcast", (3, 33), (1, 0), 7),
        ("nan-outer-broadcast", (3, 33), (0, 1), 7),
        ("nan-multi-broadcast", (2, 3, 33), (0, 1, 0), 7),
        ("gap", (33,), (2,), 3),
        ("offset-contiguous", (33,), (1,), 7),
        ("offset-scalar", (), (), 7),
        ("offset-transpose", (33, 2), (1, 33), 3),
        ("empty-offset", (2, 0, 3), (11, 4, 1), 3),
    ):
        yield geometry(name, shape, strides, offset)
    if minimal:
        return
    for n in (1, 2, 15, 16, 17, 31, 32, 33, 63, 64, 65, 127, 128, 129):
        for stride in (0, 1, 2, 3):
            yield geometry("vector-boundary", (n,), (stride,), 3)
    for shape in ((2, 33), (2, 3, 17), (2, 3, 5, 7)):
        for order in itertools.permutations(range(len(shape))):
            for gap in (1, 2):
                strides, step = [0] * len(shape), gap
                for axis in order:
                    strides[axis], step = step, step * shape[axis]
                yield geometry("axis-permutation", shape, strides, 3)
    for name, shape, strides, offset in (
        ("overlap", (3, 5), (2, 1), 3),
        ("all-broadcast", (2, 3, 17), (0, 0, 0), 7),
        ("singleton-strides", (2, 1, 33), (1, 99, 2), 3),
        ("singleton-outer", (1, 3, 33), (1001, 33, 1), 3),
        ("empty-leading", (0, 33), (80, 2), 3),
        ("empty-high-offset", (2, 0, 3, 4), (40, 12, 4, 1), (1 << 63) - 1),
    ):
        yield geometry(name, shape, strides, offset)
    for stride in (1, 2):
        nan_count = 2046 if code == 5 else 254
        row = geometry("all-nan-encodings", (nan_count,), (stride,), 3)
        row["nan_encodings"] = True
        yield row


def input_words(row, code):
    inf = 0x7c00 if code == 5 else 0x7f80
    quiet = 0x200 if code == 5 else 0x40
    one = 0x3c00 if code == 5 else 0x3f80
    half = 0x3800 if code == 5 else 0x3f00
    pattern = (0, 0x8000, 1, 0x8001, inf - 1, inf, inf | 0x8000,
               inf + 1, (inf + 1) | 0x8000, inf | quiet | 3,
               inf | quiet | 0x8003, 0x7fff, 0xffff,
               half - 1, half, half + 1, one - 1, one, one + 1,
               one | 0x8000, (one + 1) | 0x8000,
               one + quiet, (one + quiet) | 0x8000,
               one + 2 * quiet + quiet // 2, (one + 2 * quiet + quiet // 2) | 0x8000)
    words = [pattern[i % len(pattern)] for i in range(row["backing"])]
    if "word" in row:
        words[row["offset"]] = row["word"]
    if row.get("nan_encodings"):
        nans = [word for word in range(65536) if (word & 0x7fff) > inf]
        for index, word in enumerate(nans):
            words[row["offset"] + index * row["strides"][0]] = word
    return words
