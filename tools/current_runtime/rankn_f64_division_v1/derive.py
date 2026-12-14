"""Complete-body admission for the additive binary64 true-division route.

Only the outer dispatcher changes in the entire 1539-function parent. Five
new functions are exact transformations of parent bodies; one explicit HIA
function supplies the observed x86 binary64 nonfinite result convention.
This Python file authors/adjudicates sources and does not compute tensors.
"""

SUFFIXES = ("previous_command", "emit_response", "command", "fill", "tensor")
DERIVED = tuple("rankn_f64_division_" + suffix for suffix in SUFFIXES)
VALUE_NAME = "rankn_f64_division_value"
ADDED = DERIVED + (VALUE_NAME,)


def replace_once(raw, old, new):
    if raw.count(old) != 1:
        raise ValueError("one complete fixed derivation site: " + repr(old))
    return raw.replace(old, new, 1)


def derive(parent):
    result = {}
    mapping = {"rankn_f64_binary_" + suffix: "rankn_f64_division_" + suffix
               for suffix in SUFFIXES if suffix != "previous_command"}
    for suffix in SUFFIXES:
        old = "command" if suffix == "previous_command" else "rankn_f64_binary_" + suffix
        name = "rankn_f64_division_" + suffix
        raw = replace_once(parent[old], ("fn " + old + "(").encode(), ("fn " + name + "(").encode())
        if suffix == "previous_command":
            result[name] = raw
            continue
        for source, destination in mapping.items():
            raw = raw.replace(('"function":"' + source + '"').encode(),
                              ('"function":"' + destination + '"').encode())
        if suffix == "emit_response":
            raw = replace_once(raw, b'const() {"value":165}', b'const() {"value":166}')
        elif suffix == "command":
            raw = replace_once(raw, b'ac_three:u64 = const() {"value":3}', b'ac_ceiling:u64 = const() {"value":1}')
            raw = replace_once(raw, b'compare.le(operation,ac_three)', b'compare.le(operation,ac_ceiling)')
        elif suffix == "fill":
            raw = replace_once(raw, b'call(el_action,left_word,right_word) {"function":"f64_scalar_binary"}',
                               b'call(left_word,right_word) {"function":"rankn_f64_division_value"}')
        result[name] = raw
    return result


def dispatch(parent):
    raw = replace_once(parent["command"], b'const() {"value":165}', b'const() {"value":166}')
    raw = replace_once(raw, b'"function":"rankn_f64_binary_command"', b'"function":"rankn_f64_division_command"')
    return replace_once(raw, b'"function":"rankn_f64_binary_previous_command"',
                        b'"function":"rankn_f64_division_previous_command"')
