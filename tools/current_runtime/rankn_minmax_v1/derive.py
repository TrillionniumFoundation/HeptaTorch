"""Reversible specializations of the existing native binary and copy paths."""
import re

LAYOUT_NAMES = {
    "rankn_f32_binary_layout": "rankn_minmax_layout",
    "rankn_f32_binary_reorder": "rankn_minmax_reorder",
    "rankn_f32_binary_permutation": "rankn_minmax_permutation",
    "rankn_f32_binary_compare": "rankn_minmax_compare",
    "rankn_f32_binary_operand_compare": "rankn_minmax_operand_compare",
    "rankn_f32_binary_byte_stride": "rankn_minmax_byte_stride",
}


def need(condition, message):
    if not condition:
        raise ValueError(message)


def once(raw, old, new):
    need(raw.count(old) == 1, "one exact native specialization site: " + repr(old))
    return raw.replace(old, new, 1)


def rename(raw, mapping):
    pattern = rb"(?<![A-Za-z0-9_])(" + b"|".join(re.escape(name.encode()) for name in mapping) + rb")(?![A-Za-z0-9_])"
    return re.sub(pattern, lambda match: mapping[match[1].decode()].encode(), raw)


def specialize(functions):
    result = {}
    reverse = {value: key for key, value in LAYOUT_NAMES.items()}
    old_width = (b'  four:u64 = const() {"value":4}\n'
                 b'  bytes:u64 = int.mul.wrap(elements,four)\n')
    new_width = (b'  minmax_dtype:u64 = call(st_s,st_node) {"function":"tensor_dtype"}\n'
                 b'  minmax_width:u64 = call(minmax_dtype) {"function":"dtype_width"}\n'
                 b'  bytes:u64 = int.mul.wrap(elements,minmax_width)\n')
    for old_name, new_name in LAYOUT_NAMES.items():
        original = functions[old_name]
        body = rename(original, LAYOUT_NAMES)
        if old_name == "rankn_f32_binary_byte_stride":
            body = once(body, old_width, new_width)
            restored = once(body, new_width, old_width)
        else:
            restored = body
        need(rename(restored, reverse) == original, "complete binary-layout specialization inverse: " + old_name)
        result[new_name] = body
    original = functions["rankn_to_copy_tensor"]
    body = once(original, b"fn rankn_to_copy_tensor(", b"fn rankn_minmax_common_tensor(")
    old_layout = b'call(st_s,st_left,st_right,st_rank,st_shape,output_strides,st_action) {"function":"rankn_to_copy_layout"}'
    new_layout = b'call(st_s,st_left,st_right,st_rank,st_shape,output_strides) {"function":"rankn_minmax_layout"}'
    body = once(body, old_layout, new_layout)
    body = once(body, b'"function":"rankn_to_copy_fill"', b'"function":"rankn_minmax_fill"')
    restored = once(body, b'"function":"rankn_minmax_fill"', b'"function":"rankn_to_copy_fill"')
    restored = once(restored, new_layout, old_layout)
    restored = once(restored, b"fn rankn_minmax_common_tensor(", b"fn rankn_to_copy_tensor(")
    need(restored == original, "complete typed-copy constructor specialization inverse")
    result["rankn_minmax_common_tensor"] = body
    original = functions["rankn_to_copy_emit_response"]
    body = once(original, b"fn rankn_to_copy_emit_response(", b"fn rankn_minmax_emit_response(")
    body = once(body, b'{"value":60018}', b'{"value":60022}')
    restored = once(body, b'{"value":60022}', b'{"value":60018}')
    restored = once(restored, b"fn rankn_minmax_emit_response(", b"fn rankn_to_copy_emit_response(")
    need(restored == original, "complete typed response specialization inverse")
    result["rankn_minmax_emit_response"] = body
    return result
