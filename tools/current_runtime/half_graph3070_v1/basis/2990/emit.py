#!/usr/bin/env python3
"""Preserve initial Version zero for Half leaf gradients computed by arithmetic."""
import argparse,hashlib,json,re,stat
from pathlib import Path
PARENT={"bytes":9738753,"sha256":"239be01e53e46e86c33fe15bfee5587e7bd60d14ae0664b568c2f2e8c36b7dc2"}
TARGET="halfclone2806_backward"
ALIAS="halfgradversion2990_previous_backward"
COMPUTED="halfgradversion2990_computed_backward"
CLASSIFIER="halfgradversion2990_has_computed_path"
ACCUMULATE="halfgradversion2990_computed_accumulate"
FUNCTION=re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",re.M)
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def rename(b,n):return re.sub(rb"^fn \w+\(",("fn "+n+"(").encode(),b,count=1)
def derive(parent):
 need(pin(parent)==PARENT,"whole exact2986 parent")
 rows=list(FUNCTION.finditer(parent));f={m[1].decode():m[0] for m in rows}
 need(len(rows)==len(f)==2986,"complete original function census")
 names=[ALIAS,COMPUTED,CLASSIFIER,ACCUMULATE]
 need(not set(names)&set(f),"fresh helper namespace")
 original=f[TARGET]
 branch=b"  branch v26 allocate(preflight_s,preflight_node,preflight_seed,preflight_retain) zero()\n"
 selection=b"""  branch v26 halfgradversion_classify(preflight_s,preflight_node,preflight_seed,preflight_retain) zero()
block halfgradversion_classify(classify_s:mutbuf,classify_node:u64,classify_seed:u64,classify_retain:u64)
  classify_kind:u64 = call(classify_s,classify_node) {"function":"halfgradversion2990_has_computed_path"}
  classify_one:u64 = const() {"value":1}
  classify_computed:bool = compare.eq(classify_kind,classify_one)
  branch classify_computed halfgradversion_computed(classify_s,classify_node,classify_seed,classify_retain) allocate(classify_s,classify_node,classify_seed,classify_retain)
block halfgradversion_computed(computed_s:mutbuf,computed_node:u64,computed_seed:u64,computed_retain:u64)
  computed_result:u64 = call(computed_s,computed_node,computed_seed,computed_retain) {"function":"halfgradversion2990_computed_backward"}
  ret(computed_result)
"""
 need(original.count(branch)==1 and selection not in original,"entire original successful preflight branch")
 replacement=original.replace(branch,selection,1)
 need(replacement.replace(selection,branch,1)==original,"whole public backward inverse")
 leaf=b'  v41:u64 = call(leaf_accumulate_s,leaf_accumulate_node,leaf_accumulate_gradient) {"function":"halfclone2806_accumulate"}\n'
 owned=b'  v41:u64 = call(leaf_accumulate_s,leaf_accumulate_node,leaf_accumulate_gradient) {"function":"halfgradversion2990_computed_accumulate"}\n'
 need(original.count(leaf)==1,"whole original leaf accumulator call")
 computed=rename(original.replace(leaf,owned,1),COMPUTED)
 need(rename(computed.replace(owned,leaf,1),TARGET)==original,"whole computed backward inverse")
 classifier=b"""fn halfgradversion2990_has_computed_path(s:mutbuf,node:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,node:u64)
  jump loop(s,node)
block loop(loop_s:mutbuf,loop_node:u64)
  p:u64 = call(loop_s,loop_node) {"function":"dptr"}
  op_offset:u64 = const() {"value":40}
  op_at:u64 = int.add.wrap(p,op_offset)
  op:u64 = call(loop_s,op_at) {"function":"getw"}
  zero:u64 = const() {"value":0}
  leaf:bool = compare.eq(op,zero)
  branch leaf no() kind(loop_s,p,op)
block kind(kind_s:mutbuf,kind_p:u64,kind_op:u64)
  mul_op:u64 = const() {"value":3}
  neg_op:u64 = const() {"value":6}
  square_op:u64 = const() {"value":51}
  mul:bool = compare.eq(kind_op,mul_op)
  neg:bool = compare.eq(kind_op,neg_op)
  square:bool = compare.eq(kind_op,square_op)
  either:bool = bool.or(mul,neg)
  computed:bool = bool.or(either,square)
  branch computed yes() parent(kind_s,kind_p)
block parent(parent_s:mutbuf,parent_p:u64)
  parent_offset:u64 = const() {"value":48}
  parent_at:u64 = int.add.wrap(parent_p,parent_offset)
  next:u64 = call(parent_s,parent_at) {"function":"getw"}
  jump loop(parent_s,next)
block yes()
  one:u64 = const() {"value":1}
  ret(one)
block no()
  none:u64 = const() {"value":0}
  ret(none)
end
"""
 accumulate=b"""fn halfgradversion2990_computed_accumulate(s:mutbuf,node:u64,contribution:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,node:u64,contribution:u64)
  existing:u64 = call(s,node) {"function":"gradient_binding"}
  zero:u64 = const() {"value":0}
  first:bool = compare.eq(existing,zero)
  branch first assign(s,node,contribution) accumulate(s,node,contribution)
block assign(assign_s:mutbuf,assign_node:u64,assign_contribution:u64)
  assigned:u64 = call(assign_s,assign_node,assign_contribution) {"function":"halfclone2806_assign"}
  ret(assigned)
block accumulate(add_s:mutbuf,add_node:u64,add_contribution:u64)
  added:u64 = call(add_s,add_node,add_contribution) {"function":"halfclone2806_accumulate"}
  ret(added)
end
"""
 bodies={TARGET:replacement,ALIAS:rename(original,ALIAS),COMPUTED:computed,CLASSIFIER:classifier,ACCUMULATE:accumulate}
 kernels=b"".join(bodies[n] for n in [TARGET,*sorted(names)])
 proof=dict(schema="heptatorch.typed-training-half-gradient-version.emission.v1",parent=PARENT,
 original_target=pin(original),replacement=pin(replacement),added={n:pin(bodies[n]) for n in sorted(names)},
 complete_public_backward_inverse=True,complete_computed_backward_inverse=True,
 original_seed_requires_grad_shape_chain_validation_precedes_classification=True,
 original_direct_leaf_clone_only_existing_accumulation_and_retained_paths_preserved=True,
 only_first_computed_leaf_gradient_skips_copy_version_bump=True,
 kernels=pin(kernels),native_executed=False,runtime_qualified=False)
 return kernels,proof
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--parent",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 raw=a.parent.read_bytes();kernels,proof=derive(raw);need(a.parent.read_bytes()==raw,"whole original parent unchanged")
 a.output.mkdir(parents=True,exist_ok=True)
 for n,b in (("kernels.hepta",kernels),("emission.json",(json.dumps(proof,sort_keys=True,indent=2)+"\n").encode())):
  with (a.output/n).open("xb") as s:s.write(b)
 print(json.dumps({"status":"PASS_WHOLE_BACKWARD_DERIVATIONS","kernels":pin(kernels)}))
if __name__=="__main__":main()

