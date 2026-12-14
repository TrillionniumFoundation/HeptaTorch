"""Integer-only IEEE arithmetic and physical Tensor checks for offline readers.

No Torch, native implementation, host floating arithmetic, or producer value
checker is used. NaN/infinite inputs are outside the frozen ordinary population.
"""
import hashlib
import itertools
import json
import math
import re
import stat
import zlib
from pathlib import Path


def need(ok, message):
    if not ok:
        raise ValueError(str(message))


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def digest(value):
    return sha(json.dumps(value, sort_keys=True, separators=(",", ":")).encode())


def read(path, limit=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), (str(path), "regular retained file required"))
    need(limit is None or before.st_size <= limit, (str(path), "reader byte limit"))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, k) == getattr(after, k) for k in fields)
         and len(raw) == before.st_size, (str(path), "file changed during complete read"))
    return raw


def document(raw):
    def pairs(values):
        out = {}
        for key, value in values:
            need(key not in out, (key, "duplicate JSON key"))
            out[key] = value
        return out

    def constant(value):
        raise ValueError("nonfinite JSON number: " + value)

    return json.loads(raw, object_pairs_hook=pairs, parse_constant=constant)


def gzip_lines(raw, limit=64 << 20):
    """Require one complete gzip stream without appended members or trailers."""
    decoder = zlib.decompressobj(31)
    plain = decoder.decompress(raw, limit + 1)
    need(len(plain) <= limit and not decoder.unconsumed_tail, "gzip expansion limit")
    plain += decoder.flush()
    need(len(plain) <= limit and decoder.eof and not decoder.unused_data,
         "one complete gzip stream and exact EOF")
    need(plain.endswith(b"\n"), "complete final observation line")
    rows = plain.splitlines()
    need(all(rows), "no empty observation lines")
    return [document(row) for row in rows]


def natural(value, message, positive=False):
    need(type(value) is int and value >= int(positive), message)
    return value


def raw_hex(value, message):
    need(isinstance(value, str) and len(value) % 2 == 0
         and re.fullmatch("[0-9a-f]*", value) is not None, message)
    return bytes.fromhex(value)


def format_bits(width):
    need(width in (4, 8), "only IEEE binary32 and binary64")
    return (23, 8, 127) if width == 4 else (52, 11, 1023)


def finite_units(word, width=4):
    """Exact signed integer in units of the format's smallest subnormal."""
    precision, exponent_bits, unused = format_bits(width)
    natural(word, "unsigned IEEE word")
    need(word < 1 << (8 * width), "IEEE word width")
    exponent = word >> precision & ((1 << exponent_bits) - 1)
    fraction = word & ((1 << precision) - 1)
    need(exponent != (1 << exponent_bits) - 1, "ordinary reader accepts finite inputs only")
    value = fraction if not exponent else ((1 << precision) | fraction) << (exponent - 1)
    return -value if word >> (8 * width - 1) else value


def rounded_shift(value, shift):
    if shift <= 0:
        return value << -shift
    quotient, remainder = divmod(value, 1 << shift)
    halfway = 1 << (shift - 1)
    return quotient + int(remainder > halfway or remainder == halfway and quotient & 1)


def round_binary(value, exponent, *, width=4, negative_zero=False):
    """Round exact value * 2**exponent once, nearest with ties to even."""
    precision, exponent_bits, bias = format_bits(width)
    need(type(value) is int and type(exponent) is int, "integer significand and exponent")
    sign = (value < 0 or value == 0 and negative_zero) << (8 * width - 1)
    value = abs(value)
    if not value:
        return sign
    highest = value.bit_length() - 1 + exponent
    minimum, maximum = 1 - bias, bias
    if highest < minimum:
        mantissa = rounded_shift(value, minimum - precision - exponent)
        need(mantissa <= 1 << precision, "subnormal rounded significand bound")
        return sign | mantissa
    mantissa = rounded_shift(value, value.bit_length() - precision - 1)
    if mantissa == 1 << (precision + 1):
        mantissa >>= 1
        highest += 1
    if highest > maximum:
        return sign | (((1 << exponent_bits) - 1) << precision)
    need(1 << precision <= mantissa < 1 << (precision + 1), "normal rounded significand")
    return sign | ((highest + bias) << precision) | (mantissa - (1 << precision))


def binary_word(left, right, action, width=4):
    precision, unused, bias = format_bits(width)
    a, b = finite_units(left, width), finite_units(right, width)
    unit = 1 - bias - precision
    sign_a, sign_b = left >> (width * 8 - 1), right >> (width * 8 - 1)
    need(action in (1, 2, 3), "fixed add/sub/mul action")
    if action == 3:
        return round_binary(a * b, 2 * unit, width=width, negative_zero=bool(sign_a ^ sign_b))
    if action == 2:
        b, sign_b = -b, sign_b ^ 1
    return round_binary(a + b, unit, width=width,
                        negative_zero=a == b == 0 and bool(sign_a and sign_b))


def broadcast(left, right):
    rank = max(len(left), len(right))
    a, b = [1] * (rank - len(left)) + left, [1] * (rank - len(right)) + right
    shape = []
    for x, y in zip(a, b):
        need(x == y or x == 1 or y == 1, "broadcast-compatible frozen inputs")
        shape.append(y if x == 1 else x)
    return shape


def physical_logical(physical, shape, strides, offset, width):
    need(type(shape) is list and type(strides) is list and len(shape) == len(strides) <= 64,
         "complete rank and stride vectors")
    natural(offset, "nonnegative storage offset")
    for value in shape + strides:
        natural(value, "nonnegative integer shape/stride")
    need(math.prod(shape) <= 1000000, "bounded offline element census")
    need(len(physical) % width == 0, "whole physical element words")
    result, addresses = bytearray(), []
    for coordinate in itertools.product(*(range(size) for size in shape)):
        at = offset + sum(i * stride for i, stride in zip(coordinate, strides))
        need(0 <= at < len(physical) // width, "logical element within complete physical storage")
        addresses.append(at)
        result.extend(physical[width * at:width * (at + 1)])
    return bytes(result), addresses


def input_snapshot(recipe, *, dtype="torch.float32", width=4):
    need(recipe["width"] == width, "input element width")
    raw = raw_hex(recipe["physical_hex"], "exact input storage hex")
    need(len(raw) == recipe["storage_elements"] * width, "entire input backing census")
    logical, unused = physical_logical(raw, recipe["shape"], recipe["strides"], recipe["offset"], width)
    return dict(dtype=dtype, width=width, shape=recipe["shape"], strides=recipe["strides"],
                offset=recipe["offset"], numel=math.prod(recipe["shape"]), storage_bytes=len(raw),
                physical_hex=raw.hex(), logical_hex=logical.hex(), version=0, is_view=False)


def expected(sample, action, *, dtype="torch.float32", width=4):
    left, right = sample["left"], sample["right"]
    shape = broadcast(left["shape"], right["shape"])
    raws = [raw_hex(recipe["physical_hex"], "exact fixture storage") for recipe in (left, right)]
    result = bytearray()
    for coordinate in itertools.product(*(range(size) for size in shape)):
        words = []
        for recipe, raw in zip((left, right), raws):
            shift = len(shape) - len(recipe["shape"])
            at = recipe["offset"]
            for axis, (size, stride) in enumerate(zip(recipe["shape"], recipe["strides"])):
                at += (0 if size == 1 else coordinate[axis + shift]) * stride
            need(0 <= at < len(raw) // width, "broadcast address within retained input")
            words.append(int.from_bytes(raw[at * width:(at + 1) * width], "little"))
        result.extend(binary_word(*words, action, width).to_bytes(width, "little"))
    return dict(dtype=dtype, width=width, shape=shape, numel=math.prod(shape), logical_hex=result.hex())


def validate_snapshot(snapshot, prediction, *, output=True):
    keys = {"dtype", "shape", "strides", "offset", "numel", "width", "storage_bytes",
            "physical_hex", "logical_hex", "version", "is_view"}
    need(set(snapshot) == keys, "complete snapshot fields")
    for field, value in prediction.items():
        need(snapshot[field] == value and type(snapshot[field]) is type(value),
             (field, "independent exact integer/byte prediction"))
    width = snapshot["width"]
    need(type(width) is int and width in (4, 8), "snapshot IEEE element width")
    raw = raw_hex(snapshot["physical_hex"], "complete physical storage bytes")
    natural(snapshot["numel"], "integer element count")
    natural(snapshot["storage_bytes"], "integer storage byte count")
    need(len(raw) == snapshot["storage_bytes"] and math.prod(snapshot["shape"]) == snapshot["numel"],
         "physical and logical populations")
    logical, addresses = physical_logical(raw, snapshot["shape"], snapshot["strides"], snapshot["offset"], width)
    need(logical.hex() == snapshot["logical_hex"] and len(logical) == width * snapshot["numel"],
         "all logical values decoded independently from physical storage")
    need(type(snapshot["version"]) is int and snapshot["version"] == 0 and snapshot["is_view"] is False,
         "fresh detached zero-Version tensor")
    if output:
        need(snapshot["offset"] == 0 and len(raw) == width * snapshot["numel"]
             and len(set(addresses)) == len(addresses), "fresh dense independent output storage")
    return len(addresses)
