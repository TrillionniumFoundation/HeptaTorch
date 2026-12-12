"""Deterministic physical index_select inputs; no native code is an oracle."""
import hashlib
import itertools
import json
import math
import struct

DTYPES = {0: "float32", 1: "bool", 2: "int64", 4: "float64", 5: "float16", 6: "bfloat16"}
WIDTHS = {0: 4, 1: 1, 2: 8, 4: 8, 5: 2, 6: 2}
MAX = (1 << 63) - 1
MASK = (1 << 64) - 1
WORDS = {
    0: (0, 0x80000000, 0x3f800000, 0xbf800000, 0x7f800000, 0xff800000,
        0x7fc00021, 0xffc00034, 0x7f800001, 1, 0x80000001, 0x7f7fffff),
    1: (0, 1, 2, 255, 128, 0, 1, 3),
    2: (0, 1, MAX, 1 << 63, MASK, (1 << 53) + 1, (1 << 60) + 3, MASK - (1 << 60)),
    4: (0, 1 << 63, 0x3ff0000000000000, 0xbff0000000000000,
        0x7ff0000000000000, 0xfff0000000000000, 0x7ff8000000000021,
        0xfff8000000000034, 0x7ff0000000000001, 1, 0x8000000000000001, 0x7fefffffffffffff),
    5: (0, 0x8000, 0x3c00, 0xbc00, 0x7c00, 0xfc00, 0x7e21, 0xfe34, 0x7c01, 1, 0x8001, 0x7bff),
    6: (0, 0x8000, 0x3f80, 0xbf80, 0x7f80, 0xff80, 0x7fc1, 0xffc3, 0x7f81, 1, 0x8001, 0x7f7f),
}


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def c_strides(shape):
    result, step = [0] * len(shape), 1
    for axis in reversed(range(len(shape))):
        result[axis] = step
        step *= max(1, shape[axis])
    return result


def source(dtype, shape, layout="dense", phase=0):
    shape = list(shape)
    strides, offset = c_strides(shape), 0
    if layout == "gapped":
        strides, offset = [3 * s for s in strides], 2
    elif layout == "permuted":
        order = list(range(len(shape)))
        if len(order) >= 2:
            order[0], order[-1] = order[-1], order[0]
        step = 1
        for axis in reversed(order):
            strides[axis] = step
            step *= max(1, shape[axis])
        offset = 1
    elif layout == "zero":
        if shape:
            strides[-1] = 0
        offset = 1
    elif layout == "overlap":
        strides, offset = [1] * len(shape), 2
    elif layout == "singleton-max-stride":
        assert all(n == 1 for n in shape)
        strides, offset = [MAX] * len(shape), 1
    else:
        assert layout == "dense"
    if math.prod(shape):
        count = offset + 1 + sum((n - 1) * s for n, s in zip(shape, strides))
    else:
        count, offset = 3, 7
    width, pool = WIDTHS[dtype], WORDS[dtype]
    raw = b"".join(pool[(i + phase) % len(pool)].to_bytes(width, "little") for i in range(count))
    return dict(dtype=dtype, width=width, shape=shape, strides=strides, offset=offset,
                storage_elements=count, physical_hex=raw.hex(), layout=layout)


def index(values, layout="dense", shape=None):
    values = list(values)
    if shape is None:
        shape = [] if layout == "scalar" else [len(values)]
    shape = list(shape)
    assert math.prod(shape) == len(values)
    strides, offset = c_strides(shape), 0
    if layout == "gapped":
        strides, offset = [s * 3 for s in strides], 2
    elif layout == "zero":
        assert not values or all(v == values[0] for v in values)
        strides, offset = [0] * len(shape), 1
    elif layout == "scalar":
        assert shape == [] and len(values) == 1
        offset = 1
    else:
        assert layout == "dense"
    count = offset + 1 + sum((n - 1) * s for n, s in zip(shape, strides)) if values else 2
    physical = [-(1 << 63)] * count
    for coordinates, value in zip(itertools.product(*(range(n) for n in shape)), values):
        physical[offset + sum(i * s for i, s in zip(coordinates, strides))] = value
    raw = b"".join((v & MASK).to_bytes(8, "little") for v in physical)
    return dict(dtype=2, width=8, shape=shape, strides=strides, offset=offset,
                storage_elements=count, physical_hex=raw.hex(), layout=layout)


def logical(row):
    raw, width = bytes.fromhex(row["physical_hex"]), row["width"]
    output = bytearray()
    for coords in itertools.product(*(range(size) for size in row["shape"])):
        start = width * (row["offset"] + sum(i * s for i, s in zip(coords, row["strides"])))
        assert 0 <= start <= len(raw) - width
        output.extend(raw[start:start + width])
    return bytes(output)


def snapshot(row):
    return dict(dtype="torch." + DTYPES[row["dtype"]], width=row["width"],
                shape=row["shape"], strides=row["strides"], offset=row["offset"],
                numel=math.prod(row["shape"]), storage_bytes=row["storage_elements"] * row["width"],
                physical_hex=row["physical_hex"], logical_hex=logical(row).hex())


def geometry(row):
    values = [row["dtype"], len(row["shape"]), row["offset"], row["storage_elements"],
              *row["shape"], *row["strides"]]
    return struct.pack("<" + "Q" * len(values), *values)


def cases():
    rows = []

    def add(name, src, idx, dim, group):
        rows.append(dict(id=name, source=src, index=idx, dim=dim, group=group))

    layouts = ("dense", "permuted", "gapped", "zero", "overlap")
    for dtype in DTYPES:
        for rank in range(65):
            shape = [1] * rank
            if rank:
                shape[-1] = 3
            if rank >= 2:
                shape[0] = 2
            if rank >= 5:
                shape[rank // 2] = 2
            for mode, layout in enumerate(layouts):
                axis = (rank - 1 if mode in (0, 3) else 0 if mode == 1 else rank // 2) if rank else 0
                extent = shape[axis] if rank else 1
                values = [extent - 1, 0, extent - 1] if rank else [0]
                idx_layout = "gapped" if mode % 2 else "dense"
                if mode == 3:
                    values, idx_layout = [0] * (3 if rank else 1), "zero"
                if mode == 4:
                    values, idx_layout = [extent - 1], "scalar"
                dim = axis - max(rank, 1) if (rank + mode) % 2 else axis
                add(f"d{dtype}-r{rank:02d}-{layout}", source(dtype, shape, layout, mode),
                    index(values, idx_layout), dim, "rank-layout")
            add(f"d{dtype}-r{rank:02d}-singleton", source(dtype, [1] * rank, "singleton-max-stride"),
                index([0], "scalar" if rank % 2 else "gapped"), -1, "max-singleton-stride")
        for rank in (1, 2, 4, 5, 8, 16, 32, 63, 64):
            base = [1] * rank
            base[-1] = 3
            if rank > 1:
                base[0] = 2
            for empty_axis in sorted({0, rank - 1}):
                shape = list(base)
                shape[empty_axis] = 0
                for axis in sorted({0, rank - 1}):
                    for key, values in (("empty", []), ("zero", [0]), ("negative", [-1]), ("large", [MAX])):
                        add(f"d{dtype}-r{rank:02d}-empty{empty_axis}-axis{axis}-{key}",
                            source(dtype, shape, "permuted"), index(values, "gapped"), axis, "empty-semantics")
            for axis in sorted({0, rank - 1}):
                extent = base[axis]
                for key, values in (("negative", [-1]), ("extent", [extent]), ("late-invalid", [0, extent]),
                                    ("min", [-(1 << 63)]), ("max", [MAX])):
                    add(f"d{dtype}-r{rank:02d}-axis{axis}-{key}", source(dtype, base, "gapped"),
                        index(values, "gapped"), axis, "index-refusal")
            for dim in (-rank - 1, rank, -(1 << 63), MAX):
                add(f"d{dtype}-r{rank:02d}-dim{dim}", source(dtype, base), index([]), dim, "dim-refusal")
        for key, values, ishape in (("empty", [], [0]), ("duplicate", [0, 0], [2]),
                                    ("out-of-range", [1], [1]), ("rank-two", [0], [1, 1])):
            add(f"d{dtype}-scalar-{key}", source(dtype, []), index(values, shape=ishape), 0, "scalar-semantics")
        for shape, dim in (([12], 0), ([3, 4], 1), ([2, 3, 2], 2)):
            add(f"d{dtype}-special-bits-{len(shape)}", source(dtype, shape),
                index([shape[dim] - 1, 0, 1, 0], "gapped"), dim, "special-bits")
        add(f"d{dtype}-pages", source(dtype, [4096]), index(list(range(4095, -1, -1))), -1, "pages")
        add(f"d{dtype}-rank-two-index", source(dtype, [2, 3]), index([0, 1], shape=[1, 2]), 0, "index-rank-refusal")
        for number, shape in enumerate(([0] + [262144] * 4, [262144, 0, 262144, 262144, 262144])):
            src = source(dtype, [0] * len(shape))
            src.update(shape=shape, strides=[0] * len(shape), layout="huge-empty")
            zero_axis = shape.index(0)
            for key, dim, values in (("zero-empty", zero_axis, []), ("other-one", 1 - zero_axis, [0]),
                                     ("other-negative", 1 - zero_axis, [-1])):
                add(f"d{dtype}-huge-empty{number}-{key}", src, index(values), dim, "huge-empty")
    assert len({row["id"] for row in rows}) == len(rows)
    return rows


def mathematical_result(row):
    """Proposed byte-selection contract, never labelled as a Torch observation."""
    src, idx, dim = row["source"], row["index"], row["dim"]
    shape, rank = src["shape"], len(src["shape"])
    effective_rank = max(1, rank)
    if len(idx["shape"]) > 1 or not -effective_rank <= dim < effective_rank:
        return dict(status="error")
    axis = dim % effective_rank
    raw_idx = logical(idx)
    selected = [struct.unpack_from("<q", raw_idx, start)[0] for start in range(0, len(raw_idx), 8)]
    if not rank and len(selected) != 1:
        return dict(status="error")
    extent = shape[axis] if rank else 1
    if any(value < 0 or value >= extent for value in selected):
        return dict(status="error")
    result_shape = list(shape)
    if rank:
        result_shape[axis] = len(selected)
    raw, width = bytes.fromhex(src["physical_hex"]), src["width"]
    result = bytearray()
    for coordinate in itertools.product(*(range(n) for n in result_shape)):
        coordinate = list(coordinate)
        if rank:
            coordinate[axis] = selected[coordinate[axis]]
        start = width * (src["offset"] + sum(i * s for i, s in zip(coordinate, src["strides"])))
        result.extend(raw[start:start + width])
    expected = dict(dtype="torch." + DTYPES[src["dtype"]], width=width,
                    shape=result_shape, strides=c_strides(result_shape), offset=0,
                    numel=math.prod(result_shape), storage_bytes=len(result),
                    physical_hex=result.hex(), logical_hex=result.hex())
    return dict(status="success", result=expected)
