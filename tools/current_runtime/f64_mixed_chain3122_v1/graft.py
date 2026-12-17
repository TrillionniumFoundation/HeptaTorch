#!/usr/bin/env python3
"""Complete readonly F64 linear mixed-chain admission, on the frozen elementary3118 predecessor."""
import hashlib,json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
PREFIX="f64mixed3118_"
WRAPPED=("f64elementary3112_input_valid","f64inplacead_node_valid")
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def functions(b):
    rows=list(re.finditer(rb"^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n",b,re.M|re.S))
    out={r.group(1).decode():r.group() for r in rows}
    remainder=re.sub(rb"^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n",b"",b,flags=re.M|re.S)
    need(len(out)==len(rows)==len(re.findall(rb"^fn ",b,re.M)) and remainder in (b"",b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"),"entire unique source function envelopes")
    return out
def rename(b,old,new):
    a=("fn "+old+"(").encode();z=("fn "+new+"(").encode()
    need(b.count(a)==1 and z not in b,"one complete original alias declaration")
    return b.replace(a,z,1)
STEP=b'''fn f64mixed3118_step_valid(start_s:mutbuf,start_node:u64) -> (u64) effects(read,write,trap) entry(start)
block start(start_s:mutbuf,start_node:u64)
  geometry:u64 = call(start_s,start_node) {"function":"f64elementary3112_parent_geometry_valid"}
  one:u64 = const() {"value":1}
  good:bool = compare.eq(geometry,one)
  branch good tag(start_s,start_node) no()
block tag(tag_s:mutbuf,tag_node:u64)
  p:u64 = call(tag_s,tag_node) {"function":"dptr"}
  offset:u64 = const() {"value":40}
  at:u64 = int.add.wrap(p,offset)
  op:u64 = call(tag_s,at) {"function":"getw"}
  mul:u64 = const() {"value":3}
  neg:u64 = const() {"value":6}
  square:u64 = const() {"value":51}
  is_mul:bool = compare.eq(op,mul)
  is_neg:bool = compare.eq(op,neg)
  is_square:bool = compare.eq(op,square)
  linear:bool = bool.or(is_mul,is_neg)
  elementary:bool = bool.or(linear,is_square)
  branch elementary elementary_node(tag_s,tag_node) transcendental(tag_s,tag_node,op)
block elementary_node(elementary_s:mutbuf,elementary_node:u64)
  local:u64 = call(elementary_s,elementary_node) {"function":"f64elementary3112_local_node_valid"}
  ret(local)
block transcendental(trans_s:mutbuf,trans_node:u64,trans_op:u64)
  lower:u64 = const() {"value":12}
  upper:u64 = const() {"value":15}
  ge:bool = compare.ge(trans_op,lower)
  le:bool = compare.le(trans_op,upper)
  selected:bool = bool.and(ge,le)
  branch selected transcendental_node(trans_s,trans_node) clone_tag(trans_s,trans_node,trans_op)
block transcendental_node(unary_s:mutbuf,unary_node:u64)
  unary_valid:u64 = call(unary_s,unary_node) {"function":"f64mmad2806_previous_f64ad_node_valid"}
  ret(unary_valid)
block clone_tag(clone_s:mutbuf,clone_node:u64,clone_op:u64)
  clone:u64 = const() {"value":17}
  selected_clone:bool = compare.eq(clone_op,clone)
  branch selected_clone clone_node(clone_s,clone_node) no()
block clone_node(copy_s:mutbuf,copy_node:u64)
  copy_valid:u64 = call(copy_s,copy_node) {"function":"f64mmad2806_clone_valid"}
  ret(copy_valid)
block no()
  zero:u64 = const() {"value":0}
  ret(zero)
end
'''
CHAIN=b'''fn f64mixed3118_chain_valid(start_s:mutbuf,start_node:u64) -> (u64) effects(read,write,trap) entry(start)
block start(start_s:mutbuf,start_node:u64)
  jump check(start_s,start_node,start_node)
block check(check_s:mutbuf,check_node:u64,check_budget:u64)
  zero:u64 = const() {"value":0}
  bounded:bool = compare.gt(check_budget,zero)
  branch bounded leaf(check_s,check_node,check_budget) no()
block leaf(leaf_s:mutbuf,leaf_node:u64,leaf_budget:u64)
  leaf_valid:u64 = call(leaf_s,leaf_node) {"function":"f64inplacead_leaf_valid"}
  leaf_one:u64 = const() {"value":1}
  full_leaf:bool = compare.eq(leaf_valid,leaf_one)
  branch full_leaf yes() local(leaf_s,leaf_node,leaf_budget)
block local(local_s:mutbuf,local_node:u64,local_budget:u64)
  local_valid:u64 = call(local_s,local_node) {"function":"f64mixed3118_step_valid"}
  local_one:u64 = const() {"value":1}
  full_local:bool = compare.eq(local_valid,local_one)
  branch full_local parent(local_s,local_node,local_budget) no()
block parent(parent_s:mutbuf,parent_node:u64,parent_budget:u64)
  p:u64 = call(parent_s,parent_node) {"function":"dptr"}
  offset:u64 = const() {"value":48}
  at:u64 = int.add.wrap(p,offset)
  previous:u64 = call(parent_s,at) {"function":"getw"}
  parent_zero:u64 = const() {"value":0}
  positive:bool = compare.gt(previous,parent_zero)
  strictly_older:bool = compare.lt(previous,parent_node)
  descent:bool = bool.and(positive,strictly_older)
  branch descent older(parent_s,previous,parent_budget) no()
block older(older_s:mutbuf,older_node:u64,older_budget:u64)
  decrement:u64 = const() {"value":1}
  remaining:u64 = int.sub.wrap(older_budget,decrement)
  jump check(older_s,older_node,remaining)
block yes()
  yes_one:u64 = const() {"value":1}
  ret(yes_one)
block no()
  no_zero:u64 = const() {"value":0}
  ret(no_zero)
end
'''
INPUT=b'''fn f64elementary3112_input_valid(start_s:mutbuf,start_node:u64) -> (u64) effects(read,write,trap) entry(start)
block start(start_s:mutbuf,start_node:u64)
  admitted:u64 = call(start_s,start_node) {"function":"f64mixed3118_chain_valid"}
  ret(admitted)
end
'''
NODE=b'''fn f64inplacead_node_valid(start_s:mutbuf,start_node:u64) -> (u64) effects(read,write,trap) entry(start)
block start(start_s:mutbuf,start_node:u64)
  local:u64 = call(start_s,start_node) {"function":"f64elementary3112_local_node_valid"}
  one:u64 = const() {"value":1}
  exact_elementary_root:bool = compare.eq(local,one)
  branch exact_elementary_root chain(start_s,start_node) no()
block chain(chain_s:mutbuf,chain_node:u64)
  complete:u64 = call(chain_s,chain_node) {"function":"f64mixed3118_chain_valid"}
  ret(complete)
block no()
  zero:u64 = const() {"value":0}
  ret(zero)
end
'''
def derive(old):
    frozen=json.loads((HERE/"original-functions.json").read_bytes())
    need(not any(n.startswith(PREFIX) for n in old),"fresh private namespace")
    for n,b in frozen["functions"].items():need(old.get(n)==b.encode(),"entire frozen borrowed body "+n)
    replaced={"f64elementary3112_input_valid":INPUT,"f64inplacead_node_valid":NODE}
    added={PREFIX+"step_valid":STEP,PREFIX+"chain_valid":CHAIN}
    for n in WRAPPED:added[PREFIX+"previous_"+n]=rename(old[n],n,PREFIX+"previous_"+n)
    need(len(added)==4 and set(replaced)==set(WRAPPED),"two admission replacements and four whole additions")
    need(functions(b"".join(added.values()))==added,"complete helper envelopes")
    return replaced,added,dict(whole_original_aliases={n:pin(old[n]) for n in WRAPPED},
        complete_borrowed_functions={n:pin(old[n]) for n in frozen["functions"]},
        supported_nonleaf_tags=[3,6,12,13,14,15,17,51],
        terminating_leaf_is_entire_original_validator=True,all_steps_have_original_complete_local_validator=True,
        all_saved_geometry_binding_storage_version_predicates_unchanged=True,
        root_node_validator_still_requires_elementary_tag=True,
        every_nonleaf_parent_positive_and_strictly_older=True,
        finite_loop_budget="root node ID, one decrement after each complete valid parent edge",
        admission_readonly=True,matmul_two_parent_DAG_not_added=True,
        arithmetic_VJP_accumulation_release_SGD_unchanged=True,
        prior_numerical_qualification_transferred=False)
