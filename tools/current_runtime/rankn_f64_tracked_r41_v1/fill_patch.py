"""Enable no-grad fill of fully validated F64 rank-N tracked root leaves.

The writer, width calculation, version preflight, logical addressing, version
increment and transaction completion remain unchanged. The selected root uses
the complete bounded leaf validator and whole-object audit before any write.
"""


def transform(definitions):
    name = "native_f32_nograd_fill_admit_v1"
    before = definitions[name]
    needle = "  branch selected audit(cs,cn,view) previous(cs,cn)\n"
    after = """  branch selected audit(cs,cn,view) r41_select(cs,cn,rank,dtype,requires,kind,view)
block r41_select(r41_s:mutbuf,r41_n:u64,r41_rank:u64,r41_dtype:u64,r41_req:u64,r41_kind:u64,r41_view:u64)
  r41_zero:u64 = const() {"value":0}
  r41_one:u64 = const() {"value":1}
  r41_four:u64 = const() {"value":4}
  r41_max:u64 = const() {"value":64}
  r41_high:bool = compare.gt(r41_rank,r41_four)
  r41_low:bool = compare.le(r41_rank,r41_max)
  r41_double:bool = compare.eq(r41_dtype,r41_four)
  r41_tracked:bool = compare.eq(r41_req,r41_one)
  r41_history:u64 = bit.or(r41_kind,r41_view)
  r41_root:bool = compare.eq(r41_history,r41_zero)
  r41_p1:bool = bool.and(r41_high,r41_low)
  r41_p2:bool = bool.and(r41_p1,r41_double)
  r41_p3:bool = bool.and(r41_p2,r41_tracked)
  r41_selected:bool = bool.and(r41_p3,r41_root)
  branch r41_selected r41_leaf(r41_s,r41_n) previous(r41_s,r41_n)
block r41_leaf(r41_ls:mutbuf,r41_ln:u64)
  r41_complete:u64 = call(r41_ls,r41_ln) {"function":"retainedlayout_leaf_valid"}
  r41_dense:u64 = call(r41_ls,r41_ln) {"function":"strided60015_contiguous"}
  r41_expected:u64 = const() {"value":1}
  r41_leaf_ok:bool = compare.eq(r41_complete,r41_expected)
  r41_dense_ok:bool = compare.eq(r41_dense,r41_expected)
  r41_valid:bool = bool.and(r41_leaf_ok,r41_dense_ok)
  r41_bad:u64 = const() {"value":9}
  branch r41_valid r41_audit(r41_ls) rejected(r41_ls,r41_bad)
block r41_audit(r41_as:mutbuf)
  r41_status:u64 = call(r41_as) {"function":"so_audit"}
  r41_az:u64 = const() {"value":0}
  r41_clean:bool = compare.eq(r41_status,r41_az)
  branch r41_clean clean(r41_as) rejected(r41_as,r41_status)
"""
    if before.count(needle) != 1:
        raise ValueError("one original no-grad admission dispatch")
    body = before.replace(needle, after)
    if body.replace(after, needle) != before:
        raise ValueError("complete no-grad admission inverse")
    out = dict(definitions)
    out[name] = body
    return out
