#!/usr/bin/env python3
"""Bounded complete validation for F64 neg/multiply/square AD chains."""
import hashlib,json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
PREFIX="f64elementary3112_"
WRAPPED=("unary","binary","f64inplacead_node_valid")
FUNCTION=re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",re.M)
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def functions(raw):
    rows=list(FUNCTION.finditer(raw));out={r[1].decode():r[0] for r in rows}
    need(len(rows)==len(out)==len(re.findall(rb"^fn ",raw,re.M)),"complete unique HIA function population")
    return out
def rename(raw,a,b):
    x=("fn "+a+"(").encode();y=("fn "+b+"(").encode()
    need(raw.count(x)==1 and y not in raw,"one full declaration alias")
    out=raw.replace(x,y,1);need(out.replace(y,x,1)==raw,"complete alias inverse")
    return out
def edit(raw,a,b):
    a=a.encode();b=b.encode()
    need(raw.count(a)==1 and b not in raw,"single exact complete-body edit")
    out=raw.replace(a,b,1);need(out.replace(b,a,1)==raw,"whole edit inverse")
    return out,dict(before=a.decode(),after=b.decode(),count=1,complete_inverse=True)
PARENT_GEOMETRY=b'''fn f64elementary3112_parent_geometry_valid(start_s:mutbuf,start_node:u64) -> (u64) effects(read,write,trap) entry(start)
block start(start_s:mutbuf,start_node:u64)
  geometry:u64 = call(start_s,start_node) {"function":"f64ad_geometry"}
  one:u64 = const() {"value":1}
  good:bool = compare.eq(geometry,one)
  branch good fields(start_s,start_node) no()
block fields(fields_s:mutbuf,fields_node:u64)
  p:u64 = call(fields_s,fields_node) {"function":"dptr"}
  req_offset:u64 = const() {"value":32}
  req_at:u64 = int.add.wrap(p,req_offset)
  req:u64 = call(fields_s,req_at) {"function":"getw"}
  count_offset:u64 = const() {"value":8}
  count_at:u64 = int.add.wrap(p,count_offset)
  count:u64 = call(fields_s,count_at) {"function":"getw"}
  required:u64 = const() {"value":1}
  limit:u64 = const() {"value":256}
  req_good:bool = compare.eq(req,required)
  count_good:bool = compare.le(count,limit)
  both:bool = bool.and(req_good,count_good)
  branch both binding(fields_s,fields_node) no()
block binding(binding_s:mutbuf,binding_node:u64)
  bound:u64 = call(binding_s,binding_node) {"function":"f64ad_binding_valid"}
  ret(bound)
block no()
  zero:u64 = const() {"value":0}
  ret(zero)
end
'''
CHAIN=b'''fn f64inplacead_node_valid(start_s:mutbuf,start_node:u64) -> (u64) effects(read,write,trap) entry(start)
block start(start_s:mutbuf,start_node:u64)
  jump check(start_s,start_node,start_node)
block check(check_s:mutbuf,check_node:u64,check_budget:u64)
  limit_zero:u64 = const() {"value":0}
  budget_good:bool = compare.gt(check_budget,limit_zero)
  branch budget_good local(check_s,check_node,check_budget) no()
block local(local_s:mutbuf,local_node:u64,local_budget:u64)
  admitted:u64 = call(local_s,local_node) {"function":"f64elementary3112_local_node_valid"}
  local_one:u64 = const() {"value":1}
  local_good:bool = compare.eq(admitted,local_one)
  branch local_good parent(local_s,local_node,local_budget) no()
block parent(parent_s:mutbuf,parent_node:u64,parent_budget:u64)
  p:u64 = call(parent_s,parent_node) {"function":"dptr"}
  parent_offset:u64 = const() {"value":48}
  parent_at:u64 = int.add.wrap(p,parent_offset)
  previous:u64 = call(parent_s,parent_at) {"function":"getw"}
  leaf:u64 = call(parent_s,previous) {"function":"f64inplacead_leaf_valid"}
  leaf_one:u64 = const() {"value":1}
  is_leaf:bool = compare.eq(leaf,leaf_one)
  branch is_leaf yes() older(parent_s,previous,parent_budget)
block older(older_s:mutbuf,older_node:u64,older_budget:u64)
  decrement:u64 = const() {"value":1}
  remaining:u64 = int.sub.wrap(older_budget,decrement)
  jump check(older_s,older_node,remaining)
block yes()
  result_one:u64 = const() {"value":1}
  ret(result_one)
block no()
  result_zero:u64 = const() {"value":0}
  ret(result_zero)
end
'''
INPUT=b'''fn f64elementary3112_input_valid(start_s:mutbuf,start_node:u64) -> (u64) effects(read,write,trap) entry(start)
block start(start_s:mutbuf,start_node:u64)
  leaf:u64 = call(start_s,start_node) {"function":"f64inplacead_leaf_valid"}
  one:u64 = const() {"value":1}
  is_leaf:bool = compare.eq(leaf,one)
  branch is_leaf yes() chain(start_s,start_node)
block chain(chain_s:mutbuf,chain_node:u64)
  good:u64 = call(chain_s,chain_node) {"function":"f64inplacead_node_valid"}
  ret(good)
block yes()
  yes_one:u64 = const() {"value":1}
  ret(yes_one)
end
'''
def derive(old):
    frozen=json.loads((HERE/"original-functions.json").read_bytes())
    need(not any(n.startswith(PREFIX) for n in old),"fresh complete private namespace")
    for name,body in frozen["functions"].items():
        need(old.get(name)==body.encode(),"whole frozen dependency "+name)
    added={PREFIX+"parent_geometry_valid":PARENT_GEOMETRY,PREFIX+"input_valid":INPUT}
    original=old["f64inplacead_node_valid"]
    local=rename(original,"f64inplacead_node_valid",PREFIX+"local_node_valid")
    local,local_edit=edit(local,'"function":"f64inplacead_leaf_valid"',
                          '"function":"'+PREFIX+'parent_geometry_valid"')
    added[PREFIX+"local_node_valid"]=local
    replacements={"f64inplacead_node_valid":CHAIN};entry_edits={}
    for name in ("unary","binary"):
        replacements[name],entry_edits[name]=edit(old[name],'"function":"f64inplacead_leaf_valid"',
                                                 '"function":"'+PREFIX+'input_valid"')
    for name in WRAPPED:
        alias=PREFIX+"previous_"+name
        added[alias]=rename(old[name],name,alias)
    need(len(added)==6 and set(replacements)==set(WRAPPED),"three replacements and six complete additions")
    need(functions(b"".join(added.values()))==added,"all helper envelopes exact")
    local_inverse=local.replace(local_edit["after"].encode(),local_edit["before"].encode(),1)
    need(rename(local_inverse,PREFIX+"local_node_valid","f64inplacead_node_valid")==original,
         "all original local predicates restored")
    return replacements,added,dict(
        complete_original_local_validator=pin(original),local_validator=pin(local),local_edit=local_edit,
        entry_edits=entry_edits,whole_original_aliases={n:pin(old[n]) for n in WRAPPED},
        complete_borrowed_functions={n:pin(old[n]) for n in frozen["functions"]},
        full_local_saved_storage_version_binding_checks_retained=True,
        full_leaf_validator_retained=True,strictly_descending_parent_ids_retained=True,
        finite_loop_budget="root descriptor node ID, decremented after each complete admitted edge",
        all_parents_fully_checked_before_success=True,
        other_AD_families_not_admitted_by_new_input=True,
        arithmetic_backward_accumulation_release_unchanged=True)
