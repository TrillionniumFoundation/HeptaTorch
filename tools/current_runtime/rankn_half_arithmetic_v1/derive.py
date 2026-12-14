"""Checked whole-body specializations for rank-N reduced floating arithmetic.

Only source composition happens in Python. All tensor calculations, shape
iteration, allocation, storage and state changes are performed by HIA.
"""
import re

COMMON = (
    "previous_command", "source_stride", "stride", "is_scalar", "inner_extent", "inner_stride",
    "position", "priority", "value", "load", "fill",
)
ADDED = tuple("rankn_half_arithmetic_" + s for s in COMMON) + tuple(
    "rankn_" + dtype + "_arithmetic_" + suffix
    for dtype in ("f16", "bf16") for suffix in ("command", "tensor", "emit_response")
)


def once(raw, old, new):
    if raw.count(old) != 1:
        raise ValueError("one exact whole-body specialization: " + repr(old))
    return raw.replace(old, new, 1)


def symbols(raw, replacements):
    expression = rb"\b(?:" + b"|".join(re.escape(k.encode()) for k in replacements) + rb")\b"
    return re.sub(expression, lambda m: replacements[m[0].decode()].encode(), raw)


def derive(parent):
    result = {}
    prefix = "rankn_half_arithmetic_"
    result[prefix + "previous_command"] = once(
        parent["command"], b"fn command(", b"fn rankn_half_arithmetic_previous_command("
    )
    stride = parent["rankn_half_compare_byte_stride"]
    stride = once(stride, b"fn rankn_half_compare_byte_stride(",
                  b"fn rankn_half_arithmetic_source_stride(")
    stride = once(stride,
        b'  four:u64 = const() {"value":2}\n  bytes:u64 = int.mul.wrap(elements,four)\n  ret(bytes)',
        b"  ret(elements)")
    # The public helper takes output/source node IDs. Its element strides do not
    # multiply by dtype width and therefore retain the original u64 geometry.
    wrapper = (
        'fn rankn_half_arithmetic_stride(s:mutbuf,output:u64,input:u64,axis:u64) -> (u64) effects(read,write,trap) entry(start)\n'
        'block start(s:mutbuf,output:u64,input:u64,axis:u64)\n'
        '  p:u64 = call(s,output) {"function":"dptr"}\n'
        '  rank:u64 = call(s,p) {"function":"getw"}\n'
        '  shape:u64 = call(s,output) {"function":"rankn_shape_base"}\n'
        '  value:u64 = call(s,input,rank,shape,axis) {"function":"rankn_half_arithmetic_source_stride"}\n'
        '  ret(value)\nend\n'
    ).encode()
    result[prefix + "source_stride"] = stride
    result[prefix + "stride"] = wrapper

    scalar = once(parent["half_mul_is_scalar"], b"fn half_mul_is_scalar(",
                  b"fn rankn_half_arithmetic_is_scalar(")
    scalar = once(scalar, b"jump loop(s,p,rank,zero)", b"jump loop(s,input,rank,zero)")
    scalar = once(scalar,
        b'  sizes2:u64 = const() {"value":96}\n  strides2:u64 = const() {"value":128}\n'
        b"  sp2:u64 = int.add.wrap(p2,sizes2)\n  dp2:u64 = int.add.wrap(p2,strides2)",
        b'  sp2:u64 = call(s2,p2) {"function":"rankn_shape_base"}\n'
        b'  dp2:u64 = call(s2,p2) {"function":"rankn_stride_base"}')
    result[prefix + "is_scalar"] = scalar

    extent = once(parent["half_mul_inner_extent"], b"fn half_mul_inner_extent(",
                  b"fn rankn_half_arithmetic_inner_extent(")
    extent = once(extent,
        b'  lp:u64 = call(s,left) {"function":"dptr"}\n  rp:u64 = call(s,right) {"function":"dptr"}\n',
        b"")
    extent = once(extent, b"jump search(s,yp,lp,rp,rank,scalar_right,one,zero,zero,zero)",
                  b"jump search(s,result,left,right,rank,scalar_right,one,zero,zero,zero)")
    extent = once(extent,
        b'  sizes2:u64 = const() {"value":96}\n  strides2:u64 = const() {"value":128}\n'
        b"  sp2:u64 = int.add.wrap(y2,sizes2)\n  dp2:u64 = int.add.wrap(y2,strides2)",
        b'  sp2:u64 = call(s2,y2) {"function":"rankn_shape_base"}\n'
        b'  dp2:u64 = call(s2,y2) {"function":"rankn_stride_base"}')
    extent = extent.replace(b'"function":"dist_probability_stride"', b'"function":"rankn_half_arithmetic_stride"')
    result[prefix + "inner_extent"] = extent

    inner = once(parent["half_mul_inner_stride"], b"fn half_mul_inner_stride(",
                 b"fn rankn_half_arithmetic_inner_stride(")
    inner = once(inner, b'  xp:u64 = call(s,input) {"function":"dptr"}\n', b"")
    inner = once(inner, b"jump loop(s,yp,xp,rank,zero)", b"jump loop(s,result,input,rank,zero)")
    inner = once(inner,
        b'  sizes2:u64 = const() {"value":96}\n  strides2:u64 = const() {"value":128}\n'
        b"  sp2:u64 = int.add.wrap(y2,sizes2)\n  dp2:u64 = int.add.wrap(y2,strides2)",
        b'  sp2:u64 = call(s2,y2) {"function":"rankn_shape_base"}\n'
        b'  dp2:u64 = call(s2,y2) {"function":"rankn_stride_base"}')
    inner = inner.replace(b'"function":"dist_probability_stride"', b'"function":"rankn_half_arithmetic_stride"')
    result[prefix + "inner_stride"] = inner

    for dtype, code, opcode in (("f16", 5, 183), ("bf16", 6, 184)):
        target = "rankn_" + dtype + "_arithmetic_"
        mapping = {"rankn_f32_binary_" + suffix: target + suffix
                   for suffix in ("command", "tensor", "emit_response")}
        mapping.update({
            "rankn_f32_binary_admit": "rankn_" + dtype + "_compare_admit",
            "rankn_f32_binary_fill": prefix + "fill",
            "rankn_f32_binary_layout": "rankn_half_compare_binary_layout",
        })
        for suffix in ("command", "tensor", "emit_response"):
            body = symbols(parent["rankn_f32_binary_" + suffix], mapping)
            if suffix == "command":
                body = once(body, b'ac_three:u64 = const() {"value":3}', b'ac_three:u64 = const() {"value":4}')
            elif suffix == "tensor":
                body = once(body, b'dtype:u64 = const() {"value":0}',
                            ('dtype:u64 = const() {"value":' + str(code) + '}').encode())
            else:
                body = once(body, b'const() {"value":164}', ('const() {"value":' + str(opcode) + '}').encode())
            result[target + suffix] = body
    return result


def dispatch(parent):
    result = symbols(parent["command"], {
        "rankn_f16_unary_command": "rankn_f16_arithmetic_command",
        "rankn_bf16_unary_command": "rankn_bf16_arithmetic_command",
        "rankn_half_unary_previous_command": "rankn_half_arithmetic_previous_command",
    })
    result = once(result, b'const() {"value":181}', b'const() {"value":183}')
    return once(result, b'const() {"value":182}', b'const() {"value":184}')

