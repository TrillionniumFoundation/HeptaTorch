#!/usr/bin/env python3
"""Derive an F32 multi-output partition node from the frozen view-family v7."""
import hashlib
import re
from pathlib import Path
import sys

PARENT_SOURCE = "b089441054c2876c842a41ab0040c46a25d0b41ab56316c2a31317aae314fb20"


def derive(parent):
    source = (parent / "tools/current_runtime/source/runtime.hepta").read_bytes()
    assert hashlib.sha256(source).hexdigest() == PARENT_SOURCE

    def body(name):
        at = source.index(b"fn " + name.encode() + b"(")
        return source[at:source.index(b"\nend\n", at) + 5]

    def once(raw, before, after):
        assert raw.count(before) == 1, before
        result = raw.replace(before, after)
        assert result.replace(after, before) == raw
        return result

    updates = {}
    raw = body("selection_view_tensor_v1")
    raw = once(raw, b"  branch v3 rank(s,source,action,dim,arg0,arg1,arg2) failed()\n", b'''  branch v3 partition_action(s,source,action,dim,arg0,arg1,arg2) failed()
block partition_action(ps:mutbuf,pn:u64,pa:u64,pd:u64,pi:u64,pl:u64,pstep:u64)
  group_action:u64 = const() {"value":3}
  grouped:bool = compare.eq(pa,group_action)
  branch grouped partition_group(ps,pn,pd) rank(ps,pn,pa,pd,pi,pl,pstep)
block partition_group(gs:mutbuf,gn:u64,gd:u64)
  group_result:u64 = call(gs,gn,gd) {"function":"partition_group_tensor_v1"}
  ret(group_result)
''')
    raw = once(raw, b"  ret(selected_output)\n", b'''  selected_commit:u64 = call(s_select,source_select,selected_output) {"function":"partition_group_child_v1"}
  ret(selected_commit)
''')
    updates["selection_view_tensor_v1"] = once(raw, b"  ret(narrowed_output)\n", b'''  narrowed_commit:u64 = call(s_narrow,source_narrow,narrowed_output) {"function":"partition_group_child_v1"}
  ret(narrowed_commit)
''')
    raw = once(body("selection_view_command_v1"),
               b'  action_max:u64 = const() {"value":2}\n',
               b'  action_max:u64 = const() {"value":3}\n')
    updates["selection_view_command_v1"] = once(raw,
        b"  reserved_words:u64 = bit.or(reserved,select_reserved)\n", b'''  partition_action:u64 = const() {"value":3}
  partition_selected:bool = compare.eq(ak,partition_action)
  partition_arguments:u64 = bit.or(index,length)
  partition_reserved:u64 = select(partition_selected,partition_arguments,zero)
  original_reserved:u64 = bit.or(reserved,select_reserved)
  reserved_words:u64 = bit.or(original_reserved,partition_reserved)
''')
    for name, value in (("shape_previous_gradient_direct", "v6"),
                        ("shape_previous_partial_apply_node", "sk"),
                        ("shape_previous_incoming_describe", "v8")):
        updates[name] = once(body(name),
            b"  selection_view:bool = bool.or(select_view,narrow_view)\n",
            ('''  individual_selection:bool = bool.or(select_view,narrow_view)
  partition_tag:u64 = const() {"value":60135}
  partition_view:bool = compare.eq(%s,partition_tag)
  selection_view:bool = bool.or(individual_selection,partition_view)
''' % value).encode())
    updates["selection_view_backward_v1"] = once(body("selection_view_backward_v1"),
        b'  start:u64 = call(gs,start_address) {"function":"getw"}\n', b'''  recorded_start:u64 = call(gs,start_address) {"function":"getw"}
  graph_offset:u64 = const() {"value":40}
  graph_at:u64 = int.add.wrap(node_pointer,graph_offset)
  graph:u64 = call(gs,graph_at) {"function":"getw"}
  group_tag:u64 = const() {"value":60135}
  group:bool = compare.eq(graph,group_tag)
  zero_start:u64 = const() {"value":0}
  start:u64 = select(group,zero_start,recorded_start)
''')
    updates["history_original_partial_check_node"] = once(body("history_original_partial_check_node"),
        b"  ret(v67)\n", b'''  original_zero:u64 = const() {"value":0}
  original_checked:bool = compare.ne(v67,original_zero)
  branch original_checked partition_kind(v63,v64,v67) partition_done(v67)
block partition_kind(ks:mutbuf,kn:u64,kr:u64)
  pointer:u64 = call(ks,kn) {"function":"dptr"}
  graph_offset:u64 = const() {"value":40}
  graph_at:u64 = int.add.wrap(pointer,graph_offset)
  graph:u64 = call(ks,graph_at) {"function":"getw"}
  tag:u64 = const() {"value":60135}
  group:bool = compare.eq(graph,tag)
  dtype_offset:u64 = const() {"value":576}
  dtype_at:u64 = int.add.wrap(pointer,dtype_offset)
  dtype:u64 = call(ks,dtype_at) {"function":"getw"}
  f32:u64 = const() {"value":0}
  float_group:bool = compare.eq(dtype,f32)
  selected:bool = bool.and(group,float_group)
  branch selected partition_check(ks,kn) partition_done(kr)
block partition_check(cs:mutbuf,cn:u64)
  complete:u64 = call(cs,cn) {"function":"partition_group_complete_v1"}
  ret(complete)
block partition_done(result:u64)
  ret(result)
''')
    updates["incoming_merge_edge"] = once(body("incoming_merge_edge"), b"entry(silu_route)\n", b'''entry(partition_gate)
block partition_gate(gs:mutbuf,gparent:u64,gtarget:u64,gedge:u64,gwords:u64)
  partition_pointer:u64 = call(gs,gtarget) {"function":"dptr"}
  partition_graph_offset:u64 = const() {"value":40}
  partition_graph_at:u64 = int.add.wrap(partition_pointer,partition_graph_offset)
  partition_graph:u64 = call(gs,partition_graph_at) {"function":"getw"}
  partition_tag:u64 = const() {"value":60135}
  partition_group:bool = compare.eq(partition_graph,partition_tag)
  partition_dtype_offset:u64 = const() {"value":576}
  partition_dtype_at:u64 = int.add.wrap(partition_pointer,partition_dtype_offset)
  partition_dtype:u64 = call(gs,partition_dtype_at) {"function":"getw"}
  partition_f32:u64 = const() {"value":0}
  partition_float:bool = compare.eq(partition_dtype,partition_f32)
  partition_selected:bool = bool.and(partition_group,partition_float)
  branch partition_selected partition_merge(gs,gparent,gtarget,gedge,gwords) silu_route(gs,gparent,gtarget,gedge,gwords)
block partition_merge(ms:mutbuf,mp:u64,mt:u64,me:u64,mw:u64)
  merged:u64 = call(ms,mp,mt,me,mw) {"function":"partition_group_merge_v1"}
  ret(merged)
''')
    updates["to_view_refresh"] = once(body("to_view_refresh"),
        b"  branch v136 b17(v125) b18(v125,v126,v127,v128,v132)\n", b'''  branch v136 b17(v125) partition_changed(v125,v126,v127,v128,v132)
block partition_changed(pcs:mutbuf,pcn:u64,pcp:u64,pcb:u64,pcv:u64)
  refresh_allowed:u64 = call(pcs,pcn) {"function":"partition_group_refresh_guard_v1"}
  refresh_one:u64 = const() {"value":1}
  refresh_valid:bool = compare.eq(refresh_allowed,refresh_one)
  branch refresh_valid b18(pcs,pcn,pcp,pcb,pcv) partition_failed()
block partition_failed()
  refresh_failure:u64 = const() {"value":0}
  ret(refresh_failure)
''')
    # HIA block parameters are function-wide SSA names.  Keep the unchanged
    # original entry's identifiers and give the new entry a distinct namespace.
    raw = updates["incoming_merge_edge"]
    prefix, suffix = raw.split(b"block silu_route(", 1)
    original_prefix = prefix
    for before, after in ((b"gs", b"partition_s"), (b"gparent", b"partition_child"),
                          (b"gtarget", b"partition_target"), (b"gedge", b"partition_edge"),
                          (b"gwords", b"partition_words")):
        prefix = re.sub(rb"\b" + before + rb"\b", after, prefix)
    restored = prefix
    for before, after in ((b"gs", b"partition_s"), (b"gparent", b"partition_child"),
                          (b"gtarget", b"partition_target"), (b"gedge", b"partition_edge"),
                          (b"gwords", b"partition_words")):
        restored = re.sub(rb"\b" + after + rb"\b", before, restored)
    assert restored == original_prefix
    updates["incoming_merge_edge"] = prefix + b"block silu_route(" + suffix
    return updates


if __name__ == "__main__":
    destination = Path(__file__).resolve().parent / "functions"
    destination.mkdir(exist_ok=True)
    for name, raw in derive(Path(sys.argv[1]).resolve()).items():
        (destination / (name + ".hepta")).write_bytes(raw)
