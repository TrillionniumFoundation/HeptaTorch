"""Literal inputs only; original opcode207 cases remain an immutable prefix."""
import copy
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("geometry209_original_inputs", HERE / "base_cases.py")
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
DTYPES, WIDTH, PATTERNS = base.DTYPES, base.WIDTH, base.PATTERNS
contiguous, raw, geometry, recipe, incoming = base.contiguous, base.raw, base.geometry, base.recipe, base.incoming
TOTAL, SUPPORTED, DEFERRED, EXHAUSTIVE_WORDS = 2860, 2836, 24, 262144
NEWLY_ADMITTED = {
    "deferred-input-transpose", "deferred-before-visible-input",
    "deferred-after-visible-input", "deferred-singleton-base-stride",
}


def geometries():
    return [
        geometry("transpose-input-flat-view", [2, 3], [6], [1], base_strides=[1, 2], storage=8),
        geometry("transpose-input-rectangular-view", [2, 3], [3, 2], [2, 1], base_strides=[1, 2], storage=8),
        geometry("gapped-input-dense-view", [2, 3], [12], [1], base_strides=[7, 2], storage=16),
        geometry("both-gapped-offset-view", [4], [3], [3], base_strides=[2], base_offset=2, view_offset=1, storage=12),
        geometry("view-entirely-before-input", [3], [3], [1], base_strides=[2], base_offset=5, view_offset=0, storage=12),
        geometry("view-entirely-after-input", [4], [3], [1], view_offset=7, storage=12),
        geometry("large-gap-input", [2, 2], [4], [5], base_strides=[17, 3], view_offset=1, storage=25),
        geometry("large-gap-view", [4, 3], [2, 2], [11, 2], base_strides=[1, 5], view_offset=1, storage=17),
        geometry("singleton-input-noncanonical", [2, 1, 3], [6], [1], base_strides=[3, 999, 1], storage=8),
        geometry("singleton-input-to-scalar", [1, 1], [], [], base_strides=[99, 0], base_offset=1, storage=3),
        geometry("rank64-gapped-input", [1] * 63 + [4], [4], [2],
                 base_strides=[0, (1 << 63) - 1] * 31 + [0, 2], base_offset=1, storage=10),
        geometry("rank64-input-axis-transfer", [2] + [1] * 63, [1] * 63 + [2], [0] * 63 + [3],
                 base_strides=[3] + [0] * 63, base_offset=2, storage=8),
        geometry("retained-transpose-gapped-input", [2, 3], [3, 2], [2, 7],
                 base_strides=[7, 2], axes=[1, 0], storage=15),
        geometry("retained-permutation-gapped-input", [2, 2, 3], [3, 2, 2], [3, 1, 12],
                 base_strides=[1, 12, 3], axes=[2, 0, 1], base_offset=1, storage=23),
        geometry("empty-noncanonical-input-overlap-view", [0, 3], [2, 2], [1, 1],
                 base_strides=[55, 2], base_offset=99, view_offset=0, storage=8),
        geometry("overlap-input-empty-view", [2, 2], [0, 2], [0, 1],
                 base_strides=[1, 1], view_offset=99, storage=6),
        geometry("empty-noncanonical-input-and-view", [0, 1, 2], [0, 3], [0, 0],
                 base_strides=[55, 99, 2], base_offset=99, view_offset=123, storage=0),
        geometry("empty-input-expanded-view", [0], [3, 2], [0, 1], base_strides=[0], storage=5),
        geometry("scalar-input-partial-domain-view", [], [2, 2], [3, 1],
                 base_offset=3, view_offset=0, storage=8),
        geometry("gapped-input-scalar-view", [2, 2], [], [], base_strides=[7, 2],
                 base_offset=1, view_offset=3, storage=12),
        geometry("interleaved-domains-disjoint", [3], [2], [4], base_strides=[3],
                 base_offset=1, view_offset=2, storage=10),
        geometry("interleaved-domains-partial", [4], [3], [3], base_strides=[2], storage=9),
        geometry("offset-transposed-input-boundary-view", [2, 3], [2, 2], [3, 1],
                 base_strides=[1, 2], base_offset=4, view_offset=3, storage=12),
        geometry("singleton-view-noncanonical-input", [3, 2], [1, 3, 1, 2],
                 [(1 << 63) - 1, 1, 0, 5], base_strides=[1, 5], base_offset=2, storage=12),
    ]


def deferred_geometries():
    return [
        geometry("deferred-overlapping-input", [3, 2], [2], [1], base_strides=[1, 1],
                 storage=7, supported=False, deferred_reason="input storage multiplicity requires typed division"),
        geometry("deferred-expanded-input", [3, 2], [2], [1], base_strides=[0, 1],
                 storage=5, supported=False, deferred_reason="expanded input requires multiplicity division"),
        geometry("deferred-conservative-input-hole", [3, 2], [2], [1], base_strides=[2, 3],
                 storage=10, supported=False, deferred_reason="input conservative maybe-overlap path remains deferred"),
    ]


def records():
    for original in base.records():
        value = copy.deepcopy(original)
        if value["label"] in NEWLY_ADMITTED:
            value.update(native_supported=True, deferred_reason=None)
        yield value
    for dtype in DTYPES:
        for geom in geometries():
            for layout in ("contiguous", "gapped", "fortran", "expanded"):
                for pattern in ("special0", "special1", "special2", "random"):
                    yield recipe(dtype, geom, layout, pattern)
    for dtype in (5, 6):
        bits = raw(dtype, 65536, "all16").hex()
        yield {
            "dtype": dtype, "label": "all-65536-half-words-transposed-input",
            "incoming_layout": "contiguous", "pattern": "all16", "native_supported": True,
            "deferred_reason": None,
            "base": dict(shape=[256, 256], strides=[1, 256], offset=0,
                         storage_elements=65536, physical_hex=bits),
            "view": dict(shape=[256, 256], strides=[256, 1], offset=0,
                         retained_permutation=[1, 0]),
            "grad": dict(shape=[256, 256], strides=[256, 1], offset=0,
                         storage_elements=65536, physical_hex=bits),
        }
    for dtype in DTYPES:
        for geom in deferred_geometries():
            yield recipe(dtype, geom, "contiguous", "special2")
