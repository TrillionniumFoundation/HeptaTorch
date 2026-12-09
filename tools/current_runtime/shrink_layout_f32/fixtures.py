"""Geometry regressions independent of the HIA layout implementation."""
import itertools
import math

PATTERN = (0xbf800000, 0xbf000000, 0x80000000, 0, 0x3f000000,
           0x3f800000, 0x7f800123, 0xffc000ef, 0x7f800000, 0xff800000)
SEEDS = (0x3f800000, 0x80000000, 0x7fc000ab, 0xffc000ef, 0xc0000000)


def contiguous(shape):
    result, stride = [], 1
    for size in reversed(shape):
        result.append(stride)
        stride *= max(1, size)
    return tuple(reversed(result))


def geometries():
    for shape in ((2, 3), (2, 3, 4), (2, 1, 3), (2, 3, 2, 4)):
        for order in itertools.permutations(range(len(shape))):
            for gap in (1, 2):
                strides, step = [0] * len(shape), gap
                for axis in order:
                    strides[axis] = step
                    step *= max(1, shape[axis])
                offset = 3 if gap == 2 else 0
                span = offset + 1 + sum((n - 1) * s for n, s in zip(shape, strides))
                yield "axis-permutation", shape, tuple(strides), offset, span + 4
    yield from (
        ("scalar-offset", (), (), 5, 9),
        ("singleton-stride", (1, 6), (99, 1), 0, 8),
        ("singleton-middle", (2, 1, 3), (3, 17, 1), 2, 10),
        ("singleton-transpose", (2, 1, 3), (1, 17, 2), 1, 8),
        ("all-singletons", (1, 1, 1, 1), (99, 77, 55, 33), 4, 8),
        ("overlap", (3, 3), (1, 1), 2, 10),
        ("overlap-unequal", (2, 4), (2, 1), 1, 10),
        ("equal-stride-unequal-extents", (2, 3), (1, 1), 2, 8),
        ("zero-stride", (3, 2, 4), (0, 1, 0), 1, 4),
        ("all-zero-strides", (2, 3, 4), (0, 0, 0), 3, 5),
        ("zero-inner-axis", (2, 3), (1, 0), 2, 6),
        ("zero-outer-axis", (2, 3), (0, 1), 2, 7),
        ("diagonal", (5,), (6,), 0, 25),
        ("channels-last", (2, 3, 4, 5), (60, 1, 15, 3), 0, 120),
        ("channels-last-offset", (2, 3, 4, 5), (60, 1, 15, 3), 3, 126),
        ("empty-first", (0, 3), (20, 2), 3, 10),
        ("empty-last", (3, 0), (2, 20), 3, 10),
        ("empty-middle-rank3", (2, 0, 3), (99, 17, 2), 3, 10),
        ("empty-rank4", (2, 3, 0, 4), (31, 17, 7, 2), 3, 10),
        ("empty-high-offset", (0, 3), (20, 2), 1 << 30, 10),
    )


def cases():
    result = []
    geometry = list(geometries())
    assert len(geometry) == 96
    for kind in (0, 1):
        for index, (name, shape, strides, offset, size) in enumerate(geometry):
            for mode in ("contiguous", "broadcast"):
                count = math.prod(shape)
                result.append(dict(index=len(result), kind=kind, name=name, shape=list(shape),
                    strides=list(strides), offset=offset, seed_mode=mode,
                    seed_strides=list(contiguous(shape) if mode == "contiguous" else (0,) * len(shape)),
                    storage_words=[PATTERN[(i * 3 + index) % len(PATTERN)] for i in range(size)],
                    seed_words=([SEEDS[(i * 3 + index) % len(SEEDS)] for i in range(count)]
                                if mode == "contiguous" else [0x7fc000ab]),
                    lambda_binary64=0x3fe0000000000000))
    assert len(result) == 384
    return result
