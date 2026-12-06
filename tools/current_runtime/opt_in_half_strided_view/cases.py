"""Independent view geometries and raw inputs, with no candidate-derived answers."""
import itertools

HALF_OFFSETS = (0, 1, 4, 5, (1 << 29) - 1, 1 << 29, (1 << 29) + 1,
                1 << 40, (1 << 62) - 1, 1 << 62, (1 << 62) + 1, (1 << 63) - 1)


def layouts():
    for shape in ((2, 3), (2, 1, 3), (2, 3, 2, 4)):
        for order in itertools.permutations(range(len(shape))):
            for gap in (1, 2):
                strides, step = [0] * len(shape), gap
                for axis in order:
                    strides[axis], step = step, step * max(1, shape[axis])
                offset = 3 if gap == 2 else 0
                backing = offset + 5 + sum((n - 1) * s for n, s in zip(shape, strides))
                yield {"name": "permutation-gap%d-%s" % (gap, order), "shape": shape,
                       "strides": tuple(strides), "offset": offset, "backing": backing}
    for name, shape, strides, offset, backing in (
        ("scalar-offset", (), (), 3, 9),
        ("vector-offset", (7,), (1,), 1, 12),
        ("vector-gap", (4,), (2,), 1, 12),
        ("vector-repeat", (9,), (0,), 2, 4),
        ("overlap", (3, 3), (1, 1), 2, 10),
        ("overlap-unequal", (2, 4), (2, 1), 1, 10),
        ("zero-stride", (3, 2, 4), (0, 1, 0), 1, 4),
        ("singleton", (1, 1, 1, 1), (99, 77, 55, 33), 4, 8),
        ("diagonal", (5,), (6,), 0, 25),
        ("channels-last", (2, 3, 4, 5), (60, 1, 15, 3), 3, 126),
    ):
        yield {"name": name, "shape": shape, "strides": strides,
               "offset": offset, "backing": backing}


def nonempty_cases():
    for dtype in (5, 6):
        for geometry in layouts():
            yield {**geometry, "dtype": dtype, "requires_grad": False}
        for name, shape, strides in (("exhaustive-contiguous", (65536,), (1,)),
                                     ("exhaustive-transpose", (256, 256), (1, 256))):
            yield {"name": name, "dtype": dtype, "shape": shape, "strides": strides,
                   "offset": 0, "backing": 65536, "exhaustive": True, "requires_grad": False}
    for dtype in (0, 4):
        for geometry in layouts():
            for requires in ((False, True) if dtype == 0 else (False,)):
                yield {**geometry, "dtype": dtype, "requires_grad": requires}


def empty_layouts():
    for rank in range(1, 5):
        for empty_axis in range(rank):
            shape = [axis + 2 for axis in range(rank)]
            shape[empty_axis] = 0
            for label, strides in (("ordinary", [3 * (rank - axis) for axis in range(rank)]),
                                   ("zero-strides", [0] * rank),
                                   ("large-unused-strides", [(1 << 40) + axis for axis in range(rank)])):
                yield {"name": "rank%d-zero%d-%s" % (rank, empty_axis, label),
                       "shape": tuple(shape), "strides": tuple(strides)}


def empty_cases():
    for dtype in (5, 6):
        for geometry in empty_layouts():
            for offset in HALF_OFFSETS:
                for backing in (0, 4):
                    yield {**geometry, "dtype": dtype, "offset": offset, "backing": backing,
                           "requires_grad": False}
    # F32/F64 aliases keep their preceding empty-offset interpretation.
    for dtype in (0, 4):
        for offset in (0, 1, 4, 1 << 40, (1 << 61) - 1, 1 << 61, (1 << 63) - 1):
            for requires in ((False, True) if dtype == 0 else (False,)):
                yield {"name": "existing-empty-float", "dtype": dtype, "shape": (0, 3),
                       "strides": (1 << 40, 0), "offset": offset,
                       "backing": 4, "requires_grad": requires}


def tagged_offset_cases():
    for dtype in (5, 6):
        for offset in ((1 << 62) - 1, 1 << 62, (1 << 62) + 1, (1 << 63) - 1):
            yield {"name": "half-offset-representation-boundary", "dtype": dtype,
                   "shape": (0, 3), "strides": (0, 1 << 40), "offset": offset,
                   "backing": 4, "requires_grad": False}


def invalid_cases():
    for dtype in (5, 6, 0, 4):
        for label, shape, strides, offset in (
            ("negative-size", (-1,), (1,), 0),
            ("negative-size-after-zero", (0, -1), (1, 1), 0),
            ("negative-size-before-zero", (-1, 0), (1, 1), 0),
            ("negative-stride", (0,), (-1,), 0),
            ("negative-stride-unused-axis", (2, 0), (-1, 1), 0),
            ("negative-offset", (0,), (1,), -1),
            ("nonempty-past-storage", (1,), (1,), 4),
            ("nonempty-wide-span", (2,), (1 << 40,), 0),
        ):
            yield {"name": label, "dtype": dtype, "shape": shape, "strides": strides,
                   "offset": offset, "backing": 4,
                   "expected_status": 2 if label.startswith("nonempty-") else 3}
