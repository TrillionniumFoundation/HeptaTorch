"""Specialize the complete1660 unary plumbing for rank-N CPU ReLU.

This file authors and checks explicit HIA. All Tensor computation executes in
the generated native image; Python is not part of the production runtime.
"""
import re

DTYPES = (("f32", 0, 186), ("f64", 4, 187), ("f16", 5, 188), ("bf16", 6, 189))
SUFFIXES = ("value", "fill", "tensor", "command", "emit_response")
ADDED = ("rankn_relu_previous_command",) + tuple(
    "rankn_" + dtype + "_relu_" + suffix
    for dtype, _, _ in DTYPES for suffix in SUFFIXES)


def once(raw, old, new):
    if raw.count(old) != 1:
        raise ValueError("one exact ReLU specialization site: " + repr(old))
    return raw.replace(old, new, 1)


def symbols(raw, mapping):
    return re.sub(rb"\b(?:" + b"|".join(re.escape(k.encode()) for k in mapping) + rb")\b",
                  lambda match: mapping[match[0].decode()].encode(), raw)


def value(dtype):
    reduced = dtype in ("f16", "bf16")
    bits = 16 if reduced else 32 if dtype == "f32" else 64
    sign = 1 << (bits - 1)
    infinity = {"f16": 0x7c00, "bf16": 0x7f80,
                "f32": 0x7f800000, "f64": 0x7ff0000000000000}[dtype]
    args = "action:u64,word:u64" + (",scalar:u64" if reduced else "")
    first = "" if not reduced else '''  zero_mode:u64 = const() {"value":0}
  vector_path:bool = compare.eq(scalar,zero_mode)
  vector_nan:bool = bool.and(is_nan,vector_path)
  branch vector_nan vector_nan_result(word) clamp(word,magnitude,sign_bit,is_nan)
block vector_nan_result(vn_word:u64)
'''
    if reduced:
        first += ('  quiet:u64 = const() {"value":512}\n'
                  '  nan_result:u64 = bit.or(vn_word,quiet)\n' if dtype == "f16"
                  else '  nan_result:u64 = const() {"value":65535}\n')
        first += '''  ret(nan_result)
block clamp(cl_word:u64,cl_magnitude:u64,cl_sign:u64,cl_nan:bool)
'''
        word, magnitude, sign_name, nan = "cl_word", "cl_magnitude", "cl_sign", "cl_nan"
    else:
        word, magnitude, sign_name, nan = "word", "magnitude", "sign_bit", "is_nan"
    return f'''fn rankn_{dtype}_relu_value({args}) -> (u64) effects(read,write,trap) entry(start)
block start({args})
  sign_mask:u64 = const() {{"value":{sign}}}
  magnitude_mask:u64 = const() {{"value":{sign - 1}}}
  magnitude:u64 = bit.and(word,magnitude_mask)
  sign_bit:u64 = bit.and(word,sign_mask)
  infinity:u64 = const() {{"value":{infinity}}}
  is_nan:bool = compare.gt(magnitude,infinity)
{first}  zero:u64 = const() {{"value":0}}
  negative:bool = compare.ne({sign_name},zero)
  nonzero:bool = compare.ne({magnitude},zero)
  negative_nonzero:bool = bool.and(negative,nonzero)
  not_nan:bool = bool.not({nan})
  clamp_negative:bool = bool.and(negative_nonzero,not_nan)
  result:u64 = select(clamp_negative,zero,{word})
  ret(result)
end
'''.encode()


def specialize(parent):
    result = {ADDED[0]: once(parent["command"], b"fn command(",
                            b"fn rankn_relu_previous_command(")}
    for dtype, _, opcode in DTYPES:
        old, new = "rankn_" + dtype + "_unary_", "rankn_" + dtype + "_relu_"
        mapping = {old + suffix: new + suffix for suffix in SUFFIXES}
        for suffix in SUFFIXES:
            raw = symbols(parent[old + suffix], mapping)
            if suffix == "value":
                raw = value(dtype)
            elif suffix == "command":
                raw = once(raw, b'ac_three:u64 = const() {"value":3}',
                           b'ac_ceiling:u64 = const() {"value":1}')
                raw = once(raw, b"compare.le(operation,ac_three)",
                           b"compare.le(operation,ac_ceiling)")
            elif suffix == "emit_response":
                predecessor = {"f32":169, "f64":170, "f16":181, "bf16":182}[dtype]
                raw = once(raw, ('const() {"value":%d}' % predecessor).encode(),
                           ('const() {"value":%d}' % opcode).encode())
            result[new + suffix] = raw
    if tuple(result) != ADDED:
        raise ValueError("complete ordered ReLU function inventory")
    return result


def dispatch(parent):
    # Preserve the entire parent dispatcher in ADDED[0]. Every other opcode
    # reaches it with the six original arguments and no intervening effects.
    signature = "r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64"
    out = [f"fn command({signature}) -> (u64) effects(read,write,trap) entry(start)",
           f"block start({signature})",
           '  opcode:u64 = call(r,rec) {"function":"getr"}',
           "  jump gate0(r,o,s,rec,at,floor,opcode)"]
    for index, (dtype, _, opcode) in enumerate(DTYPES):
        prefix = f"g{index}_"
        names = [prefix + n for n in ("r","o","s","rec","at","floor","opcode")]
        types = ("readbuf","mutbuf","mutbuf","u64","u64","u64","u64")
        out += [f"block gate{index}(" + ",".join(n+":"+t for n,t in zip(names,types)) + ")",
                f'  opcode{index}:u64 = const() {{"value":{opcode}}}',
                f"  selected{index}:bool = compare.eq({names[-1]},opcode{index})"]
        fallback = f"gate{index+1}("+",".join(names)+")" if index+1 < len(DTYPES) else "previous("+",".join(names[:-1])+")"
        out += [f"  branch selected{index} call{index}("+",".join(names[:-1])+") "+fallback]
        cnames = [f"c{index}_"+n for n in ("r","o","s","rec","at","floor")]
        out += [f"block call{index}("+",".join(n+":"+t for n,t in zip(cnames,types[:-1]))+")",
                f'  result{index}:u64 = call('+",".join(cnames)+f') {{"function":"rankn_{dtype}_relu_command"}}',
                f"  ret(result{index})"]
    out += ["block previous(pr:readbuf,po:mutbuf,ps:mutbuf,prec:u64,pat:u64,pfloor:u64)",
            '  prior:u64 = call(pr,po,ps,prec,pat,pfloor) {"function":"rankn_relu_previous_command"}',
            "  ret(prior)", "end", ""]
    return "\n".join(out).encode()
