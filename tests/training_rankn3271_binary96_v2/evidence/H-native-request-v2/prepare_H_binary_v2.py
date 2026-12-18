#!/usr/bin/env python3
"""Whole frozen3271 controller successor for the explicit protocol-source bridge."""
import hashlib,json
from pathlib import Path
W=Path("/tmp/HeptaTorch-training-rankn3271-shared-source-v1");R=W/"repository"
OLD=W/"H-binary-request-v1";NEW=W/"H-binary-request-v2";NEW.mkdir(exist_ok=False)
P=R/"tests/training_rankn3271_binary96_v2";L=json.loads((P/"source-lock.json").read_bytes())
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def js(v):return json.dumps(v,sort_keys=True,indent=2)+"\n"
def write(p,t):
 with p.open("x") as f:f.write(t)
raw=(OLD/"H-union-binary-controller-v1.py").read_bytes();before=raw.decode()
edits=[
("H-union-binary-spec-v1.json","H-union-binary-spec-v2.json",1),
("P=D/'tests/training_rankn3271_binary96_v1'","P=D/'tests/training_rankn3271_binary96_v2'",1),
("len(gate_restore)==253","len(gate_restore)==261",1),
("len(binding_restore)==8","len(binding_restore)==16",1),
("heptatorch.training-rankn3271.binary96.complete-controller-resource.v1","heptatorch.training-rankn3271.binary96.complete-controller-resource.v2",1),
("heptatorch.training-rankn3271.binary96.complete-H-gate-attempt.v1","heptatorch.training-rankn3271.binary96.complete-H-gate-attempt.v2",1)]
current=before
for a,b,c in edits:
 assert current.count(a)==c;current=current.replace(a,b)
back=current
for a,b,c in reversed(edits):
 assert back.count(b)==c;back=back.replace(b,a)
assert back==before
assert current.split(" reports={}",1)[1]==before.split(" reports={}",1)[1]
spec=json.loads((OLD/"H-union-binary-spec-v1.json").read_bytes())
spec.update(group="/tmp/HeptaTorch-training-rankn3271-binary96-native-and-replay-v2",source_ref="03e0a087d42724513be4ea832ef6ca473dff80ce",binding_source_ref="03e0a087d42724513be4ea832ef6ca473dff80ce",gate_inputs=L["frozen_sources"],binding_inputs={})
for n,w in L["own_pins"].items():spec["binding_inputs"]["tests/training_rankn3271_binary96_v2/"+n]=w
spec["binding_inputs"]["tests/training_rankn3271_binary96_v2/source-lock.json"]=pin((P/"source-lock.json").read_bytes())
assert len(spec["gate_inputs"])==261 and len(spec["binding_inputs"])==16
assert len(spec["reader_build_inputs"])==309
write(NEW/"H-union-binary-controller-v2.py",current)
write(NEW/"H-union-binary-spec-v2.json",js(spec))
write(NEW/"basis-controller3271-v1.py",before)
write(NEW/"controller-inverse.json",js(dict(original=pin(raw),effective=pin(current.encode()),edits=[dict(before=a,after=b,count=c) for a,b,c in edits],whole_original_inverse=True,entire_native_replay_loop_byte_identical=True,all_original_resource_thresholds_unchanged=True,original_failed_output_untouched=True,native_executed=False)))
print(js(dict(controller=pin(current.encode()),spec=pin(js(spec).encode()),group=spec["group"],gate_inputs=len(spec["gate_inputs"]),own_inputs=len(spec["binding_inputs"]),whole_builder_sources=len(spec["reader_build_inputs"]),native_executed=False)))
