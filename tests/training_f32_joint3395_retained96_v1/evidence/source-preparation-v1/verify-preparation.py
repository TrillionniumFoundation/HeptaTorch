import ast,hashlib,json
from pathlib import Path
W=Path("/run/HeptaTorch-training-f32-joint3395-shared-source-v1")
R=W/"repository"
P=R/"tests/training_f32_joint3395_retained96_v1"
B=json.loads((W/"retained96-complete-basis-inputs.json").read_text())
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def apply(raw,proof):
 assert pin(raw)==proof["original"]
 text=raw.decode()
 for e in proof["edits"]:
  assert text.count(e["before"])==e["count"] and e["after"] not in text
  text=text.replace(e["before"],e["after"])
 assert pin(text.encode())==proof["effective"]
 inverse=text
 for e in reversed(proof["edits"]):
  assert inverse.count(e["after"])==e["count"]
  inverse=inverse.replace(e["after"],e["before"])
 assert inverse.encode()==raw
 return dict(original=pin(raw),effective=pin(text.encode()),whole_original_source_inverse=True,edits=len(proof["edits"]))
binding=apply(B["basis_binding"].encode(),json.loads((P/"binding-derivation.json").read_bytes()))
source=apply(B["basis_source"].encode(),json.loads((P/"source-gate-derivation.json").read_bytes()))
d=json.loads((P/"derivations.json").read_bytes())
assert apply(B["previous"]["binding.py"].encode(),d["whole_previous_binding_wrapper_inverse"])["effective"]==pin((P/"binding.py").read_bytes())
for name,want in d["unchanged_original_consumers"].items():
 raw=(P/name).read_bytes()
 assert raw==B["previous"][name].encode() and pin(raw)==want
for f in P.glob("*.py"):compile(f.read_bytes(),str(f),"exec",dont_inherit=True,optimize=0)
lock=json.loads((P/"native-source-lock.json").read_bytes())
for name,want in lock["own_sources"].items():assert pin((P/name).read_bytes())==want
source_map=dict(lock["original_consumer_sources"])
for name in ("shared_static_sources","reference_static_sources"):
 for path,want in lock[name].items():
  assert path not in source_map or source_map[path]==want
  source_map[path]=want
for f in P.iterdir():
 if f.is_file():source_map[f.relative_to(R).as_posix()]=pin(f.read_bytes())
assert len(source_map)==390 and len(lock["original_consumer_sources"])==347 and len(lock["shared_static_sources"])==204
out=W/"retained96-preparation-complete.json"
result=dict(status="PASS_COMPLETE_RETAINED96_PREPARATION_AND_ORIGINAL_INVERSES",whole_original_binding=binding,whole_original_source_gate=source,previous_wrapper_inverse=d["whole_previous_binding_wrapper_inverse"],unchanged_original_consumers=d["unchanged_original_consumers"],previous_complete_source_census=347,shared_complete_source_census=204,planned_complete_source_census=390,own_sources=lock["own_sources"],actual_profile=d["fresh_actual_observed_profile"],complete390_source_gate_executed=False,native_executed=False,Torch_executed=False,previous_numerical_qualification_transferred=False)
out.write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
print(json.dumps({k:result[k] for k in ("status","planned_complete_source_census","complete390_source_gate_executed","native_executed","Torch_executed")}))
