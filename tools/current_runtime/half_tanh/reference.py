"""Independent Decimal tanh and exact dyadic rounding for the two Half formats.

This is an observer only. The native kernel never reads these values. Torch is
still compared byte for byte; this reference separately records double rounding
at a Half midpoint rather than silently declaring a tolerance match.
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
def exact_tanh(word, code):
    """Return independent rounded real tanh and distance from a midpoint."""
    fraction, bias, infinity = format_of(code)
    magnitude = word & 0x7fff
    sign = word & 0x8000
    if magnitude > infinity:
        return None, None
    if magnitude == 0:
        return sign, None
    if magnitude == infinity:
        return sign | (bias << fraction), None
    with localcontext() as context:
        context.prec = 100
        x = abs(exact_value(word, code))
        if x > 20:
            return sign | (bias << fraction), None
        exponential = (2 * x).exp()
        value = (exponential - 1) / (exponential + 1)
        exponent = max(1 - bias, math.frexp(float(value))[1] - 1)
        step = Decimal(2) ** (exponent - fraction)
        scaled = value / step
        integer = int(scaled.to_integral_value(rounding=ROUND_HALF_EVEN))
        midpoint_distance = abs(scaled - Decimal(int(scaled)) - Decimal("0.5"))
        if exponent == 1 - bias and integer < 1 << fraction:
            return sign | integer, midpoint_distance
        if integer == 1 << (fraction + 1):
            integer >>= 1
            exponent += 1
        result = ((exponent + bias) << fraction) + integer - (1 << fraction)
        if not 0 <= result < infinity:
            raise AssertionError((word, code, result))
        return sign | result, midpoint_distance


@lru_cache(maxsize=None)
def midpoint_words(code):
    """Select 16 closest input words using mathematics, without Torch outputs."""
    _, _, infinity = format_of(code)
    rows = []
    for word in range(65536):
        if (word & 0x7fff) >= infinity:
            continue
        result, distance = exact_tanh(word, code)
        if distance is not None and result not in (0, infinity):
            rows.append((distance, word))
    return tuple(word for _, word in sorted(rows)[:16])


@lru_cache(maxsize=None)
def boundary_words(code):
    """Input neighbors of domain encodings, saturation and native branch points."""
    fraction, bias, infinity = format_of(code)
    one, first_normal = bias << fraction, 1 << fraction
    positive = {0, 1, 2, first_normal - 2, first_normal - 1, first_normal,
                first_normal + 1, first_normal + 2, one - 2, one - 1, one,
                one + 1, one + 2, infinity - 2, infinity - 1, infinity,
                infinity + 1, infinity + 2}
    with localcontext() as context:
        context.prec = 100
        midpoint_below_one = Decimal(1) - Decimal(2) ** (-fraction - 2)
        saturation = ((1 + midpoint_below_one) / (1 - midpoint_below_one)).ln() / 2
        thresholds = (saturation, Decimal("0.5"), Decimal(10))
        candidates = [(word, exact_value(word, code)) for word in range(infinity)]
        for threshold in thresholds:
            closest = min(candidates, key=lambda row: abs(row[1] - threshold))[0]
            positive.update(word for word in range(max(0, closest - 2), min(infinity, closest + 3)))
    return tuple(sorted(positive | {word | 0x8000 for word in positive}))


def check_output(input_raw, oracle_raw, code):
    if len(input_raw) != len(oracle_raw) or len(input_raw) % 2:
        raise ValueError("equal Half buffers required")
    checked, differences = 0, []
    for index, (input_word, observed) in enumerate(zip(
            struct.unpack("<" + "H" * (len(input_raw) // 2), input_raw),
            struct.unpack("<" + "H" * (len(oracle_raw) // 2), oracle_raw))):
        reference, _ = exact_tanh(input_word, code)
        if reference is None:
            continue
        checked += 1
        if observed != reference:
            error = abs(observed - reference)
            # Record a separately observable mathematical difference. This
            # never relaxes the native-versus-Torch byte comparison.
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
        one = bias << fraction
        checks[str(code)] = {
            "signed_zero": all(exact_tanh(word, code)[0] == word for word in (0, 0x8000)),
            "positive_infinity": exact_tanh(infinity, code)[0] == one,
            "negative_infinity": exact_tanh(infinity | 0x8000, code)[0] == (one | 0x8000),
            "nan_is_not_a_real_number": exact_tanh(infinity + 1, code)[0] is None,
            "exact_dyadic_one": exact_value(one, code) == 1,
            "odd_real_function": exact_tanh(one | 0x8000, code)[0] == (exact_tanh(one, code)[0] | 0x8000),
            "midpoint_input_count": len(midpoint_words(code)) == 16,
        }
    if not all(all(row.values()) for row in checks.values()):
        raise AssertionError(checks)
    return checks
