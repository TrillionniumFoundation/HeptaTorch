"""Independent exact-rational reference for reduced-precision reciprocal.

This module uses integer quotients and remainders, no native-runtime functions,
Torch calls, or host floating-point arithmetic to calculate expected words.
"""
import struct


def format_parameters(dtype):
    if dtype == 5:
        return 10, 5, 15
    if dtype == 6:
        return 7, 8, 127
    raise ValueError("F16 or BF16 dtype required")


def round_binary_ratio(numerator, denominator, power, fraction_bits, exponent_bits, bias):
    """Round positive (numerator / denominator) * 2**power to an IEEE format."""
    if numerator < 0 or denominator <= 0:
        raise ValueError("a nonnegative numerator and positive denominator are required")
    if numerator == 0:
        return 0
    highest = numerator.bit_length() - denominator.bit_length()
    if highest >= 0:
        below = numerator < (denominator << highest)
    else:
        below = (numerator << -highest) < denominator
    highest = highest - int(below) + power
    minimum_exponent = 1 - bias
    maximum_exponent = ((1 << exponent_bits) - 2) - bias
    quantum = max(highest, minimum_exponent) - fraction_bits
    scale = power - quantum
    if scale >= 0:
        quotient, remainder = divmod(numerator << scale, denominator)
        divisor = denominator
    else:
        divisor = denominator << -scale
        quotient, remainder = divmod(numerator, divisor)
    doubled = remainder << 1
    quotient += doubled > divisor or (doubled == divisor and quotient & 1)
    exponent = quantum + fraction_bits
    if quotient >= 1 << (fraction_bits + 1):
        quotient >>= 1
        exponent += 1
    infinity = ((1 << exponent_bits) - 1) << fraction_bits
    if exponent > maximum_exponent:
        return infinity
    if quotient < 1 << fraction_bits:
        return quotient
    return ((exponent + bias) << fraction_bits) | (quotient - (1 << fraction_bits))


def decode_finite(magnitude, fraction_bits, bias):
    exponent, fraction = divmod(magnitude, 1 << fraction_bits)
    significand = fraction + ((1 << fraction_bits) if exponent else 0)
    return significand, (exponent if exponent else 1) - bias - fraction_bits


def reciprocal_rne(word, dtype, *, through_f32=True):
    """Return the exact finite/zero/infinity result; NaN payloads are oracle-owned."""
    if not 0 <= word <= 0xffff:
        raise ValueError("one unsigned 16-bit input word is required")
    fraction_bits, exponent_bits, bias = format_parameters(dtype)
    sign, magnitude = word & 0x8000, word & 0x7fff
    infinity = ((1 << exponent_bits) - 1) << fraction_bits
    if magnitude > infinity:
        return None
    if magnitude == 0:
        return sign | infinity
    if magnitude == infinity:
        return sign
    significand, power = decode_finite(magnitude, fraction_bits, bias)
    if not through_f32:
        return sign | round_binary_ratio(1, significand, -power, fraction_bits, exponent_bits, bias)
    intermediate = round_binary_ratio(1, significand, -power, 23, 8, 127)
    if intermediate == 0x7f800000:
        return sign | infinity
    numerator, rounded_power = decode_finite(intermediate, 23, 127)
    return sign | round_binary_ratio(numerator, 1, rounded_power, fraction_bits, exponent_bits, bias)


def check_reciprocals(raw, expected, dtype):
    if len(raw) != len(expected) or len(raw) % 2:
        raise ValueError("source and result must contain equally many 16-bit words")
    count = 0
    for (word,), (actual,) in zip(struct.iter_unpack("<H", raw), struct.iter_unpack("<H", expected)):
        wanted = reciprocal_rne(word, dtype)
        if wanted is not None:
            if actual != wanted:
                raise AssertionError((dtype, hex(word), hex(actual), hex(wanted)))
            count += 1
    return count


def self_check():
    """Check format boundaries and the complete reduced-precision reciprocal domain."""
    checks = 0
    expected = {
        5: {0: 0x7c00, 0x8000: 0xfc00, 0x7c00: 0, 0xfc00: 0x8000,
            0x3c00: 0x3c00, 0xbc00: 0xbc00, 0x4000: 0x3800, 0xc000: 0xb800,
            0x3800: 0x4000, 0x0001: 0x7c00, 0x8001: 0xfc00},
        6: {0: 0x7f80, 0x8000: 0xff80, 0x7f80: 0, 0xff80: 0x8000,
            0x3f80: 0x3f80, 0xbf80: 0xbf80, 0x4000: 0x3f00, 0xc000: 0xbf00,
            0x3f00: 0x4000, 0x0001: 0x7f80, 0x8001: 0xff80},
    }
    for dtype, cases in expected.items():
        for word, wanted in cases.items():
            if reciprocal_rne(word, dtype) != wanted:
                raise AssertionError(("boundary", dtype, hex(word), hex(wanted)))
            checks += 1
    for dtype in (5, 6):
        for word in range(65536):
            if reciprocal_rne(word, dtype) != reciprocal_rne(word, dtype, through_f32=False):
                raise AssertionError(("double-rounding", dtype, hex(word)))
            checks += 1
    # Exactly halfway values must choose the even significand, including underflow.
    for dtype in (5, 6):
        f, e, b = format_parameters(dtype)
        for numerator in (2 * (1 << f) + 1, 2 * (1 << f) + 3):
            wanted = ((b << f) + (0 if numerator & 3 == 1 else 2))
            actual = round_binary_ratio(numerator, 1 << (f + 1), 0, f, e, b)
            if actual != wanted:
                raise AssertionError(("tie", dtype, actual, wanted))
            checks += 1
        if round_binary_ratio(1, 1, -b - f, f, e, b) != 0:
            raise AssertionError(("half-min-subnormal", dtype))
        if round_binary_ratio(3, 1, -b - f, f, e, b) != 2:
            raise AssertionError(("three-half-min-subnormal", dtype))
        checks += 2
    return {"status": "PASS_PURE_INTEGER_REFERENCE_CHECKS", "checks": checks,
            "all_input_words_per_dtype": 65536, "native_execution_performed": False,
            "torch_execution_performed": False}


if __name__ == "__main__":
    import json
    print(json.dumps(self_check(), sort_keys=True))
