"""Narrow, reversible integration of native rank-N F64 tracked self-multiply.

Call transform(definitions) after the existing r41 transformations.  This file
owns only the functions listed in the returned dictionary; all inherited
branches remain byte-identical outside the explicit entry blocks.
"""
from pathlib import Path
import re


def once(body, old, new):
    if body.count(old) != 1:
        raise ValueError("self-mul unique literal: " + old)
    return body.replace(old, new)


def transform(definitions):
    out = dict(definitions)
    source = (Path(__file__).parent / "self-mul.hepta").read_text("ascii")
    for match in re.finditer(r"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n", source, re.M):
        name = match[1]
        if name in out:
            raise ValueError("self-mul helper already exists: " + name)
        out[name] = match[0]

    # Preserve the established retained-gradient allocation, alias replacement,
    # reference transfer, and exact binary64 addition implementation.
    body = once(out["stridedretain60025_capture"],
                "fn stridedretain60025_capture(", "fn r41_selfmul_capture(")
    body = once(body, '"function":"stridedretain60025_view_valid"',
                '"function":"r41_selfmul_valid"')
    body = once(body, '"function":"strided60015_binding_valid"',
                '"function":"ranknmmad3128_binding"')
    out["r41_selfmul_capture"] = body
    body = once(out["ranknmmad3128_grad_get"],
                "fn ranknmmad3128_grad_get(", "fn r41_selfmul_grad_get(")
    out["r41_selfmul_grad_get"] = once(body, '"function":"ranknmmad3128_leaf"',
                                           '"function":"r41_selfmul_valid"')
    out["gradient_get_public"] = once(out["gradient_get_public"],
        "block strided_select(ss:mutbuf,sh:u64,sn:u64)\n",
        """block strided_select(sm_qs:mutbuf,sm_qh:u64,sm_qn:u64)
  sm_qvalid:u64 = call(sm_qs,sm_qn) {"function":"r41_selfmul_valid"}
  sm_qone:u64 = const() {"value":1}
  sm_qokay:bool = compare.eq(sm_qvalid,sm_qone)
  branch sm_qokay r41_selfmul_get(sm_qs,sm_qn) r41_selfmul_previous_get(sm_qs,sm_qh,sm_qn)
block r41_selfmul_get(sm_js:mutbuf,sm_jn:u64)
  sm_gradient:u64 = call(sm_js,sm_jn) {"function":"r41_selfmul_grad_get"}
  ret(sm_gradient)
block r41_selfmul_previous_get(ss:mutbuf,sh:u64,sn:u64)
""")

    out["ranknmmad3128_gradient_public"] = once(out["ranknmmad3128_gradient_public"],
        "block leaf(leaf_s:mutbuf,leaf_handle:u64,leaf_node:u64)\n",
        """block leaf(sm_gs:mutbuf,sm_gh:u64,sm_gn:u64)
  sm_gvalid:u64 = call(sm_gs,sm_gn) {"function":"r41_selfmul_valid"}
  sm_gone:u64 = const() {"value":1}
  sm_gokay:bool = compare.eq(sm_gvalid,sm_gone)
  branch sm_gokay done(sm_gn) r41_selfmul_previous_leaf(sm_gs,sm_gh,sm_gn)
block r41_selfmul_previous_leaf(leaf_s:mutbuf,leaf_handle:u64,leaf_node:u64)
""")
    out["retained_enable"] = once(out["retained_enable"],
        "block strided_select(ss:mutbuf,sh:u64,sn:u64)\n",
        """block strided_select(sm_rs:mutbuf,sm_rh:u64,sm_rn:u64)
  sm_rvalid:u64 = call(sm_rs,sm_rn) {"function":"r41_selfmul_valid"}
  sm_rone:u64 = const() {"value":1}
  sm_rokay:bool = compare.eq(sm_rvalid,sm_rone)
  branch sm_rokay r41_selfmul_enable(sm_rs,sm_rn) r41_selfmul_previous_strided(sm_rs,sm_rh,sm_rn)
block r41_selfmul_enable(sm_es:mutbuf,sm_en:u64)
  sm_enabled:u64 = call(sm_es,sm_en) {"function":"r41_selfmul_retain"}
  ret(sm_enabled)
block r41_selfmul_previous_strided(ss:mutbuf,sh:u64,sn:u64)
""")

    original = out["binary"]
    out["binary"] = once(original,
        "block start(s:mutbuf,operation:u64,left:u64,right:u64)\n",
        """block start(r41_entry_s:mutbuf,r41_entry_operation:u64,r41_entry_left:u64,r41_entry_right:u64)
  r41_three:u64 = const() {"value":3}
  r41_mul:bool = compare.eq(r41_entry_operation,r41_three)
  r41_same:bool = compare.eq(r41_entry_left,r41_entry_right)
  r41_pair:bool = bool.and(r41_mul,r41_same)
  branch r41_pair r41_parent(r41_entry_s,r41_entry_operation,r41_entry_left,r41_entry_right) r41_previous(r41_entry_s,r41_entry_operation,r41_entry_left,r41_entry_right)
block r41_parent(ps:mutbuf,po:u64,pl:u64,pr:u64)
  pv:u64 = call(ps,pl) {"function":"r41_selfmul_parent"}
  pone:u64 = const() {"value":1}
  pok:bool = compare.eq(pv,pone)
  branch pok r41_forward(ps,pl) r41_previous(ps,po,pl,pr)
block r41_forward(fs:mutbuf,fl:u64)
  fv:u64 = call(fs,fl) {"function":"r41_selfmul_forward"}
  ret(fv)
block r41_previous(s:mutbuf,operation:u64,left:u64,right:u64)
""")
    out["ranknmmad3128_any"] = once(out["ranknmmad3128_any"],
        "block start(s:mutbuf,node:u64)\n",
        """block start(r41_entry_s:mutbuf,r41_entry_node:u64)
  r41_valid:u64 = call(r41_entry_s,r41_entry_node) {"function":"r41_selfmul_valid"}
  r41_one:u64 = const() {"value":1}
  r41_ok:bool = compare.eq(r41_valid,r41_one)
  branch r41_ok done(r41_valid) r41_previous(r41_entry_s,r41_entry_node)
block r41_previous(s:mutbuf,node:u64)
""")
    out["int64mm2962_publish"] = once(out["int64mm2962_publish"],
        "block start(start_s:mutbuf,start_node:u64,start_opcode:u64)\n",
        """block start(r41_entry_start_s:mutbuf,r41_entry_start_node:u64,r41_entry_start_opcode:u64)
  r41_two:u64 = const() {"value":2}
  r41_binary:bool = compare.eq(r41_entry_start_opcode,r41_two)
  branch r41_binary r41_candidate(r41_entry_start_s,r41_entry_start_node,r41_entry_start_opcode) r41_previous(r41_entry_start_s,r41_entry_start_node,r41_entry_start_opcode)
block r41_candidate(cs:mutbuf,cn:u64,co:u64)
  cv:u64 = call(cs,cn) {"function":"r41_selfmul_valid"}
  cone:u64 = const() {"value":1}
  cok:bool = compare.eq(cv,cone)
  branch cok publish(cs,cn) r41_previous(cs,cn,co)
block r41_previous(start_s:mutbuf,start_node:u64,start_opcode:u64)
""")
    out["backward_command"] = once(out["backward_command"],
        "block select(select_s:mutbuf,select_handle:u64,select_seedhandle:u64,select_retain:u64,select_node:u64)\n",
        """block select(r41_entry_select_s:mutbuf,r41_entry_select_handle:u64,r41_entry_select_seedhandle:u64,r41_entry_select_retain:u64,r41_entry_select_node:u64)
  r41_valid:u64 = call(r41_entry_select_s,r41_entry_select_node) {"function":"r41_selfmul_valid"}
  r41_one:u64 = const() {"value":1}
  r41_ok:bool = compare.eq(r41_valid,r41_one)
  branch r41_ok r41_seed(r41_entry_select_s,r41_entry_select_node,r41_entry_select_seedhandle,r41_entry_select_retain) r41_previous_select(r41_entry_select_s,r41_entry_select_handle,r41_entry_select_seedhandle,r41_entry_select_retain,r41_entry_select_node)
block r41_seed(sm_seed_s:mutbuf,sm_seed_n:u64,sm_seed_h:u64,sm_seed_r:u64)
  sm_seed_z:u64 = const() {"value":0}
  sm_seed_implicit:bool = compare.eq(sm_seed_h,sm_seed_z)
  branch sm_seed_implicit r41_execute(sm_seed_s,sm_seed_n,sm_seed_z,sm_seed_r) r41_lookup(sm_seed_s,sm_seed_n,sm_seed_h,sm_seed_r)
block r41_lookup(sm_lookup_s:mutbuf,sm_lookup_n:u64,sm_lookup_h:u64,sm_lookup_r:u64)
  sm_lookup_g:u64 = call(sm_lookup_s,sm_lookup_h) {"function":"rankn_previous_public_node"}
  sm_lookup_z:u64 = const() {"value":0}
  sm_lookup_ok:bool = compare.ne(sm_lookup_g,sm_lookup_z)
  branch sm_lookup_ok r41_execute(sm_lookup_s,sm_lookup_n,sm_lookup_g,sm_lookup_r) zero()
block r41_execute(sm_execute_s:mutbuf,sm_execute_n:u64,sm_execute_g:u64,sm_execute_r:u64)
  sm_execute_value:u64 = call(sm_execute_s,sm_execute_n,sm_execute_g,sm_execute_r) {"function":"r41_selfmul_backward"}
  ret(sm_execute_value)
block r41_previous_select(select_s:mutbuf,select_handle:u64,select_seedhandle:u64,select_retain:u64,select_node:u64)
""")
    for name in ("binary", "ranknmmad3128_any", "int64mm2962_publish"):
        head = out[name].splitlines()[0]
        match = re.match(r"fn \w+\(([^)]*)\)", head)
        args = match[1].split(",")
        renamed = ",".join("r41_entry_" + arg for arg in args)
        out[name] = once(out[name], head + "\n",
                         head.replace("(" + match[1] + ")", "(" + renamed + ")", 1) + "\n")
    return out


def frontend_overlay(raw):
    """Preserve rank-N metadata routing on an actual native binary result."""
    old = b"                return self._session._wrap(self._session.native.command(2, operation, left, right))\n"
    new = b"                return self._session._wrap(self._session.native.command(2, operation, left, right),\n                                           rankn=self._rankn or other._rankn)\n"
    if raw.count(old) != 1:
        raise ValueError("self-mul frontend unique binary result")
    return raw.replace(old, new)
