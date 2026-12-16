"""Fixed raw CPU conversion inputs; actual Torch supplies every expected result."""
import importlib.util
import itertools
import math
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("to_copy_physical_geometry", HERE.parent / "rankn_join/cases.py")
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
DTYPES, WIDTHS = base.DTYPES, base.WIDTHS
source, channels_source = base.source, base.channels_source
snapshot, geometry, digest = base.snapshot, base.geometry, base.digest


def with_words(recipe, words):
    words = list(words)
    recipe = dict(recipe)
    recipe["physical_hex"] = b"".join(words[index % len(words)].to_bytes(recipe["width"], "little")
                                     for index in range(recipe["storage_elements"])).hex()
    return recipe


def partial(dtype, shape, permuted=False):
    assert len(shape) == 2
    recipe = source(dtype, shape)
    recipe["strides"] = [1, shape[0] + 3] if permuted else [shape[1] + 3, 1]
    recipe["offset"] = 2
    recipe["storage_elements"] = 3 + sum((size - 1) * stride for size, stride in zip(shape, recipe["strides"]))
    recipe["layout"] = "partial-permuted" if permuted else "partial-row"
    return with_words(recipe, base.WORDS[dtype])


def boundary_words(dtype):
    words = list(base.WORDS[dtype])
    if dtype == 1:
        return list(range(256))
    if dtype == 2:
        for center in (0, 1, (1 << 10), (1 << 11), (1 << 16), (1 << 24), (1 << 53), (1 << 63) - 1):
            for delta in (-2, -1, 0, 1, 2):
                for sign in (-1, 1):
                    words.append((sign * (center + delta)) & ((1 << 64) - 1))
        return list(dict.fromkeys(words))
    if dtype in (5, 6):
        for center in (1, 0x3ff, 0x400, 0x3c00, 0x3f80, 0x7bff, 0x7c00, 0x7f80, 0x7fc0, 0x7fff):
            for delta in range(-2, 3):
                for sign in (0, 0x8000):
                    words.append(((center + delta) & 0x7fff) | sign)
        return list(dict.fromkeys(words))
    bits, format_name = (32, "f") if dtype == 0 else (64, "d")
    sign = 1 << (bits - 1)
    for value in (0.0, 0.5, 1.0, 1.5, 2.5, 65504., 65520., 2. ** -24, 2. ** -14,
                  2. ** -126, 2. ** 24, 2. ** 53, 2. ** 63, 2. ** 64, 3.4028234663852886e38):
        center = int.from_bytes(struct.pack("<" + format_name, value), "little")
        for delta in range(-3, 4):
            magnitude = max(0, center + delta) & (sign - 1)
            words.extend((magnitude, magnitude | sign))
    if dtype == 0:
        words += [0x7f800001, 0xff800001, 0x7fffffff, 0xffffffff, 0x7fc34000, 0xffc34000]
    else:
        words += [0x7ff0000000000001, 0xfff0000000000001, 0x7fffffffffffffff, 0xffffffffffffffff,
                  0x7ff8123456789abc, 0xfff8123456789abc]
    return list(dict.fromkeys(words))


def cases():
    rows = []

    def add(name, recipe, target, memory_format, group):
        rows.append(dict(id=name, tensors=[recipe], target=target, memory_format=memory_format, group=group))

    for source_dtype, target in itertools.product(DTYPES, repeat=2):
        tag = f"d{source_dtype}-d{target}"
        for mode in (0, 1):
            for layout in ("dense", "gapped", "permuted", "zero", "overlap"):
                add(f"pair-{tag}-{layout}-m{mode}", source(source_dtype, [2, 9], layout, 2), target, mode,
                    "all-36-pairs-both-formats-layout")
            add(f"scalar-{tag}-m{mode}", source(source_dtype, [], phase=8), target, mode, "all-36-scalar")
            add(f"rank64-{tag}-m{mode}", source(source_dtype, [2] + [1] * 62 + [3], "permuted", 3),
                target, mode, "all-36-rank64")
            for shape in ([0], [2, 0, 3], [0] * 64):
                add(f"empty-{tag}-r{len(shape)}-m{mode}", source(source_dtype, shape, "gapped"), target, mode,
                    "all-36-empty")
            for shape in ([2, 3, 2, 3], [2, 3, 2, 2, 3]):
                add(f"channels-{tag}-r{len(shape)}-m{mode}", channels_source(source_dtype, shape, phase=6),
                    target, mode, "all-36-channels-last")
            words = boundary_words(source_dtype)
            add(f"boundaries-{tag}-m{mode}", with_words(source(source_dtype, [len(words)]), words),
                target, mode, "fractional-rounding-overflow-nonfinite-boundaries")

    types = list(DTYPES)
    for rank in range(65):
        shape = [1] * rank
        if rank:
            shape[-1] = 3
        if rank > 1:
            shape[0] = 2
        for mode in (0, 1):
            dtype = types[rank % len(types)]
            target = types[(rank + 3) % len(types)]
            add(f"every-rank{rank:02d}-m{mode}", source(dtype, shape, "gapped", 5), target, mode,
                "every-rank-including-scalar")
    for dtype in DTYPES:
        for rank in (1, 5, 32, 64):
            for mode in (0, 1):
                add(f"singleton-d{dtype}-r{rank}-m{mode}", source(dtype, [1] * rank, "singleton-max-stride"),
                    types[(types.index(dtype) + 1) % len(types)], mode, "singleton-extreme-strides")

    for dtype, target, word in ((5, 0, 0xfe21), (0, 6, 0xffc34000), (5, 6, 0xfe21),
                                (4, 2, 0x7ff0000000000001), (4, 6, 0x7ff0000000000001)):
        for length in (1, 7, 8, 9, 15, 16, 17, 31, 32, 33):
            for layout in ("dense", "gapped", "zero", "permuted", "partial-row", "partial-permuted"):
                recipe = (partial(dtype, [2, length], layout == "partial-permuted") if layout.startswith("partial")
                          else source(dtype, [2, length] if layout == "permuted" else [length], layout))
                for mode in (0, 1):
                    add(f"tail-d{dtype}-d{target}-n{length}-{layout}-m{mode}", with_words(recipe, [word]),
                        target, mode, "layout-vector-prefix-scalar-tail")

    for dtype in (5, 6):
        for target in DTYPES:
            for mode in (0, 1):
                add(f"exhaustive-d{dtype}-d{target}-m{mode}",
                    with_words(source(dtype, [65536]), range(65536)), target, mode, "every-16-bit-input-word")
    assert len({row["id"] for row in rows}) == len(rows)
    assert all(len(row["tensors"]) == 1 and len(row["tensors"][0]["shape"]) <= 64 for row in rows)
    return rows
