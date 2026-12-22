#!/usr/bin/env python3
"""Derive the complete selection function replacements from the fixed parent."""
import hashlib
import json
from pathlib import Path
import sys


def derive(parent):
    source = (parent / "tools/current_runtime/source/runtime.hepta").read_bytes()
    assert hashlib.sha256(source).hexdigest() == "727cb1b5bc0447a77dec3b7ac353779956ca76d21918a3113dd37530d79d97d5"

    def body(name):
        start = source.index(b"fn " + name.encode() + b"(")
        return source[start:source.index(b"\nend\n", start) + 5]

    def once(raw, before, after):
        assert raw.count(before) == 1
        result = raw.replace(before, after)
        assert result.replace(after, before) == raw
        return result

    updates = {}
    old = body("command")
    header = old.split(b" entry(", 1)[0]
    route = b'''entry(selection_command)
block selection_command(sel_r:readbuf,sel_o:mutbuf,sel_s:mutbuf,sel_rec:u64,sel_at:u64,sel_floor:u64)
  sel_opcode:u64 = call(sel_r,sel_rec) {"function":"getr"}
  sel_code:u64 = const() {"value":60131}
  sel_selected:bool = compare.eq(sel_opcode,sel_code)
  branch sel_selected selection_selected(sel_r,sel_o,sel_s,sel_rec,sel_at) scalar64_sgd_command(sel_r,sel_o,sel_s,sel_rec,sel_at,sel_floor)
block selection_selected(sel_cr:readbuf,sel_co:mutbuf,sel_cs:mutbuf,sel_cc:u64,sel_ca:u64)
  sel_reply:u64 = call(sel_cr,sel_co,sel_cs,sel_cc,sel_ca) {"function":"selection_view_command_v1"}
  ret(sel_reply)
'''
    updates["command"] = once(old, b"entry(scalar64_sgd_command)\n", route).replace(header, header.replace(b"sgd_", b"sel_"), 1)
    updates["shape_previous_gradient_direct"] = once(body("shape_previous_gradient_direct"),
        b"  v8:bool = compare.eq(v6,v7)\n", b'''  previous_view:bool = compare.eq(v6,v7)
  select_tag:u64 = const() {"value":60131}
  narrow_tag:u64 = const() {"value":60132}
  select_view:bool = compare.eq(v6,select_tag)
  narrow_view:bool = compare.eq(v6,narrow_tag)
  selection_view:bool = bool.or(select_view,narrow_view)
  v8:bool = bool.or(previous_view,selection_view)
''')
    updates["shape_previous_partial_apply_node"] = once(body("shape_previous_partial_apply_node"),
        b"  branch v7 b1(v0,v1) b2(v0,v1)\n", b'''  branch v7 b1(v0,v1) selection(v0,v1,v5)
block selection(ss:mutbuf,sn:u64,sk:u64)
  select_tag:u64 = const() {"value":60131}
  narrow_tag:u64 = const() {"value":60132}
  select_view:bool = compare.eq(sk,select_tag)
  narrow_view:bool = compare.eq(sk,narrow_tag)
  selection_view:bool = bool.or(select_view,narrow_view)
  branch selection_view selected(ss,sn) b2(ss,sn)
block selected(bs:mutbuf,bn:u64)
  result:u64 = call(bs,bn) {"function":"selection_view_backward_v1"}
  ret(result)
''')
    updates["shape_previous_incoming_describe"] = once(body("shape_previous_incoming_describe"),
        b"  branch v10 b1(v0,v1,v2,v3,v4,v5) b2(v0,v1,v2,v3,v4,v5,v10)\n", b'''  select_tag:u64 = const() {"value":60131}
  narrow_tag:u64 = const() {"value":60132}
  select_view:bool = compare.eq(v8,select_tag)
  narrow_view:bool = compare.eq(v8,narrow_tag)
  selection_view:bool = bool.or(select_view,narrow_view)
  branch selection_view selection_owned(v0,v2) selection_original(v0,v1,v2,v3,v4,v5,v10)
block selection_original(os:mutbuf,on:u64,ot:u64,oe:u64,onp:u64,otp:u64,oa:bool)
  branch oa b1(os,on,ot,oe,onp,otp) b2(os,on,ot,oe,onp,otp,oa)
block selection_owned(ss:mutbuf,st:u64)
  state_start:u64 = const() {"value":3808}
  state_bytes:u64 = const() {"value":88}
  zero:u64 = const() {"value":0}
  state_cleared:u64 = call(ss,state_start,state_bytes,zero) {"function":"memory_fill"}
  target_at:u64 = const() {"value":3840}
  target_written:u64 = call(ss,target_at,st) {"function":"putw"}
  kind_at:u64 = const() {"value":3848}
  fresh_owned:u64 = const() {"value":2}
  kind_written:u64 = call(ss,kind_at,fresh_owned) {"function":"putw"}
  strides_at:u64 = const() {"value":3856}
  layout:u64 = call(ss,st,strides_at) {"function":"incoming_contiguous_layout"}
  ret(layout)
''')
    # An explicit ExpandBackward graph records logical reduction axes. Parent
    # overlap is independent of the axes introduced by expand.
    command = updates["command"]
    command = once(command,
        b"  branch sel_selected selection_selected(sel_r,sel_o,sel_s,sel_rec,sel_at) scalar64_sgd_command(sel_r,sel_o,sel_s,sel_rec,sel_at,sel_floor)\n",
        b'''  branch sel_selected selection_selected(sel_r,sel_o,sel_s,sel_rec,sel_at) expand_command(sel_r,sel_o,sel_s,sel_rec,sel_at,sel_floor,sel_opcode)
block expand_command(er:readbuf,eo:mutbuf,es:mutbuf,ec:u64,ea:u64,ef:u64,ecode:u64)
  expand_code:u64 = const() {"value":60132}
  expand_selected:bool = compare.eq(ecode,expand_code)
  branch expand_selected expand_selected_command(er,eo,es,ec,ea,ef) scalar64_sgd_command(er,eo,es,ec,ea,ef)
block expand_selected_command(xr:readbuf,xo:mutbuf,xs:mutbuf,xc:u64,xa:u64,xf:u64)
  expand_reply:u64 = call(xr,xo,xs,xc,xa,xf) {"function":"expand_view_command_v1"}
  ret(expand_reply)
''')
    updates["command"] = command
    updates["shape_previous_gradient_direct"] = once(updates["shape_previous_gradient_direct"],
        b"  v8:bool = bool.or(previous_view,selection_view)\n", b'''  prior_or_selection:bool = bool.or(previous_view,selection_view)
  expand_tag:u64 = const() {"value":60133}
  expand_view:bool = compare.eq(v6,expand_tag)
  v8:bool = bool.or(prior_or_selection,expand_view)
''')
    updates["shape_previous_partial_apply_node"] = once(updates["shape_previous_partial_apply_node"],
        b"  branch selection_view selected(ss,sn) b2(ss,sn)\n", b'''  branch selection_view selected(ss,sn) expand_test(ss,sn,sk)
block expand_test(es:mutbuf,en:u64,ek:u64)
  expand_tag:u64 = const() {"value":60133}
  expand_view:bool = compare.eq(ek,expand_tag)
  branch expand_view expanded(es,en) b2(es,en)
block expanded(xs:mutbuf,xn:u64)
  expand_result:u64 = call(xs,xn) {"function":"expand_view_backward_v1"}
  ret(expand_result)
''')
    updates["shape_previous_incoming_describe"] = once(updates["shape_previous_incoming_describe"],
        b"  branch selection_view selection_owned(v0,v2) selection_original(v0,v1,v2,v3,v4,v5,v10)\n",
        b'''  expand_tag:u64 = const() {"value":60133}
  expand_view:bool = compare.eq(v8,expand_tag)
  branch expand_view expand_kind(v0,v1,v2,v4) selection_choice(v0,v1,v2,v3,v4,v5,v10,selection_view)
block selection_choice(cs:mutbuf,cn:u64,ct:u64,ce:u64,cnp:u64,ctp:u64,ca:bool,cselected:bool)
  branch cselected selection_owned(cs,ct) selection_original(cs,cn,ct,ce,cnp,ctp,ca)
block expand_kind(es:mutbuf,en:u64,et:u64,ep:u64)
  mask_offset:u64 = const() {"value":64}
  mask_at:u64 = int.add.wrap(ep,mask_offset)
  mask:u64 = call(es,mask_at) {"function":"getw"}
  mask_zero:u64 = const() {"value":0}
  identity:bool = compare.eq(mask,mask_zero)
  rank:u64 = call(es,ep) {"function":"getw"}
  nonscalar:bool = compare.ne(rank,mask_zero)
  preserve:bool = bool.and(identity,nonscalar)
  branch preserve expand_alias(es,en,et) selection_owned(es,et)
block expand_alias(xs:mutbuf,xn:u64,xt:u64)
  clear_start:u64 = const() {"value":3808}
  clear_bytes:u64 = const() {"value":88}
  clear_value:u64 = const() {"value":0}
  cleared:u64 = call(xs,clear_start,clear_bytes,clear_value) {"function":"memory_fill"}
  alias_pointer:u64 = call(xs,xn) {"function":"dptr"}
  incoming_kind_offset:u64 = const() {"value":472}
  incoming_kind_at:u64 = int.add.wrap(alias_pointer,incoming_kind_offset)
  incoming_kind:u64 = call(xs,incoming_kind_at) {"function":"getw"}
  alias:u64 = call(xs,xn,incoming_kind,xt) {"function":"incoming_describe_alias"}
  ret(alias)
''')
    return updates


if __name__ == "__main__":
    parent = Path(sys.argv[1]).resolve()
    home = Path(__file__).resolve().parent
    for name, raw in derive(parent).items():
        (home / "functions" / (name + ".hepta")).write_bytes(raw)
