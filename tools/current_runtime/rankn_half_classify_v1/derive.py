"""Exact two-byte F16/BF16 specialization of complete1593 classification plumbing."""
import re
LAYOUTS = ("binary_byte_stride","binary_compare","binary_layout","binary_operand_compare",
           "binary_permutation","binary_reorder","compare_layout","compare_reorder")
COMMON = {"rankn_f32_"+n:"rankn_half_classify_"+n for n in LAYOUTS}
SUFFIXES = ("emit_response","command","tensor","fill","value","admit")
ADDED = ("rankn_half_classify_previous_command",*COMMON.values(),
         "rankn_half_classify_available","rankn_half_classify_layout",
         *("rankn_"+d+"_classify_"+s for d in ("f16","bf16") for s in SUFFIXES))
def once(b,old,new):
    assert b.count(old)==1,repr(old)
    return b.replace(old,new)
def symbols(b,m):
    return re.sub(rb"\b(?:"+b"|".join(re.escape(k.encode()) for k in m)+rb")\b",
                  lambda x:m[x[0].decode()].encode(),b)
def specialize(o):
    r={ADDED[0]:once(o["command"],b"fn command(",b"fn rankn_half_classify_previous_command(")}
    for old,new in COMMON.items():
        b=symbols(o[old],COMMON)
        if old.endswith("_byte_stride"):
            b=once(b,b'four:u64 = const() {"value":4}',b'four:u64 = const() {"value":2}')
            b=symbols(b,{"four":"two"})
        r[new]=b
    r["rankn_half_classify_available"]=once(symbols(o["rankn_f32_binary_available"],
        {"rankn_f32_binary_available":"rankn_half_classify_available"}),
        b'width:u64 = const() {"value":4}',b'width:u64 = const() {"value":2}')
    r["rankn_half_classify_layout"]=once(symbols(o["rankn_f32_classify_layout"],
        {**COMMON,"rankn_f32_classify_layout":"rankn_half_classify_layout"}),
        b'element_width:u64 = const() {"value":4}',b'element_width:u64 = const() {"value":2}')
    for dtype,code,opcode,inf in (("f16",5,179,31744),("bf16",6,180,32640)):
        p="rankn_"+dtype+"_classify_"
        m={"rankn_f32_classify_"+s:p+s for s in SUFFIXES if s!="admit"}
        m.update({"rankn_f32_classify_layout":"rankn_half_classify_layout",
                  "rankn_f32_binary_admit":p+"admit","rankn_f32_binary_available":"rankn_half_classify_available"})
        for s in SUFFIXES:
            b=symbols(o["rankn_f32_binary_admit" if s=="admit" else "rankn_f32_classify_"+s],m)
            edits=[]
            if s=="admit":edits=[("f32_dtype",0,code)]
            if s=="emit_response":b=once(b,b'const() {"value":173}',('const() {"value":%d}'%opcode).encode())
            if s=="fill":edits=[("width",4,2)]
            if s=="value":edits=[("sign_mask",2147483648,32768),("magnitude_mask",2147483647,32767),
                                 ("infinity",2139095040,inf),("negative_infinity",4286578688,inf+32768)]
            for var,a,z in edits:
                b=once(b,('%s:u64 = const() {"value":%d}'%(var,a)).encode(),
                         ('%s:u64 = const() {"value":%d}'%(var,z)).encode())
            if s=="admit":b=symbols(b,{"f32_dtype":"expected_dtype"})
            r[p+s]=b
    assert set(r)==set(ADDED) and len(r)==23
    return r
def dispatch(o):
    b=symbols(o["command"],{"rankn_f32_classify_command":"rankn_f16_classify_command",
        "rankn_f64_classify_command":"rankn_bf16_classify_command",
        "rankn_float_classify_previous_command":"rankn_half_classify_previous_command"})
    return once(once(b,b'const() {"value":173}',b'const() {"value":179}'),
                b'const() {"value":174}',b'const() {"value":180}')
