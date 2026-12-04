#!/usr/bin/env python3
"""Add native F32 sign-zero and frac-identity derivatives to exact common858."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
PARENT = "6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
CHANGED = {"unary", "opt_in_sign_f32", "opt_in_round_f32", "partial_apply_node",
           "gradient_direct", "to_original_incoming_describe"}
ADDED = {"opt_in_sign_f32_backward", "opt_in_frac_f32_backward"}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def body(raw, name):
    sites = list(re.finditer(rb"(?m)^fn " + name.encode() + rb"\(", raw))
    if len(sites) != 1:
        raise ValueError("ambiguous HIA function: " + name)
    start = sites[0].start()
    return raw[start:raw.index(b"\nend\n", start) + 5]


def replace(raw, old, new):
    if raw.count(old) != 1:
        raise ValueError("ambiguous native transition: " + old[:100].decode())
    return raw.replace(old, new, 1)


def contract():
    pins = json.loads((HERE / "source-contract.json").read_bytes())
    if pins["schema"] != "heptatorch.sign-frac-autograd-source.v1" or pins["parent_sha256"] != PARENT:
        raise ValueError("unexpected sign/frac source contract")
    if pins["graph_operations"] != {"frac": 55, "sign": 56}:
        raise ValueError("unexpected sign/frac graph operations")
    for name, digest in pins["kernel_sha256"].items():
        if sha((HERE / name).read_bytes()) != digest:
            raise ValueError("native derivative kernel changed: " + name)
    return pins


def project(parent):
    if sha(parent) != PARENT:
        raise ValueError("the exact common858 source is required")
    contract()
    changes = {}
    old = body(parent, "unary")
    # Only Bool sign owns this route. Wire 3/22 still means whole product
    # on Bool/I64, and all floating-point dispatch remains unchanged.
    changes["unary"] = replace(old,
        b"  branch uc_integralu unified_integral(uc_su,uc_ou,uc_xu,uc_du) unified_float(uc_su,uc_ou,uc_xu,uc_du)\n",
        b'  bool_sign_code:u64 = const() {"value":18}\n'
        b"  bool_sign_op:bool = compare.eq(uc_ou,bool_sign_code)\n"
        b"  bool_sign_selected:bool = bool.and(uc_boolu,bool_sign_op)\n"
        b"  branch bool_sign_selected bool_sign_layout(uc_su,uc_xu) bool_sign_previous(uc_su,uc_ou,uc_xu,uc_du,uc_integralu)\n"
        b"block bool_sign_previous(bsp_s:mutbuf,bsp_o:u64,bsp_x:u64,bsp_dtype:u64,bsp_integral:bool)\n"
        b"  branch bsp_integral unified_integral(bsp_s,bsp_o,bsp_x,bsp_dtype) unified_float(bsp_s,bsp_o,bsp_x,bsp_dtype)\n"
        b"block bool_sign_layout(bsl_s:mutbuf,bsl_x:u64)\n"
        b'  bsl_dense:u64 = call(bsl_s,bsl_x) {"function":"is_contiguous"}\n'
        b'  bsl_one:u64 = const() {"value":1}\n'
        b"  bsl_contiguous:bool = compare.eq(bsl_dense,bsl_one)\n"
        b"  branch bsl_contiguous bool_sign_copy(bsl_s,bsl_x) bool_sign_rank(bsl_s,bsl_x)\n"
        b"block bool_sign_rank(bsrk_s:mutbuf,bsrk_x:u64)\n"
        b'  bsrk_p:u64 = call(bsrk_s,bsrk_x) {"function":"dptr"}\n'
        b'  bsrk_rank:u64 = call(bsrk_s,bsrk_p) {"function":"getw"}\n'
        b'  bsrk_one:u64 = const() {"value":1}\n'
        b"  bsrk_vector:bool = compare.eq(bsrk_rank,bsrk_one)\n"
        b"  branch bsrk_vector bool_sign_copy(bsrk_s,bsrk_x) bool_sign_dense(bsrk_s,bsrk_x)\n"
        b"block bool_sign_dense(bsd_s:mutbuf,bsd_x:u64)\n"
        b'  bsd_dense:u64 = call(bsd_s,bsd_x) {"function":"is_dense"}\n'
        b'  bsd_one:u64 = const() {"value":1}\n'
        b"  bsd_supported:bool = compare.eq(bsd_dense,bsd_one)\n"
        b"  branch bsd_supported bool_sign_copy_dense(bsd_s,bsd_x) bool_sign_refuse(bsd_s)\n"
        b"block bool_sign_copy_dense(bsd_copy_s:mutbuf,bsd_copy_x:u64)\n"
        b'  bsd_y:u64 = call(bsd_copy_s,bsd_copy_x) {"function":"typed_clone"}\n'
        b"  ret(bsd_y)\n"
        b"block bool_sign_copy(bsc_s:mutbuf,bsc_x:u64)\n"
        b'  bsc_p:u64 = call(bsc_s,bsc_x) {"function":"dptr"}\n'
        b'  bsc_rank:u64 = call(bsc_s,bsc_p) {"function":"getw"}\n'
        b'  bsc_shape_at:u64 = const() {"value":96}\n'
        b"  bsc_shape:u64 = int.add.wrap(bsc_p,bsc_shape_at)\n"
        b'  bsc_numel_at:u64 = const() {"value":8}\n'
        b"  bsc_numel_addr:u64 = int.add.wrap(bsc_p,bsc_numel_at)\n"
        b'  bsc_numel:u64 = call(bsc_s,bsc_numel_addr) {"function":"getw"}\n'
        b'  bsc_zero:u64 = const() {"value":0}\n'
        b'  bsc_one:u64 = const() {"value":1}\n'
        b'  bsc_y:u64 = call(bsc_s,bsc_rank,bsc_shape,bsc_zero,bsc_one,bsc_one) {"function":"typed_descriptor"}\n'
        b"  bsc_failed:bool = compare.eq(bsc_y,bsc_zero)\n"
        b"  branch bsc_failed bool_sign_copy_done(bsc_zero) bool_sign_copy_loop(bsc_s,bsc_x,bsc_y,bsc_numel,bsc_zero)\n"
        b"block bool_sign_copy_loop(bcl_s:mutbuf,bcl_x:u64,bcl_y:u64,bcl_n:u64,bcl_i:u64)\n"
        b"  bcl_more:bool = compare.lt(bcl_i,bcl_n)\n"
        b"  branch bcl_more bool_sign_copy_value(bcl_s,bcl_x,bcl_y,bcl_n,bcl_i) bool_sign_copy_done(bcl_y)\n"
        b"block bool_sign_copy_value(bcv_s:mutbuf,bcv_x:u64,bcv_y:u64,bcv_n:u64,bcv_i:u64)\n"
        b'  bcv_v:u64 = call(bcv_s,bcv_x,bcv_i) {"function":"tget"}\n'
        b'  bcv_addr:u64 = call(bcv_s,bcv_y,bcv_i) {"function":"taddr"}\n'
        b'  bcv_one:u64 = const() {"value":1}\n'
        b'  bcv_stored:u64 = call(bcv_s,bcv_addr,bcv_one,bcv_v) {"function":"typed_store"}\n'
        b"  bcv_next:u64 = int.add.wrap(bcv_i,bcv_one)\n"
        b"  jump bool_sign_copy_loop(bcv_s,bcv_x,bcv_y,bcv_n,bcv_next)\n"
        b"block bool_sign_copy_done(bcd_y:u64)\n"
        b"  ret(bcd_y)\n"
        b"block bool_sign_refuse(bsr_s:mutbuf)\n"
        b'  bsr_code:u64 = const() {"value":7}\n'
        b'  bsr_result:u64 = call(bsr_s,bsr_code) {"function":"terror"}\n'
        b"  ret(bsr_result)\n")
    old = body(parent, "opt_in_sign_f32")
    new = replace(old,
        b'  grad_at:u64 = const() {"value":32}\n'
        b"  grad_ptr:u64 = int.add.wrap(p,grad_at)\n"
        b'  grad:u64 = call(s,grad_ptr) {"function":"getw"}\n'
        b'  zero:u64 = const() {"value":0}\n'
        b"  grad_ok:bool = compare.eq(grad,zero)\n"
        b"  branch grad_ok geometry(s,x,p) no_ad(s)\n"
        b"block no_ad(sg:mutbuf)\n"
        b'  codeg:u64 = const() {"value":5}\n'
        b'  errg:u64 = call(sg,codeg) {"function":"terror"}\n'
        b"  ret(errg)\n", b"  jump geometry(s,x,p)\n")
    new = replace(new, b'  y:u64 = call(sa,rank,shape,zeroa) {"function":"tnew"}\n',
        b'  grad_offset:u64 = const() {"value":32}\n'
        b"  grad_address:u64 = int.add.wrap(pa,grad_offset)\n"
        b'  output_grad:u64 = call(sa,grad_address) {"function":"getw"}\n'
        b'  y:u64 = call(sa,rank,shape,output_grad) {"function":"tnew"}\n')
    new = replace(new, b"done(yl)\n", b"done(sl,xl,yl)\n")
    new = replace(new, b"block done(yd:u64)\n  ret(yd)\n",
        b"block done(sd:mutbuf,xd:u64,yd:u64)\n"
        b'  pd:u64 = call(sd,yd) {"function":"dptr"}\n'
        b'  gd_offset:u64 = const() {"value":32}\n'
        b"  gd_address:u64 = int.add.wrap(pd,gd_offset)\n"
        b'  gd:u64 = call(sd,gd_address) {"function":"getw"}\n'
        b'  zd:u64 = const() {"value":0}\n'
        b"  no_grad:bool = compare.eq(gd,zd)\n"
        b"  branch no_grad plain(yd) record_sign(sd,xd,yd,zd)\n"
        b"block plain(yp:u64)\n  ret(yp)\n"
        b"block record_sign(sr:mutbuf,xr:u64,yr:u64,zr:u64)\n"
        b'  sign_graph_op:u64 = const() {"value":56}\n'
        b'  recorded:u64 = call(sr,yr,sign_graph_op,xr,zr) {"function":"record"}\n'
        b"  ret(recorded)\n")
    changes["opt_in_sign_f32"] = new

    old = body(parent, "opt_in_round_f32")
    new = replace(old, b'  ceil_code:u64 = const() {"value":21}\n',
                       b'  ceil_code:u64 = const() {"value":22}\n')
    new = replace(new, b"done(sl,xl,yl)\n", b"done(sl,xl,yl,ol)\n")
    new = replace(new, b"block done(sd:mutbuf,xd:u64,yd:u64)\n", b"block done(sd:mutbuf,xd:u64,yd:u64,od:u64)\n")
    new = replace(new, b"record_rounding(sd,xd,yd,zero_d)\n", b"record_rounding(sd,xd,yd,zero_d,od)\n")
    new = replace(new, b"block record_rounding(sr:mutbuf,xr:u64,yr:u64,zr:u64)\n",
                       b"block record_rounding(sr:mutbuf,xr:u64,yr:u64,zr:u64,oround:u64)\n")
    new = replace(new,
        b'  recorded:u64 = call(sr,yr,rounding_graph_op,xr,zr) {"function":"record"}\n',
        b'  frac_wire_op:u64 = const() {"value":22}\n'
        b"  is_frac:bool = compare.eq(oround,frac_wire_op)\n"
        b'  frac_graph_op:u64 = const() {"value":55}\n'
        b"  graph_op:u64 = select(is_frac,frac_graph_op,rounding_graph_op)\n"
        b'  recorded:u64 = call(sr,yr,graph_op,xr,zr) {"function":"record"}\n')
    changes["opt_in_round_f32"] = new

    old = body(parent, "partial_apply_node")
    changes["partial_apply_node"] = replace(old,
        b"  branch is_rounding rounding_backward(v0,v1) abs_select(v0,v1,v5,v7,is_square,is_round,is_abs)\n",
        b'  frac_graph_op:u64 = const() {"value":55}\n'
        b"  is_frac:bool = compare.eq(v5,frac_graph_op)\n"
        b'  sign_graph_op:u64 = const() {"value":56}\n'
        b"  is_sign:bool = compare.eq(v5,sign_graph_op)\n"
        b"  branch is_frac frac_backward(v0,v1) sign_select(v0,v1,v5,v7,is_square,is_round,is_abs,is_rounding,is_sign)\n"
        b"block frac_backward(sfb:mutbuf,yfb:u64)\n"
        b'  rfb:u64 = call(sfb,yfb) {"function":"opt_in_frac_f32_backward"}\n'
        b"  ret(rfb)\n"
        b"block sign_select(sss:mutbuf,yss:u64,oss:u64,vss:bool,qss:bool,rss:bool,ass:bool,zss:bool,sgss:bool)\n"
        b"  branch sgss sign_backward(sss,yss) sign_previous(sss,yss,oss,vss,qss,rss,ass,zss)\n"
        b"block sign_backward(ssb:mutbuf,ysb:u64)\n"
        b'  rsb:u64 = call(ssb,ysb) {"function":"opt_in_sign_f32_backward"}\n'
        b"  ret(rsb)\n"
        b"block sign_previous(ssp:mutbuf,ysp:u64,osp:u64,vsp:bool,qsp:bool,rsp:bool,asp:bool,zsp:bool)\n"
        b"  branch zsp rounding_backward(ssp,ysp) abs_select(ssp,ysp,osp,vsp,qsp,rsp,asp)\n")

    old = body(parent, "gradient_direct")
    changes["gradient_direct"] = replace(old,
        b"  branch admitted_direct b1(v0) b2(v0,v1,v2)\n",
        b'  frac_graph_op:u64 = const() {"value":55}\n'
        b'  sign_graph_op:u64 = const() {"value":56}\n'
        b"  frac_edge:bool = compare.eq(v6,frac_graph_op)\n"
        b"  sign_edge:bool = compare.eq(v6,sign_graph_op)\n"
        b"  new_unary_edge:bool = bool.or(frac_edge,sign_edge)\n"
        b"  sign_frac_direct:bool = bool.or(admitted_direct,new_unary_edge)\n"
        b"  branch sign_frac_direct b1(v0) b2(v0,v1,v2)\n")
    old = body(parent, "to_original_incoming_describe")
    changes["to_original_incoming_describe"] = replace(old,
        b"  branch admitted_owned b30(v306) b31(v306)\n",
        b'  frac_graph_op:u64 = const() {"value":55}\n'
        b'  sign_graph_op:u64 = const() {"value":56}\n'
        b"  frac_contribution:bool = compare.eq(v311,frac_graph_op)\n"
        b"  sign_contribution:bool = compare.eq(v311,sign_graph_op)\n"
        b"  new_unary_contribution:bool = bool.or(frac_contribution,sign_contribution)\n"
        b"  sign_frac_owned:bool = bool.or(admitted_owned,new_unary_contribution)\n"
        b"  branch sign_frac_owned b30(v306) b31(v306)\n")

    kernels = (HERE / "sign_backward.hepta").read_bytes() + (HERE / "frac_backward.hepta").read_bytes()
    names = set(x.decode() for x in re.findall(rb"(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)\(", kernels))
    if names != ADDED or any(b"fn " + name.encode() + b"(" in parent for name in ADDED):
        raise ValueError("unexpected derivative function inventory")
    candidate = parent
    for name, new in changes.items():
        candidate = replace(candidate, body(parent, name), new)
    candidate += kernels
    inverse = candidate[:-len(kernels)]
    for name, new in changes.items():
        inverse = replace(inverse, new, body(parent, name))
    if inverse != parent or set(changes) != CHANGED:
        raise ValueError("sign/frac source inverse failed")
    return candidate


def verify(parent, candidate):
    if candidate != project(parent):
        raise ValueError("candidate differs from the exact sign/frac derivative source")
    return {"schema": "heptatorch.sign-frac-autograd-source-review.v1",
            "status": "SOURCE_CHECKED_NATIVE_NOT_RUN", "native_executed": False,
            "parent_sha256": sha(parent), "source_sha256": sha(candidate),
            "functions": len(re.findall(rb"(?m)^fn ", candidate)),
            "graph_operations": {"frac": 55, "sign": 56}, "wire_operations": {"frac": 22, "sign": 18},
            "changed_functions": sorted(CHANGED), "added_functions": sorted(ADDED),
            "exact_inverse_verified": True, "dtype": "F32", "derivative_order": 1,
            "bool_sign_forward": "canonical_contiguous_or_rank_one_and_preserve_dense_permutation",
            "frac_seed_copied_without_arithmetic": True, "sign_seed_value_not_read": True,
            "input_value_not_saved": True, "output_value_not_saved": True,
            "direct_owned_contributions": True,
            "unchanged_existing_numerical_kernels": all(body(parent, name) == body(candidate, name)
                for name in ("mulf", "addf", "opt_in_word_abs_f32", "opt_in_round_f32_word",
                             "opt_in_round_or_frac_f32_word", "record_body", "incoming_gadd")),
            "canonical_credit": False, "full_pytorch_rewrite_complete": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expected-build", type=Path)
    a = parser.parse_args()
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    parent = a.parent_source.read_bytes()
    source = project(parent)
    a.output.mkdir(parents=True, exist_ok=False)
    path = a.output / "aggregate.hepta"
    path.write_bytes(source)
    (a.output / "projection.json").write_text(json.dumps(verify(parent, source), indent=2, sort_keys=True) + "\n")
    command = [sys.executable, "-I", "-S", "-B", str(HERE.parent / "partition.py"),
               "--runtime", str(path), "--name", "native-sign-frac-f32-autograd",
               "--prefix", "signfracad", "--output", str(a.output / "source")]
    if a.expected_build:
        command += ["--expected-build", str(a.expected_build)]
    subprocess.run(command, check=True)


if __name__ == "__main__":
    main()
