#!/usr/bin/env python3
"""Native mixed-view terminal Add authoring; no host numerical kernel."""
import importlib.util
import re
from pathlib import Path

PREFIX="cross224_"
MODE=224
OPCODE=2301
FROZEN_EMITTER_SHA256="9f8a7a5526762a40236d7ca7fcc18b4acb9417a8ea57a8c1edd1469c180d7dfb"
HERE=Path(__file__).resolve().parent

def read_module(path,name,expected=None):
    import hashlib
    raw=path.read_bytes()
    if expected is not None and hashlib.sha256(raw).hexdigest()!=expected:
        raise ValueError("complete frozen emitter identity")
    spec=importlib.util.spec_from_file_location(name,path)
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    if path.read_bytes()!=raw:raise ValueError("source changed while loading")
    return mod,raw

def generate(parent):
    E,raw=read_module(HERE.parent/"cross_family_views_v1"/"emit.py","cross224_frozen_emitter",FROZEN_EMITTER_SHA256)
    C,cr=read_module(HERE/"contracts.py","cross224_contracts")
    M,mr=read_module(HERE/"schedule.py","cross224_schedule")
    F=E.F
    additions=C.emit(F)+M.emit(F)
    adaptations={}
    def adapted(name,new,replacements=()):
        result=E.renamed(parent[name],name,new)
        for old,changed,count in replacements:
            result=E.change(result,old,changed,count)
        adaptations[new]={"source":name,"before":parent[name],"after":result,
                          "changes":[[a,b,c] for a,b,c in replacements]}
        additions.append(result)
        return result
    def call(old,new,count=1):
        return ('"function":"'+old+'"','"function":"'+new+'"',count)

    adapted("tad218_add_leaf",PREFIX+"add_leaf",[
        call("tad218_common",PREFIX+"add_common"),
        call("tad218_chain_leaf",PREFIX+"chain_leaf",2),
        ('  v44:u64 = call(g10_s,g10_node,v43) {"function":"tad218_word"}',
         '  v44:u64 = call(g10_s,g10_node) {"function":"cross224_add_metadata"}',1),
        ("  v46:bool = compare.eq(v44,v45)","  v46:bool = compare.ne(v44,v45)",1),
        ("  v299:bool = compare.eq(g72_leftLeaf,g72_rightLeaf)",
         '  add_compatible:u64 = call(g72_s,g72_leftLeaf,g72_rightLeaf) {"function":"cross224_leaves_compatible"}\n'
         '  add_one:u64 = const() {"value":1}\n'
         "  v299:bool = compare.eq(add_compatible,add_one)",1)])
    adapted("tad218_node_valid",PREFIX+"node_valid",[
        call("tad218_chain_leaf",PREFIX+"chain_leaf"),
        call("tad218_add_leaf",PREFIX+"add_leaf")])
    adapted("tb221_lookup",PREFIX+"lookup",[call("tb221_source_valid",PREFIX+"node_valid")])
    adapted("tb221_drop_tensor",PREFIX+"drop_tensor",[call("tb221_lookup",PREFIX+"lookup")])
    adapted("cross217220_canonical",PREFIX+"seed_canonical",[
        call("u1542_rankn_adview_header_valid","u1555_rankn_descriptor_valid")])
    adapted("tad218_edge_vjp",PREFIX+"edge_vjp",[call("tad218_view_local",PREFIX+"view_local")])
    adapted("tad218_propagate",PREFIX+"propagate",[call("tad218_edge_vjp",PREFIX+"edge_vjp")])
    adapted("tad218_leaf_edge",PREFIX+"leaf_edge",[call("tad218_chain_leaf",PREFIX+"chain_leaf")])
    adapted("tad218_gradient_policy",PREFIX+"gradient_policy",[
        call("tad218_node_valid",PREFIX+"node_valid"),
        call("tad218_leaf_valid","tb221_leaf_valid"),
        call("tad218_leaf_edge",PREFIX+"leaf_edge",3)])
    adapted("tad218_merge",PREFIX+"merge",[
        ("  branch v18 g3(g2_s,g2_left,g2_right) bad(g2_s)",
         "  branch v18 g3(g2_s,g2_left,g2_right) finite_boundary(g2_s)",1),
        ("block bad(bad_s:mutbuf)",
         'block finite_boundary(finite_s:mutbuf)\n'
         '  finite_code:u64 = const() {"value":7}\n'
         '  finite_error:u64 = call(finite_s,finite_code) {"function":"terror"}\n'
         "  ret(finite_error)\nblock bad(bad_s:mutbuf)",1)])

    # Discriminator prevents malformed or absent Add provenance from falling
    # through to a view or ordinary descriptor. The full validator is separate.
    f=F(PREFIX+"is_add",["mutbuf","u64"]);s,n=f.args
    s,n=f.req(f.both(f.cmp("gt",n,f.c(0)),f.cmp("lt",n,f.get(s,f.c(8)))),[s,n])
    p=f.call("dptr",s,n);rank=f.get(s,p)
    good=f.both(f.cmp("gt",rank,f.c(4)),f.cmp("le",rank,f.c(64)),
                f.cmp("eq",f.get(s,p,32),f.c(1)),f.cmp("eq",f.get(s,p,40),f.c(1)))
    f.ret(f.val("u64","select",good,f.c(1),f.c(0)));additions.append(f.finish())

    for name,prior in (("descriptor","ua2019_u1542_rankn_adview_descriptor_valid"),
                       ("or_original_descriptor","ua2071_u1542_rankn_adview_or_original_descriptor_valid"),
                       ("rankn_descriptor","ua2019_rankn_descriptor_valid")):
        f=F(PREFIX+name,["mutbuf","u64"]);s,n=f.args
        is_add=f.call(PREFIX+"is_add",s,n)
        f.br(f.cmp("eq",is_add,f.c(1)),"add",[s,n],"previous",[s,n])
        s,n=f.block("add",["mutbuf","u64"])
        leaf=f.call(PREFIX+"add_leaf",s,n)
        f.ret(f.val("u64","select",f.cmp("ne",leaf,f.c(0)),f.c(1),f.c(0)))
        s,n=f.block("previous",["mutbuf","u64"]);f.ret(f.call(prior,s,n))
        additions.append(f.finish())

    f=F(PREFIX+"public_state",["mutbuf","u64"]);s,n=f.args
    f.br(f.cmp("eq",f.call(PREFIX+"is_add",s,n),f.c(1)),"add",[s,n],"previous",[s,n])
    s,n=f.block("previous",["mutbuf","u64"])
    f.ret(f.call("ua2019_u1542_rankn_adview_public_state_valid",s,n))
    s,n=f.block("add",["mutbuf","u64"])
    checked=f.call(PREFIX+"add_leaf",s,n)
    s,n=f.req(f.cmp("ne",checked,f.c(0)),[s,n])
    p=f.call("dptr",s,n);left=f.get(s,p,48);right=f.get(s,p,56)
    minimum=f.val("u64","select",f.cmp("eq",left,right),f.c(2),f.c(1))
    good=f.cmp("eq",f.op("bit.or",f.get(s,p,424),f.get(s,p,432)),f.c(0))
    for parent_node in (left,right):
        pp=f.call("dptr",s,parent_node)
        refs=f.get(s,pp,208)
        zero_roles=f.op("bit.or",f.get(s,pp,88),f.get(s,pp,600))
        zero_roles=f.op("bit.or",zero_roles,f.get(s,pp,424))
        zero_roles=f.op("bit.or",zero_roles,f.get(s,pp,432))
        good=f.both(good,f.cmp("ge",refs,minimum),f.cmp("eq",zero_roles,f.c(0)))
    f.ret(f.val("u64","select",good,f.c(1),f.c(0)));additions.append(f.finish())

    # Add is terminal in this scope: its full body requires incoming refs208=0.
    # A released public Add is destroyed once, with both edges still live.
    for name,prior,target in (("tensor_release","ua2071_tensor_row_release","tb221_previous_tensor_row_release"),
                              ("graph_release","ua2071_dtype_original_graph_node_release","tb221_graph_node_release_ordered")):
        f=F(PREFIX+name,["mutbuf","u64"]);s,n=f.args
        f.br(f.cmp("eq",f.call(PREFIX+"is_add",s,n),f.c(1)),"add",[s,n],"previous",[s,n])
        s,n=f.block("previous",["mutbuf","u64"]);f.ret(f.call(prior,s,n))
        s,n=f.block("add",["mutbuf","u64"])
        checked=f.call(PREFIX+"add_leaf",s,n)
        s,n=f.req(f.cmp("ne",checked,f.c(0)),[s,n],"error9",[s])
        f.ret(f.call(target,s,n));additions.append(f.finish())

    command_changes=[
        call("cross217220_emit_response",PREFIX+"emit_response",10),
        call("cross217220_backward",PREFIX+"backward"),
        call("tb221_lookup",PREFIX+"lookup",4),
        call("tb221_drop_tensor",PREFIX+"drop_tensor"),
        ('  b44:u64 = const() {"value":11}','  b44:u64 = const() {"value":12}',1),
        ("  branch k10 c217create(k0,k1,k2,k3,k4,k6,k7,k8) classify(k1,k2,k3,k5,k6,k7,k8)",
         "  branch k10 c217create(k0,k1,k2,k3,k4,k6,k7,k8) choose_add(k1,k2,k3,k5,k6,k7,k8)\n"
         "block choose_add(ad0:mutbuf,ad1:mutbuf,ad2:u64,ad3:u64,ad4:u64,ad5:u64,ad6:u64)\n"
         '  ad7:u64 = const() {"value":12}\n'
         "  ad8:bool = compare.eq(ad3,ad7)\n"
         "  branch ad8 add_inputs(ad0,ad1,ad2,ad4,ad5,ad6) classify(ad0,ad1,ad2,ad3,ad4,ad5,ad6)\n"
         "block add_inputs(ai0:mutbuf,ai1:mutbuf,ai2:u64,ai3:u64,ai4:u64,ai5:u64)\n"
         '  ai6:u64 = const() {"value":0}\n'
         "  ai7:bool = compare.eq(ai5,ai6)\n"
         "  branch ai7 add_left(ai0,ai1,ai2,ai3,ai4) format(ai1,ai0,ai2)\n"
         "block add_left(al0:mutbuf,al1:mutbuf,al2:u64,al3:u64,al4:u64)\n"
         '  al5:u64 = call(al1,al3) {"function":"cross224_lookup"}\n'
         '  al6:u64 = const() {"value":0}\n'
         "  al7:bool = compare.ne(al5,al6)\n"
         "  branch al7 add_right(al0,al1,al2,al5,al4) failed(al1,al0,al2)\n"
         "block add_right(ar0:mutbuf,ar1:mutbuf,ar2:u64,ar3:u64,ar4:u64)\n"
         '  ar5:u64 = call(ar1,ar4) {"function":"cross224_lookup"}\n'
         '  ar6:u64 = const() {"value":0}\n'
         "  ar7:bool = compare.ne(ar5,ar6)\n"
         "  branch ar7 add_run(ar0,ar1,ar2,ar3,ar5) failed(ar1,ar0,ar2)\n"
         "block add_run(az0:mutbuf,az1:mutbuf,az2:u64,az3:u64,az4:u64)\n"
         '  az5:u64 = const() {"value":8}\n'
         '  az6:u64 = call(az1,az5) {"function":"getw"}\n'
         '  az7:u64 = call(az1,az3,az4) {"function":"cross224_create_add"}\n'
         '  az8:u64 = call(az1,az7,az6) {"function":"rankn_created_result"}\n'
         '  az9:u64 = const() {"value":0}\n'
         '  az10:u64 = call(az1,az0,az2,az8,az9) {"function":"cross224_emit_response"}\n'
         "  ret(az10)",1)]
    adapted("cross217220_command",PREFIX+"command",command_changes)
    adapted("cross217220_emit_response",PREFIX+"emit_response",[
        ('{"value":2300}','{"value":2301}',1)])

    common=dict(E.COMMON_GATEWAYS)
    targets={"dtype_original_graph_node_release":PREFIX+"graph_release",
             "tensor_row_release":PREFIX+"tensor_release",
             "u1542_rankn_adview_descriptor_valid":PREFIX+"descriptor",
             "u1542_rankn_adview_or_original_descriptor_valid":PREFIX+"or_original_descriptor",
             "u1542_rankn_adview_public_state_valid":PREFIX+"public_state",
             "rankn_descriptor_valid":PREFIX+"rankn_descriptor"}
    replacements={}
    for name,(tail,target) in common.items():
        target=targets.get(name,target);types=["mutbuf"]+tail
        additions.append(E.renamed(parent[name],name,PREFIX+"previous_"+name))
        f=F(name,types);args=f.args;s=args[0]
        f.br(f.cmp("eq",f.call("ua_family",s),f.c(MODE)),"current",args,"previous",args)
        a=f.block("current",types);f.ret(f.call(target,*a))
        a=f.block("previous",types);f.ret(f.call(PREFIX+"previous_"+name,*a))
        replacements[name]=f.finish()

    # Complete command gateway and both protocol allowlists have exact old
    # aliases. New family uses the full original2230 shared view targets.
    for name in ("command","state_header","ua_frame_family"):
        additions.append(E.renamed(parent[name],name,PREFIX+"previous_"+name))
    replacements["command"]=E.renamed(parent["command"],"command","command")
    replacements["command"]=E.change(replacements["command"],'{"value":223}','{"value":224}')
    replacements["command"]=E.change(replacements["command"],'{"value":2300}','{"value":2301}')
    replacements["command"]=E.change(replacements["command"],'"function":"cross217220_previous_command"','"function":"cross224_previous_command"')
    replacements["command"]=E.change(replacements["command"],'"function":"cross217220_command"','"function":"cross224_command"')
    replacements["state_header"]=E.change(parent["state_header"],
        "  v21:bool = bool.or(cross_prior,cross_allowed)",
        '  add_mode:u64 = const() {"value":224}\n'
        "  add_allowed:bool = compare.eq(v13,add_mode)\n"
        "  add_old:bool = bool.or(cross_prior,cross_allowed)\n"
        "  v21:bool = bool.or(add_old,add_allowed)")
    frame=E.change(parent["ua_frame_family"],
        "  v11:bool = bool.or(cross_prior,cross_allowed)",
        '  add_mode:u64 = const() {"value":224}\n'
        "  add_allowed:bool = compare.eq(v3,add_mode)\n"
        "  add_old:bool = bool.or(cross_prior,cross_allowed)\n"
        "  v11:bool = bool.or(add_old,add_allowed)")
    replacements["ua_frame_family"]=E.change(frame,
        "  v51:u64 = select(cross_selected,cross_family,cross_legacy)",
        '  add_opcode:u64 = const() {"value":2301}\n'
        "  add_selected:bool = compare.eq(v33,add_opcode)\n"
        '  add_family:u64 = const() {"value":224}\n'
        "  add_legacy:u64 = select(cross_selected,cross_family,cross_legacy)\n"
        "  v51:u64 = select(add_selected,add_family,add_legacy)")
    return replacements,additions,adaptations
