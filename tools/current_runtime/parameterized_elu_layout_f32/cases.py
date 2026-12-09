#!/usr/bin/env python3
"""Deterministic ELU iterator/layout matrix: original 480 and 240 boundaries.

This recovered source defines inputs only. It contains no expected numeric
answers and does not transfer observations from the lost execution environment.
"""
from __future__ import annotations

import itertools
import math
import struct

WORDS = (0xbf317218, 0xbf000001, 0xc1851591, 0x7fc00042, 0x7f800123, 0xffc000ef, 0xb3800000, 0xc0000000)
SEEDS = (0x3f800000, 0x7fc000ab, 0xffc000ef, 0xc0000000, 0, 0x80000000, 0x7f800000)
ALPHAS = (0x3fb999999999999a, 0x3ff0000000000000, 0xbff0000000000000)
HUGE = (1 << 63) - 1


def contiguous(shape):
    result, stride = [], 1
    for extent in reversed(shape):
        result.append(stride)
        stride *= max(extent, 1)
    return tuple(reversed(result))


def transposed(shape):
    result, stride = [], 1
    for extent in shape:
        result.append(stride)
        stride *= max(extent, 1)
    return tuple(result)


def backing(shape, strides, offset=0):
    return 4 if math.prod(shape) == 0 else offset + 1 + sum((n - 1) * s for n, s in zip(shape, strides))


def packwords(words):
    return b"".join(struct.pack("<I", word) for word in words)


def cases():
    rows = []

    def add(family, label, shape, input_strides, input_offset, seed_strides, alpha):
        input_count = backing(shape, input_strides, input_offset)
        seed_count = backing(shape, seed_strides)
        rows.append({
            "index": len(rows),
            "family": family,
            "label": label,
            "shape": list(shape),
            "input_strides": list(input_strides),
            "input_offset": input_offset,
            "seed_strides": list(seed_strides),
            "alpha_u64": alpha,
            "root_hex": packwords(WORDS[(i * 3) % len(WORDS)] for i in range(input_count)).hex(),
            "seed_root_hex": packwords(SEEDS[(i * 5) % len(SEEDS)] for i in range(seed_count)).hex(),
        })

    shapes = ((2, 17), (17, 2), (3, 33), (33, 3), (2, 16), (16, 2),
              (2, 8), (8, 2), (1, 2, 17, 1), (2, 1, 1, 17))
    for shape in shapes:
        inputs = ((1,) * len(shape), contiguous(shape), transposed(shape), (0,) + (1,) * (len(shape) - 1))
        seeds = (contiguous(shape), transposed(shape), (0,) * len(shape), (1,) * len(shape))
        for input_strides, seed_strides, alpha in itertools.product(inputs, seeds, ALPHAS):
            add("original-reproducer480", "overlap-iterator", shape, input_strides, 0, seed_strides, alpha)
    assert len(rows) == 480

    geometries = (
        ("scalar-offset", (), (), 2),
        ("empty-vector", (0,), (1,), 0),
        ("empty-transpose", (2, 0), (1, 2), 1),
        ("empty-high-offset", (1, 0, 3, 1), (HUGE, 1, 7, HUGE), (1 << 58) + 3),
        ("contiguous-middle-singleton", (2, 1, 3), (3, 1, 1), 0),
        ("contiguous-huge-singleton", (2, 1, 3), (3, HUGE, 1), 1),
        ("contiguous-front-singleton", (1, 2, 3), (HUGE, 3, 1), 2),
        ("contiguous-tail-singleton", (2, 3, 1), (3, 1, HUGE), 1),
        ("dense-middle-singleton", (2, 1, 3), (1, 100, 2), 1),
        ("dense-front-singleton", (1, 2, 3), (100, 1, 2), 2),
        ("dense-tail-singleton", (2, 3, 1), (1, 2, 100), 1),
        ("dense-rank4-singletons", (2, 1, 3, 1), (1, 100, 2, 101), 1),
        ("channels-last-singletons", (1, 2, 1, 3), (100, 1, 101, 2), 1),
        ("channels-last", (2, 3, 2, 2), (12, 1, 6, 3), 0),
        ("channels-last-front-singletons", (1, 3, 1, 17), (100, 1, 101, 3), 1),
        ("broadcast-all", (3, 5), (0, 0), 2),
        ("broadcast-columns", (3, 17), (1, 0), 1),
        ("broadcast-rank3", (2, 3, 17), (0, 1, 3), 2),
        ("gapped", (2, 3), (9, 2), 2),
        ("gapped-huge-singleton", (2, 1, 17), (35, HUGE, 2), 1),
    )
    for label, shape, input_strides, offset in geometries:
        seeds = (contiguous(shape), transposed(shape), (0,) * len(shape), input_strides)
        for seed_strides, alpha in itertools.product(seeds, ALPHAS):
            add("geometry-boundary240", label, shape, input_strides, offset, seed_strides, alpha)
    assert len(rows) == 720
    return rows


if __name__ == "__main__":
    import json
    print(json.dumps(cases(), sort_keys=True, separators=(",", ":")))
