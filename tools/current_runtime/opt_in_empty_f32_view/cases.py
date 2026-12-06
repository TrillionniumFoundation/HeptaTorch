"""Finite empty-view geometry and protocol controls; no expected tensor values."""

F32_MAX_ORDINARY_OFFSET = (1 << 61) - 1
OFFSETS = (0, 1, 4, 5, (1 << 28) - 1, 1 << 28, (1 << 28) + 1,
           1 << 30, 1 << 40, F32_MAX_ORDINARY_OFFSET,
           1 << 61, (1 << 61) + 1, (1 << 63) - 1)
F64_OFFSETS = (0, 1, 4, 5, (1 << 27) - 1, 1 << 27, (1 << 27) + 1,
               1 << 40, (1 << 63) - 1)


def layouts():
    for rank in range(1, 5):
        for empty_axis in range(rank):
            shape = [axis + 2 for axis in range(rank)]
            shape[empty_axis] = 0
            for label, strides in (
                ("ordinary", [3 * (rank - axis) for axis in range(rank)]),
                ("zero-strides", [0] * rank),
                ("large-unused-strides", [(1 << 40) + axis for axis in range(rank)]),
            ):
                yield {"name": "rank%d-zero%d-%s" % (rank, empty_axis, label),
                       "shape": tuple(shape), "strides": tuple(strides)}


def empty_cases():
    for dtype, offsets in ((0, OFFSETS), (4, F64_OFFSETS)):
        for geometry in layouts():
            for offset in offsets:
                for backing in (0, 4):
                    for requires in ((False, True) if dtype == 0 else (False,)):
                        yield {**geometry, "dtype": dtype, "offset": offset,
                               "backing": backing, "requires_grad": requires}


def nonempty_cases():
    geometries = (
        ("scalar", (), (), 3),
        ("vector-offset", (3,), (1,), 1),
        ("vector-gap", (2,), (2,), 1),
        ("vector-repeat", (4,), (0,), 2),
        ("matrix-transpose", (2, 3), (1, 2), 0),
        ("matrix-overlap", (2, 3), (1, 1), 1),
        ("rank3", (2, 1, 3), (3, 0, 1), 1),
        ("rank4", (2, 1, 2, 2), (4, 99, 1, 2), 0),
    )
    for dtype in (0, 4):
        for label, shape, strides, offset in geometries:
            for requires in ((False, True) if dtype == 0 else (False,)):
                yield {"name": label, "dtype": dtype, "shape": shape, "strides": strides,
                       "offset": offset, "backing": 12, "requires_grad": requires}


def invalid_cases():
    for dtype in (0, 4):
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


def tagged_offset_cases():
    for offset in (1 << 61, (1 << 61) + 1, (1 << 63) - 1):
        for requires in (False, True):
            yield {"name": "beyond-ordinary-byte-offset", "dtype": 0, "shape": (0, 3),
                   "strides": (0, 1 << 40), "offset": offset, "backing": 4,
                   "requires_grad": requires}
