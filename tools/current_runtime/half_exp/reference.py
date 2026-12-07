"""Independent Decimal exponential and exact rounding for both Half formats.

This module is an observer only. Native output must separately match the
locked Torch oracle byte for byte, including its intermediate F32 rounding.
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
def exact_exp(word, code):
    """Return independently rounded real exp and its midpoint distance."""
    fraction, bias, infinity = format_of(code)
    magnitude = word & 0x7fff
    if magnitude > infinity:
        return None, None
    if magnitude == infinity:
        return (0 if word & 0x8000 else infinity), None
    one = bias << fraction
    with localcontext() as context:
        context.prec = 100
        x = exact_value(word, code)
        # Strictly beyond both output formats' overflow/underflow ranges.
        if x > 100:
            return infinity, None
        if x < -120:
            return 0, None
        if abs(x) < Decimal(2) ** -20:
            return one, None
        value = x.exp()
        exponent = max(1 - bias, math.frexp(float(value))[1] - 1)
        step = Decimal(2) ** (exponent - fraction)
        scaled = value / step
        integer = int(scaled.to_integral_value(rounding=ROUND_HALF_EVEN))
        distance = abs(scaled - Decimal(int(scaled)) - Decimal("0.5"))
        if exponent == 1 - bias and integer < 1 << fraction:
            return integer, distance
        if integer == 1 << (fraction + 1):
            integer >>= 1
            exponent += 1
        if exponent > bias:
            return infinity, None
        result = ((exponent + bias) << fraction) + integer - (1 << fraction)
        if not 0 <= result <= infinity:
            raise AssertionError((word, code, result))
        return result, distance


@lru_cache(maxsize=None)
def midpoint_words(code):
    """Select the sixteen closest finite inputs without consulting Torch."""
    _, _, infinity = format_of(code)
    rows = []
    for word in range(65536):
        if (word & 0x7fff) >= infinity:
            continue
        result, distance = exact_exp(word, code)
        if distance is not None and result not in (0, infinity):
            rows.append((distance, word))
    return tuple(word for _, word in sorted(rows)[:16])


@lru_cache(maxsize=None)
def boundary_words(code):
    """Inputs around target underflow, normal transition and overflow."""
    fraction, bias, infinity = format_of(code)
    with localcontext() as context:
        context.prec = 100
        two = Decimal(2)
        max_finite = (two - two ** -fraction) * two ** bias
        outputs = (
            two ** (-bias - fraction),
            two ** (1 - bias - fraction),
            two ** (1 - bias),
            max_finite,
            max_finite + two ** (bias - fraction - 1),
        )
        thresholds = [value.ln() for value in outputs]
        candidates = [(word, exact_value(word, code)) for word in range(65536)
                      if (word & 0x7fff) < infinity]
        chosen = {0, 1, 0x8000, 0x8001, infinity, infinity | 0x8000}
        for threshold in thresholds:
            closest = min(candidates, key=lambda row: abs(row[1] - threshold))[0]
            chosen.update(word for word in range(max(0, closest - 2), min(65536, closest + 3))
                          if (word & 0x7fff) < infinity)
        return tuple(sorted(chosen))


def check_output(input_raw, oracle_raw, code):
    if len(input_raw) != len(oracle_raw) or len(input_raw) % 2:
        raise ValueError("equal Half buffers required")
    checked, differences = 0, []
    for index, (input_word, observed) in enumerate(zip(
            struct.unpack("<" + "H" * (len(input_raw) // 2), input_raw),
            struct.unpack("<" + "H" * (len(oracle_raw) // 2), oracle_raw))):
        reference, _ = exact_exp(input_word, code)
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
        one = bias << fraction
        checks[str(code)] = {
            "signed_zero": all(exact_exp(word, code)[0] == one for word in (0, 0x8000)),
            "positive_infinity": exact_exp(infinity, code)[0] == infinity,
            "negative_infinity": exact_exp(infinity | 0x8000, code)[0] == 0,
            "nan_is_not_a_real_number": exact_exp(infinity + 1, code)[0] is None,
            "exact_dyadic_one": exact_value(one, code) == 1,
            "midpoint_input_count": len(midpoint_words(code)) == 16,
            "e_between_two_and_three": exact_value(exact_exp(one, code)[0], code) > 2
                                      and exact_value(exact_exp(one, code)[0], code) < 3,
        }
    if not all(all(row.values()) for row in checks.values()):
        raise AssertionError(checks)
    return checks
