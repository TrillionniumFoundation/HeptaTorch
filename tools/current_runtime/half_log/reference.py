"""Independent Decimal logarithm and exact Half rounding, used only by observers.

The native result must additionally match the locked Torch oracle byte for byte.
The independent real-valued result allows at most one target-word difference in
Torch's F32-intermediate path; this is not a tolerance for the native comparison.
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


def rounded(value, code):
    fraction, bias, infinity = format_of(code)
    if not value:
        return 0, None
    sign = 0x8000 if value < 0 else 0
    magnitude = abs(value)
    exponent = max(1 - bias, math.frexp(float(magnitude))[1] - 1)
    step = Decimal(2) ** (exponent - fraction)
    scaled = magnitude / step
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
    if not 0 <= result <= infinity:
        raise AssertionError((value, code, result))
    return sign | result, distance


@lru_cache(maxsize=None)
def exact_log(word, code):
    """Return independently rounded real log, or None for a NaN result."""
    _, _, infinity = format_of(code)
    magnitude = word & 0x7fff
    if magnitude > infinity:
        return None, None
    if magnitude == 0:
        return infinity | 0x8000, None
    if word & 0x8000:
        return None, None
    if magnitude == infinity:
        return infinity, None
    with localcontext() as context:
        context.prec = 160
        return rounded(exact_value(word, code).ln(), code)


@lru_cache(maxsize=None)
def midpoint_words(code):
    """Choose the sixteen nearest output midpoints without Torch observations."""
    _, _, infinity = format_of(code)
    rows = []
    for word in range(1, infinity):
        result, distance = exact_log(word, code)
        if distance is not None:
            rows.append((distance, word))
    return tuple(word for _, word in sorted(rows)[:16])


def boundary_words(code):
    fraction, bias, infinity = format_of(code)
    one = bias << fraction
    # Both signs of zero, subnormals, normal boundary, the cancellation point
    # around one, negative finite values, infinities and quiet/signaling NaNs.
    words = (0, 0x8000, 1, 0x8001, (1 << fraction) - 1, 1 << fraction,
             (1 << fraction) + 1, one - 2, one - 1, one, one + 1, one + 2,
             one | 0x8000, infinity - 1, infinity, infinity | 0x8000,
             infinity + 1, (infinity + 1) | 0x8000, 0x7fff, 0xffff)
    assert len(set(words)) == len(words) == 20
    return words


def check_output(input_raw, oracle_raw, code):
    if len(input_raw) != len(oracle_raw) or len(input_raw) % 2:
        raise ValueError("equal Half buffers required")
    fraction, _, infinity = format_of(code)
    quiet = 1 << (fraction - 1)
    checked, differences = 0, []
    for index, (input_word, observed) in enumerate(zip(
            struct.unpack("<" + "H" * (len(input_raw) // 2), input_raw),
            struct.unpack("<" + "H" * (len(oracle_raw) // 2), oracle_raw))):
        reference, _ = exact_log(input_word, code)
        checked += 1
        if reference is None:
            if (observed & 0x7fff) <= infinity or not observed & quiet:
                raise AssertionError((code, input_word, observed, "quiet NaN required"))
            continue
        if observed != reference:
            # Singularities, signed zeros and exact ln(1) must be exact.
            if reference & 0x7fff in (0, infinity):
                raise AssertionError((code, input_word, observed, reference))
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
        with localcontext() as context:
            context.prec = 160
            ln_two = exact_value(exact_log(two, code)[0], code)
        checks[str(code)] = {
            "signed_zero_to_negative_infinity": all(exact_log(w, code)[0] == infinity | 0x8000 for w in (0, 0x8000)),
            "positive_infinity": exact_log(infinity, code)[0] == infinity,
            "negative_infinity_to_nan": exact_log(infinity | 0x8000, code)[0] is None,
            "negative_finite_to_nan": exact_log(one | 0x8000, code)[0] is None,
            "input_nan_to_nan": exact_log(infinity + 1, code)[0] is None,
            "log_one_is_positive_zero": exact_log(one, code)[0] == 0,
            "log_two_bounds": Decimal("0.69") < ln_two < Decimal("0.70"),
            "one_neighbors_have_opposite_signs": bool(exact_log(one - 1, code)[0] & 0x8000)
                                                   and not exact_log(one + 1, code)[0] & 0x8000,
            "midpoint_input_count": len(midpoint_words(code)) == 16,
            "boundary_input_count": len(boundary_words(code)) == 20,
        }
    if not all(all(row.values()) for row in checks.values()):
        raise AssertionError(checks)
    return checks
