#!/usr/bin/env python3
"""Check the Int64 sign branch against #133 without changing the Bool route."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

PARENT = '6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd'
PINS = ('7cf02074a543bcab91fb190f79397b4a17393b9fffd8a67f9e9aa449b38be02d', 'ee4dbbab2ff3c4008ad61e52516fb47235cfbe3bb4907c7bad6d7304001fb08c', '7cae43c2997e423f82edec48df422a3df877cb780caf1b2501ecad8586ec027b', '87c70ab0452d62ce1da1f86b1dfc61d9383d23eae891e1d67c4a794b52bff2eb', '3f75fded9bf8b31828b8a5ea615ba3bcc66d3216655f28594ebe931edc4cff27', '0b3bd16b90871deb1bdb29b20c96479983a27cce6d7c5809697aa1b3b01f55d7')
OLD = b'block bool_sign_previous(bsp_s:mutbuf,bsp_o:u64,bsp_x:u64,bsp_dtype:u64,bsp_integral:bool)\n  branch bsp_integral unified_integral(bsp_s,bsp_o,bsp_x,bsp_dtype) unified_float(bsp_s,bsp_o,bsp_x,bsp_dtype)\n'
NEW = b'block bool_sign_previous(bsp_s:mutbuf,bsp_o:u64,bsp_x:u64,bsp_dtype:u64,bsp_integral:bool)\n  isp_i64:u64 = const() {"value":2}\n  isp_sign:u64 = const() {"value":18}\n  isp_op:bool = compare.eq(bsp_o,isp_sign)\n  isp_type:bool = compare.eq(bsp_dtype,isp_i64)\n  isp_selected:bool = bool.and(isp_op,isp_type)\n  branch isp_selected i64_sign_allocate(bsp_s,bsp_x) i64_sign_previous(bsp_s,bsp_o,bsp_x,bsp_dtype,bsp_integral)\nblock i64_sign_previous(i64p_s:mutbuf,i64p_o:u64,i64p_x:u64,i64p_dtype:u64,i64p_integral:bool)\n  branch i64p_integral unified_integral(i64p_s,i64p_o,i64p_x,i64p_dtype) unified_float(i64p_s,i64p_o,i64p_x,i64p_dtype)\nblock i64_sign_allocate(isa_s:mutbuf,isa_x:u64)\n  isa_p:u64 = call(isa_s,isa_x) {"function":"dptr"}\n  isa_rank:u64 = call(isa_s,isa_p) {"function":"getw"}\n  isa_shape_at:u64 = const() {"value":96}\n  isa_shape:u64 = int.add.wrap(isa_p,isa_shape_at)\n  isa_eight:u64 = const() {"value":8}\n  isa_numel_at:u64 = int.add.wrap(isa_p,isa_eight)\n  isa_n:u64 = call(isa_s,isa_numel_at) {"function":"getw"}\n  isa_zero:u64 = const() {"value":0}\n  isa_one:u64 = const() {"value":1}\n  isa_dtype:u64 = const() {"value":2}\n  isa_y:u64 = call(isa_s,isa_rank,isa_shape,isa_zero,isa_one,isa_dtype) {"function":"typed_descriptor"}\n  isa_failed:bool = compare.eq(isa_y,isa_zero)\n  branch isa_failed i64_sign_done(isa_zero) i64_sign_layout(isa_s,isa_x,isa_y,isa_n,isa_rank)\nblock i64_sign_layout(isl_s:mutbuf,isl_x:u64,isl_y:u64,isl_n:u64,isl_rank:u64)\n  isl_dense:u64 = call(isl_s,isl_x) {"function":"is_contiguous"}\n  isl_one:u64 = const() {"value":1}\n  isl_zero:u64 = const() {"value":0}\n  isl_contig:bool = compare.eq(isl_dense,isl_one)\n  isl_vector:bool = compare.le(isl_rank,isl_one)\n  isl_canonical:bool = bool.or(isl_contig,isl_vector)\n  branch isl_canonical i64_sign_loop(isl_s,isl_x,isl_y,isl_n,isl_zero) i64_sign_permute(isl_s,isl_x,isl_y,isl_n)\nblock i64_sign_permute(isp_s:mutbuf,isp_x:u64,isp_y:u64,isp_n:u64)\n  ispm_one:u64 = const() {"value":1}\n  ispm_zero:u64 = const() {"value":0}\n  ispm_layout:u64 = call(isp_s,isp_y,isp_x,ispm_one) {"function":"dist_dense_layout"}\n  ispm_failed:bool = compare.eq(ispm_layout,ispm_zero)\n  branch ispm_failed i64_sign_done(ispm_zero) i64_sign_loop(isp_s,isp_x,isp_y,isp_n,ispm_zero)\nblock i64_sign_loop(isi_s:mutbuf,isi_x:u64,isi_y:u64,isi_n:u64,isi_i:u64)\n  isi_more:bool = compare.lt(isi_i,isi_n)\n  branch isi_more i64_sign_value(isi_s,isi_x,isi_y,isi_n,isi_i) i64_sign_done(isi_y)\nblock i64_sign_value(isv_s:mutbuf,isv_x:u64,isv_y:u64,isv_n:u64,isv_i:u64)\n  isv_v:u64 = call(isv_s,isv_x,isv_i) {"function":"tget"}\n  isv_hi:u64 = const() {"value":9223372036854775808}\n  isv_minus:u64 = const() {"value":18446744073709551615}\n  isv_zero:u64 = const() {"value":0}\n  isv_one:u64 = const() {"value":1}\n  isv_eight:u64 = const() {"value":8}\n  isv_neg:bool = compare.ge(isv_v,isv_hi)\n  isv_eq0:bool = compare.eq(isv_v,isv_zero)\n  isv_nonzero:u64 = select(isv_neg,isv_minus,isv_one)\n  isv_word:u64 = select(isv_eq0,isv_zero,isv_nonzero)\n  isv_address:u64 = call(isv_s,isv_y,isv_i) {"function":"taddr"}\n  isv_store:u64 = call(isv_s,isv_address,isv_eight,isv_word) {"function":"typed_store"}\n  isv_next:u64 = int.add.wrap(isv_i,isv_one)\n  jump i64_sign_loop(isv_s,isv_x,isv_y,isv_n,isv_next)\nblock i64_sign_done(isd_y:u64)\n  ret(isd_y)\n'

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("previous", "candidate", "project", "qualifier", "previous_review", "native"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    previous, candidate, project, qualifier, review, native = (
        getattr(args, name).read_bytes() for name in
        ("previous", "candidate", "project", "qualifier", "previous_review", "native")
    )
    assert tuple(map(sha, (previous, candidate, project, qualifier, review, native))) == PINS
    assert json.loads(review)["source_sha256"] == PINS[0]
    assert previous.count(OLD) == candidate.count(NEW) == 1
    assert candidate.replace(NEW, OLD, 1) == previous
    assert candidate.count(b"\nfn ") == 860
    print(json.dumps({
        "schema": "heptatorch.i64-sign-source-review.v1",
        "status": "PASS_SOURCE_REVIEW",
        "parent_source_sha256": PARENT,
        "predecessor_source_sha256": PINS[0],
        "source_sha256": PINS[1],
        "project_sha256": PINS[2],
        "qualifier_sha256": PINS[3],
        "predecessor_review_sha256": PINS[4],
        "expected_native_sha256": PINS[5],
        "predecessor_byte_inverse_verified": True,
        "function_count": 860,
        "native_execution_performed_here": False,
        "canonical_credit": False,
    }, indent=2, sort_keys=True))

if __name__ == "__main__":
    main()
