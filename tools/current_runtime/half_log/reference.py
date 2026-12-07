"""Independent 100-digit Decimal logarithm and exact Half-format rounding.

The native kernel does not read this file. Native output must separately
match the locked Torch oracle byte for byte, including exceptional encodings.
"""
from decimal import Decimal, localcontext, ROUND_HALF_EVEN
from functools import lru_cache
import math
import struct


def format_of(code):
    if code == 5:
        return 10, 15, 0x7c00
    if code == 6:
        return 7, 127, 0x7f80
    raise ValueError("expected a Half dtype")


def exact_value(word, code):
    fraction, bias, infinity = format_of(code)
    magnitude = word & 0x7fff
    if magnitude >= infinity:
        raise ValueError("finite input required")
    exponent = magnitude >> fraction
    significand = magnitude & ((1 << fraction) - 1)
    shift = (exponent if exponent else 1) - bias - fraction
    if exponent:
        significand += 1 << fraction
    value = Decimal(significand) * (Decimal(2) ** shift)
    return -value if word & 0x8000 else value


@lru_cache(maxsize=None)
def exact_log(word, code):
    """Return rounded real log and midpoint distance; domain errors return None."""
    fraction, bias, infinity = format_of(code)
    magnitude = word & 0x7fff
    if magnitude > infinity:
        return None, None
    if magnitude == 0:
        return 0x8000 | infinity, None
    if word & 0x8000:
        return None, None
    if magnitude == infinity:
        return infinity, None
    if word == bias << fraction:
        return 0, None
    with localcontext() as context:
        context.prec = 100
        value = exact_value(word, code).ln()
        sign = 0x8000 if value < 0 else 0
        value = abs(value)
        exponent = max(1 - bias, math.frexp(float(value))[1] - 1)
        step = Decimal(2) ** (exponent - fraction)
        scaled = value / step
        integer = int(scaled.to_integral_value(rounding=ROUND_HALF_EVEN))
        distance = abs(scaled - Decimal(int(scaled)) - Decimal("0.5"))
        if exponent == 1 - bias and integer < 1 << fraction:
            return sign | integer, distance
        if integer == 1 << (fraction + 1):
            integer >>= 1
            exponent += 1
        if exponent > bias:
            return sign | infinity, None
        result = ((exponent + bias) << fraction) + integer - (1 << fraction)
        if not 0 <= result < infinity:
            raise AssertionError((word, code, result))
        return sign | result, distance


@lru_cache(maxsize=None)
def midpoint_words(code):
    """Choose sixteen nearest output-midpoint inputs without Torch outputs."""
    _, _, infinity = format_of(code)
    rows = []
    for word in range(1, infinity):
        result, distance = exact_log(word, code)
        if distance is not None and (result & 0x7fff) not in (0, infinity):
            rows.append((distance, word))
    return tuple(word for _, word in sorted(rows)[:16])


@lru_cache(maxsize=None)
def boundary_words(code):
    """Input neighbors of zero, subnormal/normal, one, finite maximum and NaNs."""
    fraction, bias, infinity = format_of(code)
    one, normal = bias << fraction, 1 << fraction
    quiet = 1 << (fraction - 1)
    positive = {0, 1, 2, normal - 2, normal - 1, normal, normal + 1, normal + 2,
                one - 2, one - 1, one, one + 1, one + 2,
                infinity - 2, infinity - 1, infinity, infinity + 1, infinity + 2,
                infinity | quiet, infinity | quiet | 1, 0x7fff}
    return tuple(sorted(positive | {word | 0x8000 for word in positive}))


def check_output(input_raw, oracle_raw, code):
    if len(input_raw) != len(oracle_raw) or len(input_raw) % 2:
        raise ValueError("equal Half buffers required")
    checked, differences = 0, []
    for index, (input_word, observed) in enumerate(zip(
            struct.unpack("<" + "H" * (len(input_raw) // 2), input_raw),
            struct.unpack("<" + "H" * (len(oracle_raw) // 2), oracle_raw))):
        reference, _ = exact_log(input_word, code)
        if reference is None:
            continue
        checked += 1
        if observed != reference:
            error = abs(observed - reference)
            if error > 1:
                raise AssertionError((code, input_word, observed, reference))
            differences.append({"position": index, "input": input_word,
                                "torch": observed, "correctly_rounded": reference,
                                "target_word_distance": error})
    return checked, differences


def self_check():
    checks = {}
    for code in (5, 6):
        fraction, bias, infinity = format_of(code)
        one, two = bias << fraction, (bias + 1) << fraction
        checks[str(code)] = {
            "signed_zero": all(exact_log(word, code)[0] == (0x8000 | infinity) for word in (0, 0x8000)),
            "one_is_positive_zero": exact_log(one, code)[0] == 0,
            "positive_infinity": exact_log(infinity, code)[0] == infinity,
            "negative_infinity_outside_real_domain": exact_log(infinity | 0x8000, code)[0] is None,
            "negative_finite_outside_real_domain": exact_log(one | 0x8000, code)[0] is None,
            "nan_is_not_a_real_number": exact_log(infinity + 1, code)[0] is None,
            "exact_dyadic_one": exact_value(one, code) == 1,
            "midpoint_input_count": len(midpoint_words(code)) == 16,
            "log_two_between_half_and_one": Decimal('0.5') < exact_value(exact_log(two, code)[0], code) < 1,
            "smallest_positive_input_has_finite_negative_log": 0x8000 < exact_log(1, code)[0] < (0x8000 | infinity),
        }
    if not all(all(row.values()) for row in checks.values()):
        raise AssertionError(checks)
    return checks
