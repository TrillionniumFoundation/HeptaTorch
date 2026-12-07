"""Independent real sigmoid and dyadic rounding, used only by observers.

The native kernel has no dependency on this file. Exact native/Torch byte
equality remains a separate mandatory comparison. This observer records the
rounding through F32 and the finite negative inputs whose intermediate F32
exponential overflows in the pinned upstream expression.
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
def exact_sigmoid(word, code):
    """Correctly round the real function and report distance from a midpoint."""
    fraction, bias, infinity = format_of(code)
    magnitude = word & 0x7fff
    if magnitude > infinity:
        return None, None
    one_word = bias << fraction
    if magnitude == infinity:
        return (0 if word & 0x8000 else one_word), None
    with localcontext() as context:
        context.prec = 100
        x = exact_value(word, code)
        # These bounds are strictly outside both target rounding ranges.
        if x > 100:
            return one_word, None
        if x < -120:
            return 0, None
        if abs(x) < Decimal(2) ** -20:
            return (bias - 1) << fraction, None
        value = Decimal(1) / (Decimal(1) + (-x).exp())
        emin = 1 - bias
        exponent = max(emin, math.frexp(float(value))[1] - 1)
        step = Decimal(2) ** (exponent - fraction)
        scaled = value / step
        integer = int(scaled.to_integral_value(rounding=ROUND_HALF_EVEN))
        lower = int(scaled)
        midpoint_distance = abs(scaled - Decimal(lower) - Decimal("0.5"))
        if exponent == emin and integer < (1 << fraction):
            return integer, midpoint_distance
        if integer == 1 << (fraction + 1):
            integer >>= 1
            exponent += 1
        result = ((exponent + bias) << fraction) + integer - (1 << fraction)
        if not 0 <= result <= one_word:
            raise AssertionError((word, code, result))
        return result, midpoint_distance


@lru_cache(maxsize=None)
def intermediate_overflow_boundary():
    with localcontext() as context:
        context.prec = 100
        two = Decimal(2)
        return -((two - two ** -24) * two ** 127).ln()


@lru_cache(maxsize=None)
def midpoint_words(code):
    """Choose the nearest sixteen input words without observing Torch."""
    fraction, bias, infinity = format_of(code)
    rows = []
    for word in range(65536):
        if (word & 0x7fff) >= infinity:
            continue
        result, distance = exact_sigmoid(word, code)
        if distance is not None and result not in (0, bias << fraction):
            rows.append((distance, word))
    return tuple(word for _, word in sorted(rows)[:16])


@lru_cache(maxsize=None)
def boundary_words(code):
    """Input neighbors of real range boundaries and F32 exp overflow."""
    fraction, bias, infinity = format_of(code)
    with localcontext() as context:
        context.prec = 100
        two = Decimal(2)
        half = Decimal("0.5")
        outputs = (
            two ** (1 - bias),
            two ** (1 - bias - fraction),
            two ** (-bias - fraction),
            half - two ** (-fraction - 3),
            half + two ** (-fraction - 2),
            Decimal(1) - two ** (-fraction - 2),
        )
        thresholds = [(value / (Decimal(1) - value)).ln() for value in outputs]
        thresholds.append(intermediate_overflow_boundary())
        candidates = [(word, exact_value(word, code)) for word in range(65536)
                      if (word & 0x7fff) < infinity]
        chosen = set()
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
        reference, _ = exact_sigmoid(input_word, code)
        if reference is None:
            continue
        checked += 1
        if observed != reference:
            error = abs(observed - reference)
            overflow = (code == 6 and observed == 0 and
                        exact_value(input_word, code) < intermediate_overflow_boundary())
            if error > 1 and not overflow:
                raise AssertionError((code, input_word, observed, reference))
            differences.append({"position": index, "input": input_word,
                                "torch": observed, "correctly_rounded": reference,
                                "target_word_distance": error,
                                "intermediate_f32_exp_overflow": overflow})
    return checked, differences


def self_check():
    checks = {}
    for code in (5, 6):
        fraction, bias, infinity = format_of(code)
        one = bias << fraction
        half = (bias - 1) << fraction
        checks[str(code)] = {
            "signed_zero": all(exact_sigmoid(word, code)[0] == half for word in (0, 0x8000)),
            "positive_infinity": exact_sigmoid(infinity, code)[0] == one,
            "negative_infinity": exact_sigmoid(infinity | 0x8000, code)[0] == 0,
            "nan_is_not_a_real_number": exact_sigmoid(infinity + 1, code)[0] is None,
            "exact_dyadic_one": exact_value(one, code) == 1,
            "midpoint_input_count": len(midpoint_words(code)) == 16,
            "finite_result_in_unit_interval": 0 < exact_sigmoid(one, code)[0] < one,
        }
    checks["f32_intermediate"] = {
        "overflow_boundary": Decimal(-89) < intermediate_overflow_boundary() < Decimal(-88),
        "real_bf16_sigmoid_at_negative_89_is_nonzero": exact_sigmoid(0xc2b2, 6)[0] > 0,
    }
    if not all(all(row.values()) for row in checks.values()):
        raise AssertionError(checks)
    return checks
