"""Input-only overlap-VJP recipes; reference outputs are collected from real Torch."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("overlap208_base_inputs", Path(__file__).with_name("base_cases.py"))
base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(base)
DTYPES, WIDTH, PATTERNS = base.DTYPES, base.WIDTH, base.PATTERNS
contiguous, raw, geometry, recipe = base.contiguous, base.raw, base.geometry, base.recipe


def geometries():
    overlap = [
        geometry("overlap-diagonal", [6], [3, 2], [1, 1]),
        geometry("overlap-unfold", [8], [4, 3], [1, 1]),
        geometry("overlap-triple", [6], [2, 2, 2], [1, 1, 1]),
        geometry("overlap-rank5", [2, 1, 2, 1, 2], [2, 1, 2, 1, 2], [1, 0, 1, 999, 1]),
        geometry("overlap-rank64", [1] * 63 + [6], [1] * 62 + [2, 3],
                 [0, (1 << 63) - 1] * 31 + [1, 1], base_offset=1),
        geometry("overlap-transposed", [8], [2, 3, 2], [1, 2, 1]),
        geometry("overlap-offset", [9], [2, 3], [2, 1], base_offset=3, view_offset=4),
        geometry("overlap-many-collisions", [64], [32, 32], [1, 1]),
        geometry("overlap-long-sums", [36], [3, 33], [1, 1]),
        geometry("overlap-equal-gapped-strides", [8], [3, 2], [2, 2]),
        geometry("overlap-singletons", [6], [1, 3, 1, 2], [0, 1, 999, 1]),
    ]
    holes = [
        geometry("conservative-hole", [8], [3, 2], [2, 3]),
        geometry("conservative-hole-permuted", [8], [2, 3], [3, 2]),
    ]
    originals = {g["label"]: g for g in base.geometries()}
    copy = [originals[name] for name in (
        "scalar-offset", "retained-transpose", "original-hold-rank5-geometry",
        "rank64-singleton-strides", "empty-view-offset", "empty-base-and-view",
        "empty-base-nonempty-view")]
    return [("positive_stride_overlap", g) for g in overlap] + [
        ("conservative_hole", g) for g in holes] + [("copy_branch", g) for g in copy]


def records():
    for dtype in DTYPES:
        for category, geom in geometries():
            for layout in ("contiguous", "gapped", "fortran", "expanded"):
                for pattern in ("special0", "special1", "special2", "random"):
                    row = recipe(dtype, geom, layout, pattern)
                    row.update(category=category, original207_refusal=False)
                    yield row
    for dtype in DTYPES:
        geom = geometry("boundary-word-pair", [3], [2, 2], [1, 1])
        for left in PATTERNS[dtype]:
            for right in PATTERNS[dtype]:
                row = recipe(dtype, geom, "contiguous", "special0")
                words = (0, left, right, 0)
                row["grad"] = dict(shape=[2, 2], strides=[2, 1], offset=0,
                    storage_elements=4,
                    physical_hex=b"".join(v.to_bytes(WIDTH[dtype], "little") for v in words).hex())
                row.update(pattern="ordered-boundary-pair", pair=[left, right],
                           category="positive_stride_overlap", original207_refusal=False)
                yield row
    for dtype in (5, 6):
        geom = geometry("all-65536-reduced-words-overlap", [512], [256, 256], [1, 1])
        row = recipe(dtype, geom, "contiguous", "special0")
        row["grad"] = dict(shape=[256, 256], strides=[256, 1], offset=0,
                           storage_elements=65536, physical_hex=raw(dtype, 65536, "all16").hex())
        row.update(pattern="all16", category="positive_stride_overlap", original207_refusal=False)
        yield row
    for dtype in DTYPES:
        for geom in base.deferred_geometries():
            row = recipe(dtype, geom, "contiguous", "special2")
            now_supported = geom["label"] in ("deferred-overlap", "deferred-conservative-hole")
            row.update(native_supported=now_supported,
                       deferred_reason=None if now_supported else row["deferred_reason"],
                       category="original207_successor" if now_supported else "declared_deferred",
                       original207_refusal=now_supported)
            yield row
