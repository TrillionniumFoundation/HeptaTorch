#!/usr/bin/env python3
"""Actual pinned Torch48 empty-gradient SGD observations with whole original lifecycle."""
import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
ORIGINAL=ROOT/"tests/rankn_minmax_v1/reference.py"
ORIGINAL_SHA="39c9c306ed9ff2261e51bd9083599bfba9f33ff41bde9d58f69164ed44f65439"
def collect(torch,pin,helper,cases,sample):
 import gc,struct
 recipe=sample["recipe"];backing=bytearray.fromhex(recipe["physical_hex"])
 base=torch.frombuffer(backing,dtype=torch.float64)
 parameter=torch.as_strided(base,recipe["shape"],recipe["strides"],recipe["offset"]).detach().requires_grad_(sample["requires_grad"])
 alias=parameter.detach()
 def value(tensor):
  v=int(tensor._version);snapshot=helper.snapshot(tensor,pin);identity=helper.identity(tensor)
  identity["retains_grad"]=bool(tensor.retains_grad)
  pin.need(v==int(tensor._version)==snapshot["version"]==identity["version"],"whole snapshots preserve Version")
  return dict(snapshot=snapshot,identity=identity)
 def state():
  pin.need(parameter.grad is None and alias.grad is None,"both actual gradient bindings absent")
  return dict(parameter=value(parameter),alias=value(alias),gradient=None,alias_gradient=None)
 initial=state();s=initial["parameter"]["snapshot"];i=initial["parameter"]["identity"]
 pin.need(s["dtype"]=="torch.float64" and s["width"]==8 and s["shape"]==recipe["shape"] and s["strides"]==recipe["strides"] and s["offset"]==recipe["offset"] and s["physical_hex"]==recipe["physical_hex"] and s["version"]==0 and not s["is_view"],"whole literal physical parameter")
 pin.need(i["requires_grad"]==sample["requires_grad"] and i["is_leaf"] and i["grad_fn"] is None,"actual direct-leaf gradient domain")
 pin.need(initial["alias"]["identity"]["tensor_impl"]!=i["tensor_impl"] and initial["alias"]["identity"]["storage_impl"]==i["storage_impl"] and not initial["alias"]["identity"]["requires_grad"],"distinct detached alias with shared whole Storage")
 lr=struct.unpack("<f",struct.pack("<I",sample["lr_word"]))[0]
 optimizer=torch.optim.SGD([parameter],lr=lr,momentum=0,weight_decay=0,foreach=False,fused=False)
 pin.need(state()==initial and not optimizer.state,"SGD construction preserves both complete inputs")
 results=[]
 for action in sample["actions"]:
  before=state();returned=optimizer.step();after=state()
  pin.need(returned is None and before==initial==after and not optimizer.state,"actual empty-gradient step preserves every byte, identity, Version, geometry and both absent gradients")
  results.append(dict(action=action,status="success",native_status=0,before=before,after=after,returned_none=True,optimizer_state_empty=True))
 surviving=value(alias);optimizer=None;parameter=None;base=None;backing=None;gc.collect()
 pin.need(value(alias)==surviving==initial["alias"],"whole detached alias survives source and optimizer release")
 observation=dict(id=sample["id"],input_sha256=cases.digest(sample),initial=initial,results=results,calls=len(results),alias_after_parameter_release=surviving,actual_sgd_calls=len(results),actual_Torch_executed=True,native_executed=False,expected_values_versions_layouts_calculated_by_host=False)
 alias=None;gc.collect();return observation

raw=ORIGINAL.read_bytes()
if hashlib.sha256(raw).hexdigest()!=ORIGINAL_SHA:raise ValueError("entire fixed original reference")
source=raw.decode()
edits=json.loads("[[\"def collect(torch, pin, helper, cases, sample):\",\"def historical_unused_collect(torch, pin, helper, cases, sample):\",1],[\"heptatorch.rankn-minmax.\",\"heptatorch.f64-sgd-empty.\",2],[\"and len(rows) == fixed[\\\"cases\\\"] == 1029\",\"and len(rows) == fixed[\\\"cases\\\"] == 48\",1],[\"and sum(len(row[\\\"actions\\\"]) for row in rows) == fixed[\\\"calls\\\"] == 2058,\",\"and sum(len(row[\\\"actions\\\"]) for row in rows) == fixed[\\\"calls\\\"] == 144,\",1],[\"(\\\"cases.py\\\", \\\"reference.py\\\", \\\"collect_reference.py\\\", \\\"inputs-lock.json\\\")\",\"(\\\"cases.py\\\", \\\"cases.json\\\", \\\"reference.py\\\", \\\"collect_reference.py\\\", \\\"inputs-lock.json\\\")\",1],[\"fcntl.flock(lock, fcntl.LOCK_EX)\",\"fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)\",1]]")
for before,after,count in edits:
 if source.count(before)!=count or after in source:raise ValueError("exact complete lifecycle specialization")
 source=source.replace(before,after)
inverse=source
for before,after,count in reversed(edits):
 if inverse.count(after)!=count:raise ValueError("whole original reference inverse count")
 inverse=inverse.replace(after,before)
if inverse.encode()!=raw or ORIGINAL.read_bytes()!=raw:raise ValueError("whole original lifecycle inverse")
DERIVATION=dict(original_sha256=ORIGINAL_SHA,effective_sha256=hashlib.sha256(source.encode()).hexdigest(),entire_original_source_inverse=True,original_process_library_and_EOF_predicates_unchanged=True,lock_changed_only_to_nonblocking=True,complete_literal_fixture_added_to_input_census=True,cases=48,events=144,actual_sgd_calls=144,backward_calls=0,error_events=0,numerical_qualification_granted=False,edits=[dict(before=a,after=b,occurrences=n) for a,b,n in edits])
scope=dict(__name__="f64_sgd_empty_complete_actual_reference",__file__=str(Path(__file__).resolve()),collect=collect)
exec(compile(source,str(HERE/"derived-reference.py"),"exec",dont_inherit=True,optimize=0),scope)
main=scope["main"]
if __name__=="__main__":main()
