"""Specialize complete binary plumbing; only HIA word operations set signs."""
import re

SUFFIXES = ("emit_response", "command", "tensor", "fill")
ADDED = ("rankn_float_copysign_previous_command", "rankn_float_copysign_value", *(
    "rankn_" + dtype + "_copysign_" + suffix
    for dtype in ("f32", "f64") for suffix in SUFFIXES
))


def once(raw, old, new):
    if raw.count(old) != 1:
        raise ValueError("one complete copysign specialization site: " + repr(old))
    return raw.replace(old, new, 1)


def value():
    # Three word instructions plus return. XOR selects only the differing sign
    # bit; every magnitude/exponent/payload bit stays exactly as in left.
    return b'''fn rankn_float_copysign_value(left:u64,right:u64,sign_mask:u64) -> (u64) effects(read,write,trap) entry(start)
block start(left:u64,right:u64,sign_mask:u64)
  differing:u64 = bit.xor(left,right)
  sign_change:u64 = bit.and(differing,sign_mask)
  result:u64 = bit.xor(left,sign_change)
  ret(result)
end
'''


def specialize(original):
    result = {
        ADDED[0]: once(original["command"], b"fn command(",
                      b"fn rankn_float_copysign_previous_command("),
        ADDED[1]: value(),
    }
    for dtype, opcode, prior, sign in (("f32", 175, 164, 1 << 31), ("f64", 176, 165, 1 << 63)):
        old, new = "rankn_" + dtype + "_binary_", "rankn_" + dtype + "_copysign_"
        for suffix in SUFFIXES:
            raw = original[old + suffix]
            # Rename only these four wrappers; admit, layout, capacity and
            # storage helpers remain complete unchanged parent functions.
            for renamed in SUFFIXES:
                raw = raw.replace((old + renamed).encode(), (new + renamed).encode())
            if suffix == "emit_response":
                raw = once(raw, ('const() {"value":' + str(prior) + '}').encode(),
                           ('const() {"value":' + str(opcode) + '}').encode())
            elif suffix == "command":
                raw = once(raw, b'ac_three:u64 = const() {"value":3}',
                           b'ac_three:u64 = const() {"value":1}')
            elif suffix == "fill":
                pattern = rb'  combined:u64 = call\(el_action,left_word,right_word\) \{"function":"[^"]+"\}\n'
                matches = list(re.finditer(pattern, raw))
                if len(matches) != 1:
                    raise ValueError("one inherited binary arithmetic call: " + dtype)
                replacement = ('  sign_mask:u64 = const() {"value":' + str(sign) + '}\n'
                    '  combined:u64 = call(left_word,right_word,sign_mask) {"function":"rankn_float_copysign_value"}\n').encode()
                raw = once(raw, matches[0][0], replacement)
            result[new + suffix] = raw
    return result


def dispatch(original):
    raw = original["command"].replace(b"_classify_", b"_copysign_")
    raw = once(raw, b'const() {"value":173}', b'const() {"value":175}')
    return once(raw, b'const() {"value":174}', b'const() {"value":176}')
