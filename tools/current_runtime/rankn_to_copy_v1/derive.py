"""Exact specializations of the native clone constructor and scalar conversion."""
import re


def once(raw, before, after):
    if raw.count(before) != 1:
        raise ValueError("one exact native specialization site: " + repr(before))
    return raw.replace(before, after, 1)


def append_target(body):
    """Carry a distinct target dtype through every explicit constructor block."""
    output, target = [], None
    for line in body.splitlines(keepends=True):
        if line.startswith(b"fn "):
            line = once(line, b"action:u64)", b"action:u64,to_target_start:u64)")
        elif line.startswith(b"block "):
            match = re.fullmatch(rb"block ([A-Za-z0-9_]+)\(([^\n]*)\)\n", line)
            if match is None:
                raise ValueError("explicit inherited block")
            target = b"to_target_" + match[1]
            parameters = match[2] + (b"," if match[2] else b"") + target + b":u64"
            line = b"block " + match[1] + b"(" + parameters + b")\n"
        elif line.lstrip().startswith((b"jump ", b"branch ")):
            if target is None:
                raise ValueError("constructor edge requires its source block")
            line = re.sub(rb"([A-Za-z0-9_]+)\(([^()]*)\)",
                          lambda m: m[1] + b"(" + m[2] + (b"," if m[2] else b"") + target + b")", line)
        output.append(line)
    return b"".join(output)


def specialize(functions):
    raw = functions["rankn_clone_common_tensor"]
    raw = once(raw, b"fn rankn_clone_common_tensor(", b"fn rankn_to_copy_tensor(")
    raw = raw.replace(b'"function":"rankn_views_admit"', b'"function":"rankn_index_select_admit"')
    raw = append_target(raw)
    raw = once(raw, b'  dtype:u64 = call(de_s,de_left) {"function":"tensor_dtype"}\n', b'')
    raw = once(raw, b'call(de_s,dtype,de_rank,de_count,de_count,de_zero,de_geo,de_hold,de_zero)',
                    b'call(de_s,to_target_descriptor,de_rank,de_count,de_count,de_zero,de_geo,de_hold,de_zero)')
    raw = once(raw, b'call(st_s,st_left,st_right,st_rank,st_shape,output_strides) {"function":"rankn_clone_common_layout"}',
                    b'call(st_s,st_left,st_right,st_rank,st_shape,output_strides,st_action) {"function":"rankn_to_copy_layout"}')
    raw = once(raw, b'"function":"rankn_clone_common_fill"', b'"function":"rankn_to_copy_fill"')
    result = {"rankn_to_copy_tensor": raw}
    raw = once(functions["rankn_clone_common_emit_response"], b"fn rankn_clone_common_emit_response(",
               b"fn rankn_to_copy_emit_response(")
    result["rankn_to_copy_emit_response"] = once(raw, b'{"value":185}', b'{"value":60018}')
    raw = once(functions["scalar_float_fill_f64_to_i64"], b"fn scalar_float_fill_f64_to_i64(",
               b"fn rankn_to_copy_f64_to_i64(")
    result["rankn_to_copy_f64_to_i64"] = once(raw,
        b'  re_error:u64 = const() {"value":7}\n'
        b'  refusal:u64 = call(re_s,re_error) {"function":"terror"}\n'
        b'  ret(refusal)\n',
        b'  out_of_range:u64 = const() {"value":9223372036854775808}\n'
        b'  ret(out_of_range)\n')
    return result
