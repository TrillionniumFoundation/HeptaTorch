"""Fixed physical inputs; actual pinned Torch supplies all output bytes."""
import importlib.util
import itertools
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("minmax_conversion_inputs", HERE.parent / "rankn_to_copy_v1/cases.py")
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
DTYPES, WIDTHS = base.DTYPES, base.WIDTHS
source, channels_source = base.source, base.channels_source
geometry, digest, with_words = base.geometry, base.digest, base.with_words
ACTIONS = {1: "minimum", 2: "maximum"}


def snapshot(recipe):
    return dict(base.snapshot(recipe), version=0, is_view=False)


def logical_words(recipe, words):
    recipe, words = dict(recipe), list(words)
    raw, width = bytearray.fromhex(recipe["physical_hex"]), recipe["width"]
    coordinates = itertools.product(*(range(size) for size in recipe["shape"]))
    for index, coordinate in enumerate(coordinates):
        at = width * (recipe["offset"] + sum(value * stride for value, stride in zip(coordinate, recipe["strides"])))
        raw[at:at + width] = words[index % len(words)].to_bytes(width, "little")
    recipe["physical_hex"] = raw.hex()
    return recipe


def custom(dtype, shape, strides, *, words=None, phase=0, offset=2, label="custom"):
    shape, strides = list(shape), list(strides)
    count = offset + 1 + sum((size - 1) * stride for size, stride in zip(shape, strides)) if math.prod(shape) else 3
    if not math.prod(shape):
        offset = 7
    pool = list(base.base.WORDS[dtype] if words is None else words)
    raw = b"".join(pool[(index + phase) % len(pool)].to_bytes(WIDTHS[dtype], "little") for index in range(count))
    return dict(dtype=dtype, width=WIDTHS[dtype], shape=shape, strides=strides, offset=offset,
                storage_elements=count, physical_hex=raw.hex(), layout=label)


def cases():
    rows = []

    def add(name, left, right, group, **options):
        rows.append(dict(id=name, tensors=[left, right], actions=[1, 2], group=group, **options))

    for dtype in DTYPES:
        for rank in range(65):
            shape = [1] * rank
            if rank:
                shape[-1] = 3
            if rank > 1:
                shape[0] = 2
            add(f"rank-d{dtype}-r{rank:02d}", source(dtype, shape, "permuted", 2),
                source(dtype, shape, "gapped", 5), "every-dtype-every-rank")
    for left_dtype, right_dtype in itertools.product(DTYPES, repeat=2):
        tag = f"d{left_dtype}-d{right_dtype}"
        for left_scalar, right_scalar in itertools.product((False, True), repeat=2):
            add(f"promotion-{tag}-scalar{int(left_scalar)}{int(right_scalar)}",
                source(left_dtype, [] if left_scalar else [33], phase=6),
                source(right_dtype, [] if right_scalar else [33], phase=1), "all-36-rank0-categories")
        add(f"mixed-{tag}-left-stride2", custom(left_dtype, [2, 33], [70, 2]),
            source(right_dtype, [2, 33], phase=5), "all-36-left-stride2")
        add(f"mixed-{tag}-right-gapped", source(left_dtype, [2, 33], phase=5),
            custom(right_dtype, [2, 33], [38, 1]), "all-36-right-gapped")
        words = base.boundary_words(left_dtype)
        add(f"boundaries-{tag}", with_words(source(left_dtype, [len(words)]), words),
            source(right_dtype, [len(words)], phase=3), "all-36-conversion-boundaries")

    floating = {
        0: (16, 0x80000000, 0x3f800000, [0x7fc12345, 0xffc12345, 0x7f800001, 0xff800001]),
        4: (8, 1 << 63, 0x3ff0000000000000, [0x7ff8123456789abc, 0xfff8123456789abc, 0x7ff0000000000001, 0xfff0000000000001]),
        5: (32, 0x8000, 0x3c00, [0x7e21, 0xfe21, 0x7c01, 0xfc01]),
        6: (32, 0x8000, 0x3f80, [0x7fc1, 0xffc1, 0x7f81, 0xff81]),
    }
    for dtype, (chunk, sign, one, nans) in floating.items():
        for length in (1, chunk - 1, chunk, chunk + 1, 2 * chunk + 1):
            for label, left, right in [("positive-negative-zero", [0], [sign]),
                                       ("negative-positive-zero", [sign], [0]),
                                       ("left-nan", nans, [one]), ("right-nan", [one], nans),
                                       ("both-nan", nans, list(reversed(nans)))]:
                add(f"bits-d{dtype}-n{length}-{label}", with_words(source(dtype, [length]), left),
                    with_words(source(dtype, [length]), right), "signed-zero-nan-vector-prefix-tail")

    geometries = [
        ("left-stride2", [66], [2], [66], [1]),
        ("right-stride2", [66], [1], [66], [2]),
        ("left-gapped", [2, 33], [38, 1], [2, 33], [33, 1]),
        ("right-gapped", [2, 33], [33, 1], [2, 33], [38, 1]),
        ("transposed-gapped", [33, 2], [1, 38], [33, 2], [2, 1]),
        ("different-orders", [2, 33], [38, 1], [2, 33], [1, 2]),
        ("left-scalar-stride2", [], [], [2, 33], [70, 2]),
        ("right-scalar-stride2", [2, 33], [70, 2], [], []),
        ("left-scalar-contiguous", [], [], [66], [1]),
        ("right-scalar-contiguous", [66], [1], [], []),
        ("both-zero-stride", [2, 33], [0, 0], [2, 33], [0, 0]),
        ("row-broadcast", [2, 33], [33, 1], [2, 1], [1, 1]),
    ]
    for left_dtype, right_dtype in [(5, 0), (0, 4), (6, 0), (4, 0), (0, 5), (5, 6)]:
        for label, ls, lt, rs, rt in geometries:
            for pattern in ("nan", "zero"):
                left_words = floating[left_dtype][3] if pattern == "nan" else [0]
                right_words = [floating[right_dtype][2]] if pattern == "nan" else [floating[right_dtype][1]]
                add(f"mixed-geometry-d{left_dtype}-d{right_dtype}-{label}-{pattern}",
                    custom(left_dtype, ls, lt, words=left_words), custom(right_dtype, rs, rt, words=right_words),
                    "conversion-before-iterator-geometry")

    for dtype in DTYPES:
        for shape in ([2, 3, 2, 3], [2, 3, 2, 2, 3]):
            for gap in (1, 3):
                add(f"channels-d{dtype}-r{len(shape)}-gap{gap}", channels_source(dtype, shape, gap=gap, phase=1),
                    channels_source(dtype, shape, gap=gap, phase=4), "channels-last-and-channels-last-3d")
        for index, (left_shape, right_shape) in enumerate([
            ([0], [1]), ([2, 0, 3], [1, 0, 1]), ([0] * 64, [1] * 64), ([2, 0, 3], []),
        ]):
            add(f"empty-d{dtype}-n{index}", source(dtype, left_shape, "gapped"),
                source(dtype, right_shape, "permuted", 2), "empty-broadcast-identities")
        for rank in (1, 5, 32, 64):
            add(f"singleton-d{dtype}-r{rank}", source(dtype, [1] * rank, "singleton-max-stride"),
                source(dtype, [1] * rank, "singleton-max-stride", 1), "singleton-extreme-strides")
            shape = [1] * rank
            shape[-1] = 33
            recipe = source(dtype, shape, "gapped", 2)
            add(f"same-input-d{dtype}-r{rank}", recipe, recipe, "same-public-input-twice", same_input=True)
        for rank in (2, 5, 32, 64):
            shape = [1] * rank
            shape[0], shape[-1] = 2, 3
            add(f"retained-d{dtype}-r{rank}", source(dtype, shape, "gapped", 1),
                source(dtype, shape, "permuted", 3), "retained-transposed-input-roots", views=[[0, rank - 1], [0, rank - 1]])

    for other in (0, 1, 2, 255):
        for layout, shape, strides in [("dense", [256], [1]), ("stride2", [256], [2]), ("gapped", [16, 16], [19, 1])]:
            add(f"bool-raw-{layout}-right{other}", logical_words(custom(1, shape, strides, words=[17], offset=0), range(256)),
                custom(1, shape, strides, words=[other], offset=0), "all-noncanonical-bool-bytes")
    for dtype in (5, 6):
        for pattern, right_words in [("zero", [0]), ("reverse", range(65535, -1, -1))]:
            add(f"exhaustive-d{dtype}-{pattern}", with_words(source(dtype, [65536]), range(65536)),
                with_words(source(dtype, [65536]), right_words), "every-16-bit-input-word")
    for dtype in (0, 4):
        width = WIDTHS[dtype]
        mask = (1 << (8 * width)) - 1
        words, state = [], 0x5a17e4d3
        for _ in range(2048):
            state = (state * 6364136223846793005 + 1442695040888963407) & ((1 << 64) - 1)
            words.append(state & mask)
        add(f"raw-sample-d{dtype}", with_words(source(dtype, [2048]), words),
            with_words(source(dtype, [2048]), list(reversed(words))), "deterministic-wide-raw-bit-inputs")
    for index, (left_shape, right_shape) in enumerate([
        ([2, 3], [4, 3]), ([0, 3], [2, 3]), ([2, 1, 3], [4, 2]),
        ([1] * 63 + [2], [1] * 63 + [3]), ([2], [0]),
    ]):
        add(f"incompatible-{index}", source(5, left_shape), source(6, right_shape), "broadcast-refusals")
    assert len({row["id"] for row in rows}) == len(rows)
    assert all(len(recipe["shape"]) <= 64 for row in rows for recipe in row["tensors"])
    return rows
