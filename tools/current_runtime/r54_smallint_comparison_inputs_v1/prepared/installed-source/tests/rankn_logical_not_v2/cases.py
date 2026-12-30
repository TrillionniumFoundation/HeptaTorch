"""Fixed unary inputs; only the actual pinned Torch process supplies expected results."""
import copy
import hashlib
import importlib.util
import itertools
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "rankn_mixed_compare_v1/cases.py"
ORIGINAL_SHA256 = "d224939d842bc5e66ce67d7ea02a1012f5b24bba5f3311e423bf2ef8626c4d33"
if hashlib.sha256(ORIGINAL.read_bytes()).hexdigest() != ORIGINAL_SHA256:
    raise ValueError("complete original gradient fixture producer")
spec = importlib.util.spec_from_file_location("logical_not_gradient_fixture_parent", ORIGINAL)
parent = importlib.util.module_from_spec(spec)
spec.loader.exec_module(parent)
DTYPES, WIDTHS = parent.DTYPES, parent.WIDTHS
snapshot, digest = parent.snapshot, parent.digest
source, custom = parent.source, parent.custom
ACTIONS = {1: "logical_not"}
WORDS = {
    0: [0, 0x80000000, 1, 0x80000001, 0x007fffff, 0x00800000, 0x3f800000, 0xbf800000,
        0x7f7fffff, 0xff7fffff, 0x7f800000, 0xff800000, 0x7f800001, 0xff800001,
        0x7fc00000, 0xffc00000, 0x7fffffff, 0xffffffff],
    1: list(range(256)),
    2: [0, 1, (1 << 64) - 1, (1 << 63) - 1, 1 << 63, (1 << 53) - 1, 1 << 53, (1 << 53) + 1],
    4: [0, 0x8000000000000000, 1, 0x8000000000000001, 0x000fffffffffffff, 0x0010000000000000,
        0x3ff0000000000000, 0xbff0000000000000, 0x7fefffffffffffff, 0xffefffffffffffff,
        0x7ff0000000000000, 0xfff0000000000000, 0x7ff0000000000001, 0xfff0000000000001,
        0x7ff8000000000000, 0xfff8000000000000, 0x7fffffffffffffff, 0xffffffffffffffff],
    5: [0, 0x8000, 1, 0x8001, 0x03ff, 0x0400, 0x3c00, 0xbc00, 0x7bff, 0xfbff,
        0x7c00, 0xfc00, 0x7c01, 0xfc01, 0x7e00, 0xfe00, 0x7fff, 0xffff],
    6: [0, 0x8000, 1, 0x8001, 0x007f, 0x0080, 0x3f80, 0xbf80, 0x7f7f, 0xff7f,
        0x7f80, 0xff80, 0x7f81, 0xff81, 0x7fc0, 0xffc0, 0x7fff, 0xffff],
}
LENGTHS = (0, 1, 2, 3, 7, 8, 9, 15, 16, 17, 31, 32, 33, 63, 64, 65, 127, 128, 129, 255, 256, 257)
GEOMETRIES = (
    ("transpose", [3, 5], [1, 3], 2),
    ("gapped-inner", [2, 33], [71, 2], 3),
    ("gapped-outer", [2, 33], [37, 1], 3),
    ("channels-last", [2, 3, 4, 5], [60, 1, 15, 3], 0),
    ("dense-permuted-singletons", [2, 1, 3, 1, 5], [15, 500, 1, 900, 3], 2),
    ("gapped-rank5", [2, 1, 3, 1, 5], [80, 100, 1, 2, 4], 2),
    ("broadcast-outer", [3, 17], [0, 1], 2),
    ("broadcast-inner", [17, 3], [1, 0], 2),
    ("overlapping", [3, 4], [1, 1], 2),
    ("empty-strange", [2, 0, 3, 1, 1], [50, 7, 1, 8, 19], 0),
    ("rank64", [1] * 63 + [33], [1] * 64, 2),
)


def make(dtype, shape, strides, offset=0, words=None):
    width, values = WIDTHS[dtype], WORDS[dtype] if words is None else words
    length = max(1, offset + 1 + sum((n - 1) * stride for n, stride in zip(shape, strides))) if math.prod(shape) else max(1, offset)
    raw = bytearray(b"".join(int(values[index % len(values)]).to_bytes(width, "little") for index in range(length)))
    if math.prod(shape):
        for index, coordinate in enumerate(itertools.product(*(range(n) for n in shape))):
            at = width * (offset + sum(value * stride for value, stride in zip(coordinate, strides)))
            raw[at:at + width] = int(values[index % len(values)]).to_bytes(width, "little")
    return dict(dtype=dtype, width=width, shape=list(shape), strides=list(strides), offset=offset,
                storage_elements=length, physical_hex=bytes(raw).hex(), layout="unary-fixed")


def cases():
    rows = []

    def add(name, group, recipe):
        # The complete inherited owner harness accepts two slots. Both refer to
        # the single public input; the unary wire contains exactly one handle.
        rows.append(dict(id=name, group=group, tensors=[recipe, copy.deepcopy(recipe)], same_input=True, actions=[1]))

    for dtype in DTYPES:
        for length in LENGTHS:
            for stride in (1, 2):
                add(f"d{dtype}-length{length}-stride{stride}", "unary-vector-tail-and-stride", make(dtype, [length], [stride], 2))
        for name, shape, strides, offset in GEOMETRIES:
            add(f"d{dtype}-{name}", "unary-layouts-rank0-through64", make(dtype, shape, strides, offset))
        scalar_words = WORDS[dtype] if dtype == 1 else WORDS[dtype][:4] + WORDS[dtype][-6:]
        for number, word in enumerate(scalar_words):
            add(f"d{dtype}-scalar{number}-word{word}", "all256-Bool-scalars" if dtype == 1 else "unary-nonfinite-scalar-boundaries",
                make(dtype, [], [], words=[word]))
    for dtype in (5, 6):
        add(f"d{dtype}-all65536-words", "every16bit-pattern", make(dtype, [65536], [1], words=list(range(65536))))
    assert len(rows) == 638
    gradients = [row for row in parent.cases() if "gradient" in row]
    assert len(gradients) == 93
    original = copy.deepcopy(gradients)
    for row in gradients:
        row["actions"] = [1]
    restored = copy.deepcopy(gradients)
    for row, old in zip(restored, original):
        row["actions"] = old["actions"]
    assert restored == original
    rows.extend(gradients)
    assert len(rows) == len({row["id"] for row in rows}) == 731
    assert sum(len(row["actions"]) for row in rows) == 731
    return rows
