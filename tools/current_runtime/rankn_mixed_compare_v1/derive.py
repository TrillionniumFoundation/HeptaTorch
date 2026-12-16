"""Whole-body native specializations, each with an exact complete inverse."""
import re

PREFIX = "rankn_mixed_compare_"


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
        ("rankn_to_copy_tensor", PREFIX + "copy_tensor",
         {"rankn_index_select_admit": PREFIX + "admit"}, []),
        ("rankn_f32_compare_tensor", PREFIX + "common_tensor",
         {"rankn_f32_binary_admit": PREFIX + "admit", "rankn_f32_compare_layout": "rankn_minmax_layout",
          "rankn_f32_compare_fill": PREFIX + "fill"}, []),
        ("rankn_minmax_cast", PREFIX + "cast", {"rankn_to_copy_tensor": PREFIX + "copy_tensor"}, []),
        ("rankn_minmax_tensor", PREFIX + "tensor",
         {"rankn_index_select_admit": PREFIX + "admit", "rankn_minmax_cast": PREFIX + "cast",
          "rankn_minmax_common_tensor": PREFIX + "common_tensor"},
         [(b'call(v38,v43,v44,v41,v42) {"function":"rankn_mixed_compare_common_tensor"}',
           b'call(v38,v43,v44,v41) {"function":"rankn_mixed_compare_common_tensor"}')]),
        ("rankn_minmax_fill", PREFIX + "fill", {"rankn_minmax_value": PREFIX + "value"},
         [(b'v9:u64 = call(v0,v3) {"function":"tensor_dtype"}', b'v9:u64 = call(v0,v1) {"function":"tensor_dtype"}'),
          (b'v11:u64 = call(v0,v1,v2,v3) {"function":"rankn_minmax_run"}', b'v11:u64 = const() {"value":0}'),
          (b'v74:u64 = int.mul.wrap(v73,v50)', b'v74:u64 = int.mul.wrap(v73,v56)'),
          (b'call(v43,v75,v50,v79) {"function":"typed_store"}', b'call(v43,v75,v56,v79) {"function":"typed_store"}')]),
        ("rankn_minmax_emit_response", PREFIX + "emit_response", {}, [(b'{"value":60022}', b'{"value":60023}')]),
        ("rankn_f32_compare_command", PREFIX + "command",
         {"rankn_f32_compare_tensor": PREFIX + "tensor", "rankn_f32_compare_emit_response": PREFIX + "emit_response"}, []),
    ]


def specialize(functions):
    return {new: rewrite(functions[old], {old: new, **mapping}, changes)
            for old, new, mapping, changes in recipes()}


def wrapper(previous):
    return rewrite(previous, {
        "rankn_minmax_command": PREFIX + "command",
        "rankn_minmax_previous_command": PREFIX + "previous_command",
    }, [(b'{"value":60022}', b'{"value":60023}')])
