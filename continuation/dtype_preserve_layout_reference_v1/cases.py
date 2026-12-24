"""Finite public dtype-only conversion fixtures and exact domains; no numeric implementation."""
import hashlib
import itertools
import json
import math
import struct

WIDTHS = {0: 4, 1: 1, 2: 8, 4: 8, 5: 2, 6: 2}
DTYPE_NAMES = {0: "float32", 1: "bool", 2: "int64", 4: "float64", 5: "float16", 6: "bfloat16"}
META_KEYS = {"dtype", "width", "shape", "strides", "offset", "storage_bytes",
             "numel", "logical_hex", "physical_hex"}
CASE_KEYS = {"id", "dtype", "width", "shape", "strides", "offset", "storage_elements", "physical_hex"}


def need(ok, label):
    if not ok:
        raise ValueError(label)


def contiguous(shape):
    result, stride = [], 1
    for size in reversed(shape):
        result.append(stride)
        stride *= max(size, 1)
    return list(reversed(result))


def make(name, dtype, shape, raw, strides=None, offset=0):
    width = WIDTHS[dtype]
    result = dict(id=name, dtype=dtype, width=width, shape=list(shape),
                  strides=contiguous(shape) if strides is None else list(strides),
                  offset=offset, storage_elements=len(raw) // width, physical_hex=raw.hex())
    validate_case(result)
    return result


def validate_case(row):
    need(type(row) is dict and set(row) == CASE_KEYS and type(row["id"]) is str
         and row["id"] and all(c in "abcdefghijklmnopqrstuvwxyz0123456789-" for c in row["id"]),
         "complete stable case identity")
    need(type(row["dtype"]) is int and row["dtype"] in WIDTHS
         and type(row["width"]) is int and row["width"] == WIDTHS[row["dtype"]],
         "exact supported raw dtype")
    need(type(row["shape"]) is list and type(row["strides"]) is list
         and len(row["shape"]) == len(row["strides"]) <= 64
         and all(type(v) is int and 0 <= v <= 262144 for v in row["shape"])
         and all(type(v) is int and 0 <= v < (1 << 63) for v in row["strides"]),
         "complete fixed bounded geometry")
    need(type(row["offset"]) is int and 0 <= row["offset"] < (1 << 63)
         and type(row["storage_elements"]) is int and 0 <= row["storage_elements"] <= 16777216
         and type(row["physical_hex"]) is str
         and bytes.fromhex(row["physical_hex"]).hex() == row["physical_hex"]
         and len(bytes.fromhex(row["physical_hex"])) == row["storage_elements"] * row["width"],
         "complete physical Storage bytes")
    expected_input(row)


def logical_bytes(physical, shape, strides, offset, width):
    result = bytearray()
    for coordinates in itertools.product(*(range(size) for size in shape)):
        position = width * (offset + sum(i * stride for i, stride in zip(coordinates, strides)))
        need(0 <= position <= len(physical) - width, "every logical byte range fits original Storage")
        result.extend(physical[position:position + width])
    need(len(result) == math.prod(shape) * width, "all logical element bytes")
    return bytes(result)


def expected_input(row):
    physical = bytes.fromhex(row["physical_hex"])
    return dict(dtype=row["dtype"], width=row["width"], shape=list(row["shape"]),
                strides=list(row["strides"]), offset=row["offset"],
                storage_bytes=len(physical), numel=math.prod(row["shape"]),
                logical_hex=logical_bytes(physical, row["shape"], row["strides"],
                                          row["offset"], row["width"]).hex(),
                physical_hex=row["physical_hex"])


def validate_metadata(value):
    need(type(value) is dict and set(value) == META_KEYS, "complete nine-field copy snapshot")
    need(type(value["dtype"]) is int and value["dtype"] in WIDTHS
         and type(value["width"]) is int and value["width"] == WIDTHS[value["dtype"]],
         "typed copy snapshot")
    need(type(value["shape"]) is list and type(value["strides"]) is list
         and len(value["shape"]) == len(value["strides"]) <= 64
         and all(type(v) is int and 0 <= v <= 262144 for v in value["shape"])
         and all(type(v) is int and 0 <= v < (1 << 63) for v in value["strides"]),
         "typed copy geometry")
    need(type(value["offset"]) is int and value["offset"] >= 0
         and type(value["storage_bytes"]) is int and value["storage_bytes"] >= 0
         and type(value["numel"]) is int and value["numel"] == math.prod(value["shape"]),
         "typed copy extent")
    for field in ("physical_hex", "logical_hex"):
        need(type(value[field]) is str and bytes.fromhex(value[field]).hex() == value[field],
             "complete canonical byte string")
    physical = bytes.fromhex(value["physical_hex"])
    need(len(physical) == value["storage_bytes"]
         and len(bytes.fromhex(value["logical_hex"])) == value["numel"] * value["width"],
         "complete copy byte lengths")
    need(logical_bytes(physical, value["shape"], value["strides"],
                       value["offset"], value["width"]).hex() == value["logical_hex"],
         "logical snapshot bytes agree with complete actual Storage and geometry")


REAL_DTYPES = (0, 1, 2, 4)
ROUTES = ("positional", "keyword", "convenience")
METHODS = {0: "float", 1: "bool", 2: "long", 4: "double"}
PLAN_KEYS = {"id", "input", "target_dtype", "route", "portable_numeric_domain"}


def float_to_i64_domain(row):
    validate_case(row)
    if row["dtype"] not in (0, 4):
        return True
    raw = bytes.fromhex(expected_input(row)["logical_hex"])
    width, fmt = row["width"], "<f" if row["dtype"] == 0 else "<d"
    return all(math.isfinite(value) and -(1 << 63) <= value < (1 << 63)
               for offset in range(0, len(raw), width)
               for value in [struct.unpack(fmt, raw[offset:offset + width])[0]])


def fixtures():
    words = {
        0: (0x00000000, 0x80000000, 0x00000001, 0x80000001,
            0x007fffff, 0x807fffff, 0x00800000, 0x80800000,
            0x3f000000, 0xbf000000, 0x3fc00000, 0xbfc00000,
            0x4b7fffff, 0x4b800000, 0x4b800001, 0xcb800001,
            0x5effffff, 0xdf000000, 0x5e800000, 0xde800000),
        1: tuple(range(256)),
        2: (0, 1, 0xffffffffffffffff, 0x8000000000000000, 0x7fffffffffffffff,
            0x7ffffffffffffffe, 0x8000000000000001,
            0x0000000000ffffff, 0x0000000001000000, 0x0000000001000001,
            0xffffffffff000001, 0xffffffffff000000, 0xfffffffffeffffff,
            0x001fffffffffffff, 0x0020000000000000, 0x0020000000000001,
            0xffe0000000000001, 0xffe0000000000000, 0xffdfffffffffffff),
        4: (0x0000000000000000, 0x8000000000000000, 0x0000000000000001,
            0x8000000000000001, 0x000fffffffffffff, 0x800fffffffffffff,
            0x0010000000000000, 0x8010000000000000,
            0x3fe0000000000000, 0xbfe0000000000000,
            0x3ff8000000000000, 0xbff8000000000000,
            0x433fffffffffffff, 0x4340000000000000, 0x4340000000000001,
            0xc340000000000001, 0x43dfffffffffffff, 0xc3e0000000000000,
            0x3ff0000010000000, 0x3ff0000010000001),
    }
    scalar = {0: 0x80000000, 1: 2, 2: 0x8000000000000000, 4: 0x8000000000000000}
    rows = []
    for dtype in REAL_DTYPES:
        width = WIDTHS[dtype]
        def raw(count):
            return b"".join(words[dtype][i % len(words[dtype])].to_bytes(width, "little")
                            for i in range(count))
        name = "dtype-" + DTYPE_NAMES[dtype] + "-"
        rows.extend([
            make(name + "scalar", dtype, [], scalar[dtype].to_bytes(width, "little")),
            make(name + "boundaries", dtype, [len(words[dtype])], raw(len(words[dtype]))),
            make(name + "permuted", dtype, [2, 3], raw(6), [1, 2]),
            make(name + "gapped", dtype, [2, 3], raw(8), [4, 1], 1),
            make(name + "broadcast", dtype, [2, 3], raw(4), [0, 1], 1),
            make(name + "overlap", dtype, [2, 3], raw(5), [1, 1], 1),
            make(name + "rank5", dtype, [1, 1, 2, 1, 3], raw(6), [6, 6, 3, 3, 1]),
            make(name + "rank64-large-strides", dtype, [1] * 63 + [3], raw(3),
                 [(1 << 63) - 1] * 63 + [1]),
            make(name + "empty", dtype, [2, 0, 3], b""),
            make(name + "empty-overhang", dtype, [0, 3], raw(2), [3, 1], 5),
        ])
    nonfinite = {
        0: (0x7f800000, 0xff800000, 0x7fc12345, 0xff812345, 0x7f812345,
            0x5f000000, 0xdf000001, 0x7f7fffff, 0xff7fffff),
        4: (0x7ff0000000000000, 0xfff0000000000000,
            0x7ff8123456789abc, 0x7ff0123456789abc, 0xfff0123456789abc,
            0x43e0000000000000, 0xc3e0000000000001,
            0x7fefffffffffffff, 0xffefffffffffffff),
    }
    for dtype in (0, 4):
        values = nonfinite[dtype]
        rows.append(make("dtype-" + DTYPE_NAMES[dtype] + "-outside-i64-domain", dtype,
                         [len(values)], b"".join(word.to_bytes(WIDTHS[dtype], "little")
                                                for word in values)))
    need(len(rows) == 42 and len({row["id"] for row in rows}) == 42,
         "exact42 source fixtures including all four real dtypes and two out-of-I64-domain vectors")
    for row in rows:
        validate_case(row)
    return rows


def validate_plan(row):
    need(type(row) is dict and set(row) == PLAN_KEYS, "complete dtype conversion plan")
    validate_case(row["input"])
    need(type(row["target_dtype"]) is int and row["target_dtype"] in REAL_DTYPES
         and row["route"] in ROUTES and type(row["portable_numeric_domain"]) is bool
         and row["id"] == row["input"]["id"] + "-to-" + DTYPE_NAMES[row["target_dtype"]],
         "fixed typed target and public route")
    expected = row["target_dtype"] != 2 or float_to_i64_domain(row["input"])
    need(row["portable_numeric_domain"] is expected,
         "finite representable float-to-I64 qualification domain is explicit")
    return row


def cases():
    rows = []
    for index, source in enumerate(fixtures()):
        for target_index, target in enumerate(REAL_DTYPES):
            rows.append(validate_plan(dict(
                id=source["id"] + "-to-" + DTYPE_NAMES[target], input=source,
                target_dtype=target, route=ROUTES[(index + target_index) % len(ROUTES)],
                portable_numeric_domain=target != 2 or float_to_i64_domain(source))))
    need(len(rows) == 168 and len({row["id"] for row in rows}) == 168
         and sum(row["input"]["dtype"] == row["target_dtype"] for row in rows) == 42
         and sum(not row["portable_numeric_domain"] for row in rows) == 2,
         "complete168 actual calls with42 identity and2 explicitly unqualified float-to-I64 observations")
    need(set(row["route"] for row in rows) == set(ROUTES), "all three public dtype call forms")
    return rows


def copy_is_non_overlapping_and_dense(shape, strides):
    """Bounded layout classifier matching the retained HIA dense-layout predicate."""
    if math.prod(shape) <= 1:
        return True
    expected = 1
    for axis in sorted((axis for axis in range(len(shape)) if shape[axis] > 1),
                       key=lambda axis: strides[axis]):
        if strides[axis] != expected:
            return False
        expected *= shape[axis]
    return True


def copy_preserve_strides(shape, strides):
    """Retain dense strides; otherwise infer dense order with the original tie rule.

    This geometry candidate is bounded by the unchanged168 plans. Its full fixed
    upstream infer_dense_strides source equivalence has not been established.
    """
    if copy_is_non_overlapping_and_dense(shape, strides):
        return list(strides)
    order = list(reversed(range(len(shape))))
    for position in range(1, len(order)):
        cursor = position
        for prior in range(position - 1, -1, -1):
            first, second = order[prior], order[cursor]
            if strides[first] == 0 or strides[second] == 0:
                decision = 0
            elif strides[first] < strides[second]:
                decision = -1
            elif strides[first] > strides[second] or shape[first] > shape[second]:
                decision = 1
            else:
                decision = 0
            if decision > 0:
                order[prior], order[cursor] = order[cursor], order[prior]
                cursor = prior
            elif decision < 0:
                break
    result, stride = [0] * len(shape), 1
    for axis in order:
        result[axis] = stride
        stride *= max(shape[axis], 1)
    return result


def expected_output_geometry(plan):
    validate_plan(plan)
    row, target = plan["input"], plan["target_dtype"]
    if target == row["dtype"]:
        return {key: value for key, value in expected_input(row).items()
                if key not in ("logical_hex", "physical_hex")}
    shape = list(row["shape"])
    return dict(dtype=target, width=WIDTHS[target], shape=shape,
                strides=copy_preserve_strides(shape, row["strides"]),
                offset=0, storage_bytes=math.prod(shape) * WIDTHS[target], numel=math.prod(shape))


def case_identity():
    raw = (json.dumps(cases(), sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def wire_create(row, Payload):
    validate_case(row)
    geometry = struct.pack("<" + "Q" * (4 + 2 * len(row["shape"])),
                           row["dtype"], len(row["shape"]), row["offset"], row["storage_elements"],
                           *row["shape"], *row["strides"])
    raw = bytes.fromhex(row["physical_hex"])
    return (147, 1, 1, Payload(geometry), len(geometry), Payload(raw), len(raw), 0)


def canonical_command(handle, target, *, version=1, action=1, mode=0, reserved=0):
    need(type(handle) is int and 0 <= handle < (1 << 64)
         and type(target) is int and target in REAL_DTYPES, "whole live-handle word and declared target")
    return [60018, version, action, handle, target, mode, reserved, 0]


def baseline_copy(reference):
    validate_metadata(reference)
    value = dict(reference)
    if value["dtype"] == 1:
        value["logical_hex"] = bytes(int(byte != 0) for byte in bytes.fromhex(value["logical_hex"])).hex()
        value["physical_hex"] = bytes(int(byte != 0) for byte in bytes.fromhex(value["physical_hex"])).hex()
    validate_metadata(value)
    return value
