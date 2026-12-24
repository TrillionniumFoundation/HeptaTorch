"""Finite complete byte/layout inputs for original and repaired clone185; no HIA execution."""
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


def cases():
    rows = [make("bool-scalar-%02x" % word, 1, [], bytes([word]))
            for word in (0, 1, 2, 127, 128, 255)]
    alphabet = bytes(range(256))
    rows.extend([
        make("bool-all256-rank1", 1, [256], alphabet),
        make("bool-canonical-rank1", 1, [32], bytes([0, 1]) * 16),
        make("bool-all256-rank5", 1, [1, 1, 1, 1, 256], alphabet),
        make("bool-all256-rank64", 1, [1] * 63 + [256], alphabet),
        make("bool-permuted", 1, [4, 5], bytes(range(20)), [1, 4]),
        make("bool-gapped", 1, [2, 3, 4], bytes(range(36)), [20, 5, 1], 2),
        make("bool-broadcast", 1, [2, 3], bytes([0, 255, 2, 128, 1]), [0, 1], 1),
        make("bool-overlap", 1, [3, 3], bytes([0, 1, 2, 127, 128, 255]), [1, 1], 1),
        make("bool-singleton-large-strides", 1, [1] * 63 + [4], bytes([0, 2, 128, 255]),
             [(1 << 63) - 1] * 63 + [1]),
        make("bool-empty", 1, [2, 0, 3], b""),
        make("bool-empty-offset", 1, [0, 3], bytes(range(8)), [3, 1], 2),
        make("bool-channels-last", 1, [2, 3, 2, 2], bytes(range(24)), [12, 1, 6, 3]),
        make("bool-channels-last-3d", 1, [1, 3, 2, 2, 2], bytes(range(24)), [24, 1, 12, 6, 3]),
    ])
    words = {
        0: (0, 0x80000000, 0x00000001, 0x3F800000, 0x7F800000, 0xFF800000, 0x7FC12345, 0x7F812345),
        2: (0, 1, 0x7FFFFFFFFFFFFFFF, 0x8000000000000000, 0xFFFFFFFFFFFFFFFF, 17, 0xAAAAAAAAAAAAAAAA, 0x5555555555555555),
        4: (0, 0x8000000000000000, 1, 0x3FF0000000000000, 0x7FF0000000000000, 0xFFF0000000000000, 0x7FF8123456789ABC, 0x7FF0123456789ABC),
        5: (0, 0x8000, 1, 0x3C00, 0x7C00, 0xFC00, 0x7E55, 0x7C55),
        6: (0, 0x8000, 1, 0x3F80, 0x7F80, 0xFF80, 0x7FC5, 0x7F85),
    }
    for dtype in (0, 2, 4, 5, 6):
        raw = b"".join(word.to_bytes(WIDTHS[dtype], "little") for word in words[dtype])
        rows.append(make("regression-" + DTYPE_NAMES[dtype], dtype, [2, 4], raw, [1, 2]))
    need(len(rows) == 24 and len({row["id"] for row in rows}) == 24
         and sum(row["dtype"] == 1 for row in rows) == 19, "fixed24 complete copy population")
    return rows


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


def canonical_command(handle, *, version=1, action=1, reserved=0):
    need(type(handle) is int and 0 <= handle < (1 << 64), "whole unsigned handle")
    return [185, version, action, handle, reserved, 0, 0, 0]


def baseline_copy(reference):
    validate_metadata(reference)
    value = dict(reference)
    if value["dtype"] == 1:
        value["logical_hex"] = bytes(int(byte != 0) for byte in bytes.fromhex(value["logical_hex"])).hex()
        value["physical_hex"] = bytes(int(byte != 0) for byte in bytes.fromhex(value["physical_hex"])).hex()
    validate_metadata(value)
    return value
