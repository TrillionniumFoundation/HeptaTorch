#!/usr/bin/env python3
"""Literal fixed Torch F64 two-input add/mul observations, without expected-value synthesis."""
import hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
ORIGINAL=ROOT/"tests/rankn_minmax_v1/reference.py"
ORIGINAL_SHA="39c9c306ed9ff2261e51bd9083599bfba9f33ff41bde9d58f69164ed44f65439"

def collect(torch,pin,helper,cases,sample):
 import gc,itertools,struct
 def make(recipe,requires):
  backing=bytearray.fromhex(recipe["physical_hex"])
  base=torch.frombuffer(backing,dtype=torch.float64)
  value=torch.as_strided(base,recipe["shape"],recipe["strides"],recipe["offset"]).detach().requires_grad_(requires)
  return value,base,backing
 left,left_base,left_backing=make(sample["tensors"][0],sample["requires_grad"][0])
 if sample["shared_parent"]:
  right=left;right_base=right_backing=None
 else:right,right_base,right_backing=make(sample["tensors"][1],sample["requires_grad"][1])
 target=torch.add(left,right) if sample["operation"]=="add" else torch.mul(left,right)
 if sample["retained"]:target.retain_grad()
 def value(tensor):
  if tensor is None:return None
  v=int(tensor._version);snapshot=helper.snapshot(tensor,pin);identity=helper.identity(tensor)
  identity["retains_grad"]=bool(tensor.retains_grad)
  pin.need(v==int(tensor._version)==snapshot["version"]==identity["version"],"observation must not mutate Version")
  return dict(snapshot=snapshot,identity=identity,raw_version_before_snapshot=v,raw_version_after_snapshot=int(tensor._version))
 def subject(side):
  current=left if side==0 else right
  if current is not None:return current
  if not sample["requires_grad"][side]:return None
  edges=target.grad_fn.next_functions
  pin.need(len(edges)==2 and type(edges[side][0]).__name__=="AccumulateGrad","actual surviving direct-leaf autograd edge")
  return edges[side][0].variable
 def state():
  a,b=subject(0),subject(1)
  return dict(left=value(a),right=value(b),target=value(target),
   left_gradient=value(a.grad) if a is not None and a.requires_grad else None,
   right_gradient=value(b.grad) if b is not None and b.requires_grad else None,
   target_gradient=value(target.grad) if sample["retained"] else None)
 initial=state()
 for i,name in enumerate(("left","right")):
  actual=initial[name];recipe=sample["tensors"][i];snap=actual["snapshot"]
  pin.need(snap["dtype"]=="torch.float64" and snap["width"]==8 and snap["shape"]==recipe["shape"]
   and snap["strides"]==recipe["strides"] and snap["offset"]==recipe["offset"] and snap["physical_hex"]==recipe["physical_hex"]
   and not snap["is_view"] and snap["version"]==0 and actual["identity"]["is_leaf"]
   and actual["identity"]["requires_grad"]==sample["requires_grad"][i],"entire actual literal source")
 pin.need(initial["target"]["identity"]["grad_fn"]=={"add":"AddBackward0","mul":"MulBackward0"}[sample["operation"]]
  and initial["target"]["identity"]["requires_grad"] and not initial["target"]["identity"]["is_leaf"]
  and not initial["target"]["snapshot"]["is_view"],"actual native differentiable binary operator")
 if sample["shared_parent"]:
  pin.need(initial["left"]==initial["right"],"same actual leaf and storage in both edges")
 shape=[int(x) for x in target.shape]
 strides=[];running=1
 for n in reversed(shape):strides.insert(0,running);running*=max(n,1)
 seeds=[];seed_roots=[];seed_backings=[]
 patterns=((0x3ff0000000000000,0xc000000000000000,0x3fe0000000000000),
           (0xbff0000000000000,0x4008000000000000,0x4000000000000000),
           (0x3fe0000000000000,0x3ff0000000000000,0xc010000000000000))
 count=1
 for n in shape:count*=n
 for pattern in patterns:
  physical=b"".join(struct.pack("<Q",pattern[i%len(pattern)]) for i in range(max(count,1)))
  seed,base,backing=make(dict(shape=shape,strides=strides,offset=0,physical_hex=physical.hex()),False)
  seeds.append(seed);seed_roots.append(base);seed_backings.append(backing)
 seeds_before=[value(seed) for seed in seeds]
 held=[];held_ids=set();held_created=[];results=[];actual_backward=actual_mutation=0
 for event_index,action in enumerate(sample["actions"]):
  event=dict(action=action,before=state(),public_variables_before=[left is not None,right is not None])
  if action.startswith("release_"):
   if action in ("release_left","release_both"):left=None
   if action in ("release_right","release_both"):right=None
   gc.collect();event.update(status="success",actual_Torch_operator_calls=0)
  elif action.startswith("mutate_"):
   side=0 if action=="mutate_left" else 1
   with torch.no_grad():subject(side).fill_(1.25)
   actual_mutation+=1;event.update(status="success",side=side,fill_value=1.25,actual_Torch_operator_calls=1)
  else:
   pin.need(action.startswith("backward_"),"only literal frozen operations")
   if action in ("backward_saved_error","backward_freed_error"):seed_index=1;retain=False
   elif action=="backward_free":seed_index=0;retain=False
   else:seed_index=int(action.rsplit("_",1)[1]);retain=seed_index<2
   event.update(seed_index=seed_index,retain_graph=retain,create_graph=False,actual_Torch_operator_calls=1)
   actual_backward+=1
   try:target.backward(seeds[seed_index],retain_graph=retain,create_graph=False)
   except RuntimeError as error:
    event.update(status="error",exception_type=type(error).__name__,message=str(error))
   else:
    event["status"]="success"
    for label,tensor in (("left_gradient",subject(0).grad if sample["requires_grad"][0] else None),
                         ("right_gradient",subject(1).grad if sample["requires_grad"][1] else None),
                         ("target_gradient",target.grad if sample["retained"] else None)):
     if tensor is not None and int(tensor._cdata) not in held_ids:
      held_ids.add(int(tensor._cdata));held.append(tensor)
      held_created.append(dict(event=event_index,label=label,first=value(tensor)))
  event["after"]=state();event["public_variables_after"]=[left is not None,right is not None]
  if event["status"]=="error":
   pin.need(not sample["retained"] and event["before"]==event["after"],"fixed atomic-compatible genuine Saved errors preserve all before/after fields")
  results.append(event)
 pin.need([r["action"] for r in results]==sample["actions"] and sum(r["status"]=="error" for r in results)==sample["error_events"],"all actual fixed events and expected genuine error count")
 final=state();left=right=None;gc.collect();surviving=state()
 for key in ("target","target_gradient","left_gradient","right_gradient"):
  pin.need(surviving[key]==final[key],"actual graph/gradients survive both source Python releases")
 for i,key in enumerate(("left","right")):
  if sample["requires_grad"][i]:pin.need(surviving[key]==final[key],"actual AccumulateGrad keeps the released differentiable parent alive")
 seeds_after=[value(seed) for seed in seeds]
 pin.need(seeds_before==seeds_after,"entire externally held seed values/identities/Versions remain unchanged")
 out=dict(id=sample["id"],input_sha256=cases.digest(sample),scope=sample["scope"],initial=initial,results=results,calls=len(results),
  held_seeds_before=seeds_before,held_seeds_after=seeds_after,held_gradient_creation=held_created,
  held_gradients_after=[value(t) for t in held],final=final,final_surviving_graph=surviving,
  actual_forward_calls=1,actual_backward_calls=actual_backward,actual_mutation_calls=actual_mutation,
  actual_Torch_executed=True,native_executed=False,expected_gradient_values_versions_layouts_calculated_by_host=False)
 target=left=right=left_base=right_base=left_backing=right_backing=None
 seeds.clear();seed_roots.clear();seed_backings.clear();held.clear();gc.collect()
 return out

raw=ORIGINAL.read_bytes()
if hashlib.sha256(raw).hexdigest()!=ORIGINAL_SHA:raise ValueError("entire original reference lifecycle")
source=raw.decode()
edits=[
("def collect(torch, pin, helper, cases, sample):","def historical_unused_collect(torch, pin, helper, cases, sample):",1),
("heptatorch.rankn-minmax.","heptatorch.f64-binary-ad.",2),
('and len(rows) == fixed["cases"] == 1029','and len(rows) == fixed["cases"] == 96',1),
('and sum(len(row["actions"]) for row in rows) == fixed["calls"] == 2058,','and sum(len(row["actions"]) for row in rows) == fixed["calls"] == 294,',1),
('("cases.py", "reference.py", "collect_reference.py", "inputs-lock.json")','("cases.py", "cases.json", "reference.py", "collect_reference.py", "inputs-lock.json")',1),
("fcntl.flock(lock, fcntl.LOCK_EX)","fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)",1)]
for before,after,count in edits:
 if source.count(before)!=count or after in source:raise ValueError("one exact complete lifecycle edit")
 source=source.replace(before,after)
inverse=source
for before,after,count in reversed(edits):
 if inverse.count(after)!=count:raise ValueError("complete inverse cardinality")
 inverse=inverse.replace(after,before)
if inverse.encode()!=raw or ORIGINAL.read_bytes()!=raw:raise ValueError("entire unchanged original reference inverse")
DERIVATION=dict(original_sha256=ORIGINAL_SHA,effective_sha256=hashlib.sha256(source.encode()).hexdigest(),
 entire_original_source_inverse=True,original_process_library_and_EOF_predicates_unchanged=True,
 lock_changed_only_to_nonblocking=True,complete_literal_fixture_added_to_input_census=True,
 cases=96,events=294,forward_calls=96,backward_calls=270,error_events=12,numerical_qualification_granted=False,
 edits=[dict(before=a,after=b,occurrences=n) for a,b,n in edits])
scope=dict(__name__="f64_binary_ad_complete_actual_reference",__file__=str(Path(__file__).resolve()),collect=collect)
exec(compile(source,str(HERE/"derived-reference.py"),"exec",dont_inherit=True,optimize=0),scope)
main=scope["main"]
if __name__=="__main__":main()
