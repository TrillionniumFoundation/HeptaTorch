"""A priori binary64 comparison contract. This is not a numerical oracle."""
import struct

MASK = (1 << 64) - 1
SIGN = 1 << 63
FRACTION = (1 << 52) - 1
EXPONENT = 0x7ff0000000000000
CONTRACT = dict(schema="heptatorch.f64-sqrt-runtime2475.strict-comparison-contract.v1",
    nonzero_finite_max_ulp=0, any_zero_requires_exact_word=True,
    any_infinity_requires_exact_word=True, NaN_requires_both_NaN=True, NaN_actual_requires_quiet_bit=True,
    NaN_payload_and_sign_bitwise_differences_recorded_separately=True,
    dtype_shape_strides_offset_noAD_metadata_exact=True,
    original_input_and_entire_storage_exact_and_unchanged=True,
    result_fresh_and_survives_input_release=True,
    complete_generator_bytes_unchanged_and_all_handles_released=True,
    altered_after_observing_results=False)

def classification(bits):
    exponent, fraction = bits & EXPONENT, bits & FRACTION
    if exponent == EXPONENT:
        return "nan" if fraction else "infinity"
    return "zero" if bits & ~SIGN == 0 else "finite"

def ordered(bits):
    return (~bits) & MASK if bits & SIGN else bits | SIGN

def one(actual, expected):
    assert type(actual) is int and type(expected) is int and 0 <= actual <= MASK and 0 <= expected <= MASK
    ac, ec = classification(actual), classification(expected)
    both_nan = ac == ec == "nan"
    delta = abs(ordered(actual) - ordered(expected)) if ac in ("zero", "finite") and ec in ("zero", "finite") else None
    exact = actual == expected
    if "nan" in (ac, ec):
        accepted = both_nan and bool(actual & (1 << 51))
        reason = "quiet-NaN-classification" if accepted else "NaN-classification-or-quiet-bit-mismatch"
    elif "infinity" in (ac, ec):
        accepted, reason = exact, "infinity-exact" if exact else "infinity-mismatch"
    elif "zero" in (ac, ec):
        accepted, reason = exact, "zero-exact" if exact else "zero-word-mismatch"
    else:
        accepted, reason = exact, "finite-bitwise-exact" if exact else "finite-bitwise-mismatch"
    return dict(actual_word="%016x" % actual, expected_word="%016x" % expected,
        actual_class=ac, expected_class=ec, accepted=accepted, reason=reason,
        bitwise_equal=exact, ulp_distance=delta,
        NaN_sign_different=bool(both_nan and (actual ^ expected) & SIGN),
        NaN_payload_different=bool(both_nan and (actual ^ expected) & ((1 << 51) - 1)),
        NaN_quiet_bit_different=bool(both_nan and (actual ^ expected) & (1 << 51)))

def compare_bytes(actual, expected):
    assert len(actual) == len(expected) and len(actual) % 8 == 0
    pairs = zip(struct.unpack("<%dQ" % (len(actual) // 8), actual),
                struct.unpack("<%dQ" % (len(expected) // 8), expected))
    rows = [dict(index=i, **one(a, e)) for i, (a, e) in enumerate(pairs)]
    histogram, bitwise, reasons = {}, {"equal": 0, "different": 0}, {}
    for row in rows:
        if row["ulp_distance"] is not None:
            key = str(row["ulp_distance"])
            histogram[key] = histogram.get(key, 0) + 1
        bitwise["equal" if row["bitwise_equal"] else "different"] += 1
        reasons[row["reason"]] = reasons.get(row["reason"], 0) + 1
    return dict(elements=len(rows), accepted=all(r["accepted"] for r in rows),
        mismatches=[r["index"] for r in rows if not r["accepted"]], rows=rows,
        ulp_histogram=histogram, bitwise_histogram=bitwise, reason_histogram=reasons,
        NaN_sign_differences=sum(r["NaN_sign_different"] for r in rows),
        NaN_payload_differences=sum(r["NaN_payload_different"] for r in rows),
        NaN_quiet_bit_differences=sum(r["NaN_quiet_bit_different"] for r in rows))
