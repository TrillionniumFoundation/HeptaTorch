#!/usr/bin/env python3
"""Derive typed-owned operations from complete locked parent function bodies."""
import hashlib
import re

PREFIX="tosgd_"
FUNCTION=re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n",re.M)
CALL=re.compile(rb'("function"\s*:\s*")([A-Za-z_][A-Za-z0-9_]*)(")')

def need(ok,message):
    if not ok: raise ValueError(message)

def identity(raw): return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def once(raw,before,after):
    need(raw.count(before)==1 and before!=after,"one exact complete source edit: "+before[:90].decode())
    return raw.replace(before,after,1)

def rename(raw,old,new):
    return once(raw,("fn "+old+"(").encode(),("fn "+new+"(").encode())

def calls(raw,mapping):
    return CALL.sub(lambda m:m[1]+mapping.get(m[2].decode(),m[2].decode()).encode()+m[3],raw)

def neutral(raw,offset):
    pat=(rb'  (?P<c>\w+):u64 = const\(\) \{"value":'+str(offset).encode()+rb'\}\n'
         rb'  (?P<a>\w+):u64 = int.add.wrap\(\w+,(?P=c)\)\n'
         rb'  (?P<w>\w+):u64 = call\(\w+,(?P=a)\) \{"function":"getw"\}\n'
         rb'(?P<fold>  (?P<r>\w+):u64 = bit.or\((?P<p>\w+),(?P=w)\)\n)')
    found=list(re.finditer(pat,raw));need(len(found)==1,"one zero-fold field "+str(offset))
    m=found[0]
    before=m["fold"];after=b"  "+m["r"]+b":u64 = bit.or("+m["p"]+b","+m["p"]+b")\n"
    return before,after

ALIASES={
    "optimizer_blob":"blob",
    "optimizer_fill_group":"fill_group_execute",
    "optimizer_create":"create",
    "optimizer_add_group":"add_group",
    "optimizer_drop":"drop",
    "optimizer_zero":"zero",
    "optimizer_plan_group":"plan_group",
    "optimizer_commit_group":"commit_group",
    "optimizer_step":"step_execute",
    "optimizer_group_inventory":"group_inventory",
    "optimizer_state_inventory":"state_inventory",
    "optimizer_occurrence":"occurrence_lookup",
    "optimizer_audit_entry":"audit_entry",
    "optimizer_audit_reference":"audit_reference",
    "sgd_optimizer_audit_record":"audit_record",
    "owned_sgd_command":"command",
    "private_tensor_retain":"private_tensor_retain",
    "private_tensor_release":"private_tensor_release",
    "retained_publish_original":"retained_publish",
    "publish_tensor":"publish",
}
MAPPING={k:PREFIX+v for k,v in ALIASES.items()}
MAPPING.update({
    "optimizer_fill_group":PREFIX+"fill_group",
    "optimizer_step":PREFIX+"step",
    "optimizer_defaults":PREFIX+"defaults",
    "public_f32":PREFIX+"public_parameter",
    "private_tensor":PREFIX+"private_tensor",
    "optimizer_sgd_occurrence":PREFIX+"occurrence",
    "history_member_zero_grad":PREFIX+"zero_values",
    "history_member_zero_grad_none":PREFIX+"zero_none",
    "valid":PREFIX+"valid",
})

def derive(parent):
    added={};records=[]
    def make(old,new,edits=(),mapping=None):
        original=parent[old];body=original
        applied=[]
        for before,after in edits:
            body=once(body,before,after);applied.append((before,after))
        mapping={} if mapping is None else mapping
        body=calls(rename(body,old,new),mapping)
        inverse=rename(calls(body,{v:k for k,v in mapping.items()}),new,old)
        for before,after in reversed(applied): inverse=once(inverse,after,before)
        need(inverse==original,"complete derived function inverse: "+new)
        need(new not in parent and new not in added,"disjoint derived function")
        added[new]=body
        records.append(dict(function=new,original=old,before=identity(original),after=identity(body),
            callee_mapping=mapping,replacements=[dict(before=a.decode(),after=b.decode()) for a,b in applied],
            complete_inverse=True))
    for old,suffix in ALIASES.items():
        edits=[]
        if old=="optimizer_blob":
            edits.append((b'  v74:u64 = const() {"value":0}\n',b'  v74:u64 = const() {"value":3}\n'))
        if old=="optimizer_create":
            edits.append((b'  v6:u64 = const() {"value":0}\n',b'  v6:u64 = const() {"value":3}\n'))
            edits.append((b"  ret(v416)\n",b'''  to_kind_off:u64 = const() {"value":56}
  to_kind_at:u64 = int.add.wrap(v417,to_kind_off)
  to_kind:u64 = const() {"value":3}
  to_kind_write:u64 = call(v402,to_kind_at,to_kind) {"function":"so_uput"}
  ret(v416)
'''))
        if old=="sgd_optimizer_audit_record":
            edits.append((b'  v47:u64 = const() {"value":0}\n',b'  v47:u64 = const() {"value":3}\n'))
            edits.append((b"  branch v178 b22(v151) b23(v151,v152,v153,v154,v155,v156)\n",b'''  to_default_ok:u64 = call(v156,v168) {"function":"tosgd_word_valid"}
  to_default_one:u64 = const() {"value":1}
  to_default_bad:bool = compare.ne(to_default_ok,to_default_one)
  to_default_reject:bool = bool.or(v178,to_default_bad)
  branch to_default_reject b22(v151) b23(v151,v152,v153,v154,v155,v156)
'''))
            edits.append((b"  branch v359 b36(v324) b37(v324,v325,v326,v327,v328,v329,v330,v331,v332,v333,v334)\n",b'''  to_group_ok:u64 = call(v329,v349) {"function":"tosgd_word_valid"}
  to_group_one:u64 = const() {"value":1}
  to_group_bad:bool = compare.ne(to_group_ok,to_group_one)
  to_group_reject:bool = bool.or(v359,to_group_bad)
  branch to_group_reject b36(v324) b37(v324,v325,v326,v327,v328,v329,v330,v331,v332,v333,v334)
'''))
        if old=="optimizer_audit_entry":
            edits.append((b'''  v30:u64 = call(v12,v17) {"function":"tensor_dtype"}
  v31:u64 = const() {"value":0}
  v32:bool = compare.ne(v30,v31)
''',b'''  v30:u64 = call(v12,v17) {"function":"tosgd_parameter_valid"}
  v31:u64 = const() {"value":1}
  v32:bool = compare.ne(v30,v31)
'''))
            edits.append((b"  v560:bool = compare.ne(v558,v559)\n",b'''  to_pair:u64 = call(v528,v533,v540) {"function":"tosgd_pair_valid"}
  to_pair_one:u64 = const() {"value":1}
  to_pair_bad:bool = compare.ne(to_pair,to_pair_one)
  to_rank_bad:bool = compare.ne(v558,v559)
  v560:bool = bool.or(to_rank_bad,to_pair_bad)
'''))
            edits.append((b"  v636:u64 = int.add.wrap(v620,v635)\n",b'  v636:u64 = call(v607,v619) {"function":"rankn_shape_base"}\n'))
            edits.append((b"  v641:u64 = int.add.wrap(v614,v635)\n",b'  v641:u64 = call(v607,v612) {"function":"rankn_shape_base"}\n'))
        make(old,PREFIX+suffix,edits,MAPPING)

    for old,suffix in (("tb220_previous_base_valid","unbound_layout"),
                       ("tb220_bound_base_layout","bound_layout")):
        original=parent[old]
        edits=[neutral(original,312)]
        edits.append((b"  av256:bool = compare.eq(av238,av255)\n",b'''  to_private_offset:u64 = const() {"value":312}
  to_private_at:u64 = int.add.wrap(av232,to_private_offset)
  to_private:u64 = call(av230,to_private_at) {"function":"getw"}
  to_total_refs:u64 = int.add.wrap(av255,to_private)
  av256:bool = compare.eq(av238,to_total_refs)
'''))
        make(old,PREFIX+suffix,edits)
    original=parent["tb220_grad_layout"]
    make("tb220_grad_layout",PREFIX+"momentum_layout",[neutral(original,312)])
    original=parent["tb220_grad_valid"]
    edits=[neutral(original,336)]
    edits.append((b"  b35:bool = compare.eq(b28,b31)\n",b'''  to_private_offset:u64 = const() {"value":312}
  to_private_at:u64 = int.add.wrap(b25,to_private_offset)
  to_private:u64 = call(b23,to_private_at) {"function":"getw"}
  to_zero:u64 = const() {"value":0}
  to_limit:u64 = const() {"value":4294967295}
  to_private_limit:bool = compare.le(to_private,to_limit)
  to_counter_offset:u64 = const() {"value":336}
  to_counter_at:u64 = int.add.wrap(b25,to_counter_offset)
  to_counter:u64 = call(b23,to_counter_at) {"function":"getw"}
  to_counter_limit:bool = compare.le(to_counter,to_private)
  to_private_limits:bool = bool.and(to_private_limit,to_counter_limit)
  to_private_equal:bool = compare.eq(b28,to_private)
  b35:bool = bool.and(to_private_equal,to_private_limits)
'''))
    edits.append((b"  b37:bool = compare.le(b31,b36)\n",b"  b37:bool = compare.eq(b31,to_zero)\n"))
    make("tb220_grad_valid",PREFIX+"momentum_valid",edits,{"tb220_grad_layout":PREFIX+"momentum_layout"})
    for old,suffix in (
        ("owned_optimizer_command","previous_owned_optimizer_command"),
        ("optimizer_audit_record","previous_optimizer_audit_record"),
        ("u1542_rankn_adview_base_valid","previous_base_valid"),
        ("tb220_bound_base_layout","previous_bound_layout"),
        ("rankn_descriptor_valid","previous_descriptor_valid")):
        make(old,PREFIX+suffix)
    return added,records

