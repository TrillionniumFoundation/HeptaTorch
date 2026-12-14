"""Input-only recipes for an explicit materialized as_strided VJP component."""
import math
import random

DTYPES = (0, 4, 5, 6)
WIDTH = {0: 4, 4: 8, 5: 2, 6: 2}
PATTERNS = {
    0: (0, 0x80000000, 0x3F800000, 0xBF800000, 1, 0x7FFFFF, 0x800000,
        0x7F800000, 0xFF800000, 0x7F800001, 0x7FC12345, 0xFFC54321,
        0x7FFFFFFF, 0xFFFFFFFF, 0x3F000001, 0xBF000001),
    4: (0, 1 << 63, 0x3FF0000000000000, 0xBFF0000000000000, 1,
        0xFFFFFFFFFFFFF, 0x10000000000000, 0x7FF0000000000000,
        0xFFF0000000000000, 0x7FF0000000000001, 0x7FF8123456789ABC,
        0xFFF8ABCDEF012345, 0x7FFFFFFFFFFFFFFF, 0xFFFFFFFFFFFFFFFF,
        0x3FE0000000000001, 0xBFE0000000000001),
    5: (0, 0x8000, 0x3C00, 0xBC00, 1, 0x3FF, 0x400, 0x7C00,
        0xFC00, 0x7C01, 0x7E55, 0xFEA5, 0x7FFF, 0xFFFF, 0x3801, 0xB801),
    6: (0, 0x8000, 0x3F80, 0xBF80, 1, 0x7F, 0x80, 0x7F80,
        0xFF80, 0x7F81, 0x7FC5, 0xFFC9, 0x7FFF, 0xFFFF, 0x3F01, 0xBF01),
}


def contiguous(shape):
    result = [0] * len(shape)
    stride = 1
    for axis in reversed(range(len(shape))):
        result[axis] = stride
        stride *= max(shape[axis], 1)
    return result


def raw(dtype, count, pattern):
    width = WIDTH[dtype]
    if pattern == "all16":
        if width != 2 or count != 65536:
            raise ValueError("complete uint16 input space only")
        words = range(65536)
    elif pattern == "random":
        rng = random.Random(2071916 + dtype * 100 + count)
        words = [rng.getrandbits(8 * width) for _ in range(count)]
    else:
        shift = 4 * int(pattern[-1])
        values = PATTERNS[dtype]
        words = [values[(index + shift) % len(values)] for index in range(count)]
    return b"".join(word.to_bytes(width, "little") for word in words)


def geometry(label, base_shape, view_shape, view_strides, *, base_offset=0,
             view_offset=None, storage=None, base_strides=None, axes=None,
             supported=True, deferred_reason=None):
    base_shape = list(base_shape)
    if storage is None:
        storage = base_offset + math.prod(base_shape) + 2
    return dict(
        label=label, base_shape=base_shape,
        base_strides=contiguous(base_shape) if base_strides is None else list(base_strides),
        base_offset=base_offset, storage_elements=storage,
        view_shape=list(view_shape), view_strides=list(view_strides),
        view_offset=base_offset if view_offset is None else view_offset,
        retained_permutation=axes, native_supported=supported, deferred_reason=deferred_reason,
    )


def geometries():
    original = [2, 1, 2, 1, 2]
    return [
        geometry("scalar-offset", [], [], [], base_offset=2, storage=5),
        geometry("scalar-from-vector", [1], [], [], storage=3),
        geometry("gapped", [12], [2, 3], [4, 1], view_offset=1),
        geometry("offset-sliced", [3, 4], [2, 2], [4, 2], base_offset=2, view_offset=3),
        geometry("retained-transpose", [2, 3], [3, 2], [1, 3], axes=[1, 0]),
        geometry("retained-permute", [2, 3, 4], [4, 2, 3], [1, 12, 4],
                 base_offset=1, axes=[2, 0, 1]),
        geometry("original-hold-rank5-geometry", original, original, contiguous(original),
                 storage=10),
        geometry("rank64-singleton-strides", [1] * 63 + [4], [1] * 63 + [4],
                 [0, (1 << 63) - 1] * 31 + [0, 1], base_offset=1),
        geometry("rank64-axis-transfer", [2] + [1] * 63, [1] * 63 + [2],
                 [1] * 64, base_offset=3),
        geometry("singleton64-to-scalar", [1] * 64, [], [], base_offset=1, storage=3),
        geometry("singleton-output-strides", [2, 3], [1, 2, 1, 3], [999, 3, 999, 1]),
        geometry("empty-view-offset", [2, 3], [0, 3], [3, 1], view_offset=99),
        geometry("empty-base-and-view", [0, 3], [0, 3], [3, 1],
                 base_offset=99, view_offset=123, storage=0),
        geometry("empty-base-nonempty-view", [0], [2], [2],
                 base_offset=1, view_offset=0, storage=6),
        geometry("offset-stride-three", [8], [2], [3], base_offset=2, view_offset=4),
        geometry("three-dimensional-base", [2, 2, 2], [2, 2], [4, 1], view_offset=1),
        geometry("flattened-output", [1, 2, 1, 3], [6], [1]),
        geometry("rectangular-hole", [3, 5], [2, 3], [5, 1], view_offset=1),
        geometry("even-columns", [8], [4], [2]),
        geometry("identity-two-dimensional", [2, 3], [2, 3], [3, 1]),
    ]


def deferred_geometries():
    return [
        geometry("deferred-overlap", [6], [3, 2], [1, 1], supported=False,
                 deferred_reason="output overlap requires typed index_add"),
        geometry("deferred-expansion", [6], [3, 2], [0, 2], supported=False,
                 deferred_reason="expanded dimensions require actual typed reduction order"),
        geometry("deferred-conservative-hole", [8], [3, 2], [2, 3], supported=False,
                 deferred_reason="unique addresses still enter upstream maybe-overlap branch"),
        geometry("deferred-input-transpose", [2, 3], [2, 3], [1, 2],
                 base_strides=[1, 2], supported=False,
                 deferred_reason="input is not canonical C"),
        geometry("deferred-before-visible-input", [4], [2], [1],
                 base_offset=2, view_offset=1, storage=10, supported=False,
                 deferred_reason="view starts before the visible input interval"),
        geometry("deferred-after-visible-input", [4], [2], [1],
                 base_offset=2, view_offset=5, storage=10, supported=False,
                 deferred_reason="view extends after the visible input interval"),
        geometry("deferred-singleton-base-stride", [2, 1, 3], [2, 3], [3, 1],
                 base_strides=[3, 999, 1], supported=False,
                 deferred_reason="contiguous input has a noncanonical singleton stride"),
    ]


def incoming(shape, layout):
    count = math.prod(shape)
    if layout == "contiguous":
        strides = contiguous(shape)
    elif layout == "gapped":
        strides = [2 * stride for stride in contiguous(shape)]
    elif layout == "fortran":
        stride, strides = 1, []
        for size in shape:
            strides.append(stride)
            stride *= max(size, 1)
    elif layout == "expanded":
        strides = [0] * len(shape)
    else:
        raise ValueError(layout)
    offset = 2 if count else 7
    storage = offset + sum((size - 1) * stride for size, stride in zip(shape, strides)) + 3 if count else 0
    return list(shape), strides, offset, storage


def recipe(dtype, geom, layout, pattern):
    shape, strides, offset, storage = incoming(geom["view_shape"], layout)
    return {
        "dtype": dtype, "label": geom["label"], "incoming_layout": layout,
        "pattern": pattern, "native_supported": geom["native_supported"],
        "deferred_reason": geom["deferred_reason"],
        "base": dict(shape=geom["base_shape"], strides=geom["base_strides"],
                     offset=geom["base_offset"], storage_elements=geom["storage_elements"],
                     physical_hex=raw(dtype, geom["storage_elements"], "special0").hex()),
        "view": dict(shape=geom["view_shape"], strides=geom["view_strides"],
                     offset=geom["view_offset"], retained_permutation=geom["retained_permutation"]),
        "grad": dict(shape=shape, strides=strides, offset=offset,
                     storage_elements=storage, physical_hex=raw(dtype, storage, pattern).hex()),
    }


def records():
    for dtype in DTYPES:
        for geom in geometries():
            for layout in ("contiguous", "gapped", "fortran", "expanded"):
                for pattern in ("special0", "special1", "special2", "random"):
                    yield recipe(dtype, geom, layout, pattern)
    for dtype in (5, 6):
        bits = raw(dtype, 65536, "all16").hex()
        yield {
            "dtype": dtype, "label": "all-65536-half-words-transposed",
            "incoming_layout": "contiguous", "pattern": "all16", "native_supported": True,
            "deferred_reason": None,
            "base": dict(shape=[256, 256], strides=[256, 1], offset=0,
                         storage_elements=65536, physical_hex=bits),
            "view": dict(shape=[256, 256], strides=[1, 256], offset=0,
                         retained_permutation=[1, 0]),
            "grad": dict(shape=[256, 256], strides=[256, 1], offset=0,
                         storage_elements=65536, physical_hex=bits),
        }
    for dtype in DTYPES:
        for geom in deferred_geometries():
            yield recipe(dtype, geom, "contiguous", "special2")
