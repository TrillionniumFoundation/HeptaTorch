"""Decode ordinary retained logical bytes with stdlib; no Torch or native process."""
import math
import struct

WIDTH = {"torch.float32": 4, "torch.bool": 1, "torch.int64": 8,
         "torch.float64": 8, "torch.float16": 2, "torch.bfloat16": 2}
FORMAT = {"torch.float32": "<f", "torch.int64": "<q",
          "torch.float64": "<d", "torch.float16": "<e"}


def value(dtype, raw):
    assert dtype in WIDTH and len(raw) == WIDTH[dtype]
    if dtype == "torch.bool":
        return raw[0] != 0
    if dtype == "torch.bfloat16":
        return struct.unpack("<f", b"\0\0" + raw)[0]
    return struct.unpack(FORMAT[dtype], raw)[0]


def label(number):
    if isinstance(number, bool):
        return "true" if number else "false"
    if isinstance(number, int):
        return str(number)
    if math.isnan(number):
        return "NaN"
    if math.isinf(number):
        return "+Infinity" if number > 0 else "-Infinity"
    return number.hex()


def compare(native, reference):
    """Numeric equality supplements, never replaces, all17 exact raw comparisons."""
    dtype = native["dtype"]
    result = dict(elements=0, numeric_equal=0, bitwise_equal=0,
                  nan_pairs=0, signed_zero_bit_differences=0,
                  finite_max_abs_error=0.0, finite_difference_overflows=0, differences=[])
    if dtype not in WIDTH or reference["dtype"] != dtype:
        result["differences"].append(dict(field="numeric_dtype", native=dtype,
                                           reference=reference["dtype"]))
        return result
    width = WIDTH[dtype]
    a, b = bytes.fromhex(native["logical_hex"]), bytes.fromhex(reference["logical_hex"])
    if (native["width"] != width or reference["width"] != width or
        len(a) != native["numel"] * width or len(b) != reference["numel"] * width or
        len(a) != len(b)):
        result["differences"].append(dict(field="numeric_shape_or_length",
            native_bytes=len(a), reference_bytes=len(b), width=width))
        return result
    for index in range(len(a) // width):
        av, bv = a[index * width:(index + 1) * width], b[index * width:(index + 1) * width]
        x, y = value(dtype, av), value(dtype, bv)
        is_float = dtype not in ("torch.int64", "torch.bool")
        nan_pair = is_float and math.isnan(x) and math.isnan(y)
        same_number = x == y or nan_pair
        result["elements"] += 1
        result["numeric_equal"] += int(same_number)
        result["bitwise_equal"] += int(av == bv)
        result["nan_pairs"] += int(nan_pair)
        if is_float and x == y == 0 and av != bv:
            result["signed_zero_bit_differences"] += 1
        if is_float and math.isfinite(x) and math.isfinite(y):
            error = abs(x - y)
            if math.isfinite(error):
                result["finite_max_abs_error"] = max(result["finite_max_abs_error"], error)
            else:
                result["finite_difference_overflows"] += 1
        if not same_number:
            result["differences"].append(dict(logical_index=index,
                native_bits=av.hex(), reference_bits=bv.hex(),
                native_value=label(x), reference_value=label(y)))
    return result
