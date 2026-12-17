"""Whole-body native specializations, each with an exact complete inverse."""
import re

PREFIX = "rankn_logical_binary_"


def need(condition, message):
    if not condition:
        raise ValueError(message)


def tokens(raw, mapping):
    return re.sub(rb"\b[A-Za-z_][A-Za-z0-9_]*\b", lambda m: mapping.get(m[0].decode(), m[0].decode()).encode(), raw)


def rewrite(original, mapping, changes=()):
    need(len(set(mapping.values())) == len(mapping), "bijective native token substitution")
    current = tokens(original, mapping)
    for before, after in changes:
        need(current.count(before) == 1, "one whole native substitution site")
        current = current.replace(before, after, 1)
    inverse = current
    for before, after in reversed(changes):
        need(inverse.count(after) == 1, "one complete inverse substitution site")
        inverse = inverse.replace(after, before, 1)
    inverse = tokens(inverse, {value: key for key, value in mapping.items()})
    need(inverse == original, "every byte of the complete native template restores")
    return current


def recipes():
    return [
        ("rankn_mixed_compare_common_tensor", PREFIX + "common_tensor",
         {"rankn_mixed_compare_fill": PREFIX + "fill"}, []),
        ("rankn_mixed_compare_tensor", PREFIX + "tensor",
         {"rankn_mixed_compare_common_tensor": PREFIX + "common_tensor"}, []),
        ("rankn_mixed_compare_fill", PREFIX + "fill", {"rankn_mixed_compare_value": PREFIX + "value"}, []),
        ("rankn_mixed_compare_emit_response", PREFIX + "emit_response", {}, [(b'{"value":60023}', b'{"value":60024}')]),
        ("rankn_mixed_compare_command", PREFIX + "command",
         {"rankn_mixed_compare_tensor": PREFIX + "tensor", "rankn_mixed_compare_emit_response": PREFIX + "emit_response",
          "ac_six": "ac_three"},
         [(b'ac_three:u64 = const() {"value":6}', b'ac_three:u64 = const() {"value":3}')]),
    ]


def specialize(functions):
    return {new: rewrite(functions[old], {old: new, **mapping}, changes)
            for old, new, mapping, changes in recipes()}


def wrapper(previous):
    return rewrite(previous, {
        "rankn_mixed_compare_command": PREFIX + "command",
        "rankn_mixed_compare_previous_command": PREFIX + "previous_command",
    }, [(b'{"value":60023}', b'{"value":60024}')])
