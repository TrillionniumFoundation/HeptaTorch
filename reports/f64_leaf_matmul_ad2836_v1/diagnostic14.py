import json
from pathlib import Path
N=Path("/tmp/heptatorch-root-f64ad-v8-runtime-v1/native48-v5/report.json")
T=Path("/workspace/scratch/26f138161a0c/HeptaTorch-r56-f64ad/actual-reference/actual.json")
native=json.loads(N.read_bytes());reference=json.loads(T.read_bytes());errors=[];fields=("dtype","element_size","shape","strides","numel","storage_bytes","storage_offset","version","requires_grad","is_leaf","is_view","retains_grad","logical_hex","storage_hex");compared=0
def compare(n,t,name):
 global compared
 for key in fields:
  compared+=1
  if n[key]!=t[key]:errors.append(dict(case=name,field=key,native=n[key],reference=t[key]))
for n,t in zip(native["rows"],reference["rows"]):
 assert n["name"]==t["name"] and n["spec"]==t["spec"]
 for i in range(2):compare(n["before"][i],t["before"][i],n["name"]+"/input"+str(i))
 for label in ("output_before_retain","output_after_retain"):compare(n[label],t[label],n["name"]+"/"+label)
 assert len(n["cycles"])==len(t["cycles"])==3
 for i,(nc,tc) in enumerate(zip(n["cycles"],t["cycles"])):
  assert len(nc)==len(tc)
  for ng,tg in zip(nc,tc):
   assert ng["name"]==tg["name"]
   if "gradient" in ng:compare(ng["gradient"],tg["gradient"],n["name"]+"/backward"+str(i)+"/"+ng["name"])
   else:assert ng==tg
 if t.get("freed_backward_exception") is None:errors.append(dict(case=n["name"],field="freed_backward_exception",native=5,reference=None))
out=dict(status="DIAGNOSTIC_ALL14_EQUAL" if not errors else "DIAGNOSTIC_DIFFERENCES",fields_compared=compared,differences=len(errors),errors=errors,strict_provenance_join_not_yet_performed=True)
p=N.parent/"diagnostic14.json";p.write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
print(json.dumps(out))
