"""Exact diagnostic controller custody and syntax only; no native execution."""
import ast,hashlib,json,sys
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def defs(raw):
 lines=raw.decode().splitlines(keepends=True)
 return {n.name:"".join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def transform(raw,edits):
 for e in edits:
  assert raw.count(e["before"])==e["count"];raw=raw.replace(e["before"],e["after"],e["count"])
 return raw
def reverse(raw,edits):
 for e in reversed(edits):
  assert raw.count(e["after"])==e["count"];raw=raw.replace(e["after"],e["before"],e["count"])
 return raw
root=Path(__file__).resolve().parent
lock=json.loads((root/"MANIFEST_LOCK.json").read_bytes());mraw=(root/"CONTROL_MANIFEST.json").read_bytes()
assert pin(mraw)==lock["manifest"];m=json.loads(mraw)
files={}
for n,e in m["files"].items():
 raw=(root/n).read_bytes();assert pin(raw)==e;files[n]=raw
 if n.endswith(".py"):ast.parse(raw);compile(raw,str(root/n),"exec")
parent=files["parent/NATIVE_ORIGINAL3043.py"];worker=files["NATIVE_DIAGNOSTIC128.py"]
assert pin(parent)=={"bytes":29175,"sha256":"f5cdbcf4ecde73794819f3201b6b8128cfa572976faac07c5553c8350f37bb7f"}
assert len(defs(parent))==13 and defs(parent)==defs(worker)
r=json.loads(files["COMPLETE_PARENT_TO_DIAGNOSTIC_CONTROLLER_INVERSE.json"])
assert r["whole_before_utf8"].encode()==parent and r["whole_after_utf8"].encode()==worker
assert transform(parent.decode(),r["edits"]).encode()==worker
assert reverse(worker.decode(),r["edits"]).encode()==parent
cp=json.loads(files["COMPLETE_CONTROLLER_FORWARD_INVERSE.json"])
assert transform(cp["whole_before_utf8"],cp["edits"]).encode()==worker
assert reverse(worker.decode(),cp["edits"])==cp["whole_before_utf8"]
assert transform(files["parent/ACTUAL544_CONTROLLER.py"].decode(),cp["actual_544_to_current_edits"]).encode()==worker
assert reverse(worker.decode(),cp["actual_544_to_current_edits"]).encode()==files["parent/ACTUAL544_CONTROLLER.py"]
assert cp["diagnostic_from_original3043"]==r
q=json.loads(files["REQUEST.json"]);oldq=json.loads(files["parent/REQUEST.json"])
reqinv=json.loads(files["COMPLETE_PARENT_TO_DIAGNOSTIC_REQUEST_INVERSE.json"])
assert reqinv["whole_before_utf8"].encode()==files["parent/REQUEST.json"]and reqinv["whole_after_utf8"].encode()==files["REQUEST.json"]
v=dict(oldq)
for e in reqinv["changes"]:assert v[e["key"]]==e["before"];v[e["key"]]=e["after"]
assert v==q
for e in reversed(reqinv["changes"]):assert v[e["key"]]==e["after"];v[e["key"]]=e["before"]
assert v==oldq
rp=json.loads(files["COMPLETE_REQUEST_FORWARD_INVERSE.json"])
assert rp["after_without_projection_pin"]=={k:v for k,v in q.items()if k!="current_request_projection"}
v=json.loads(rp["whole_before_utf8"])
for e in rp["field_changes"]:assert v[e["key"]]==e["before"];v[e["key"]]=e["after"]
for k,value in rp["added_fields"].items():assert k not in v;v[k]=value
assert v==rp["after_without_projection_pin"]
actualq=json.loads(files["parent/ACTUAL544_REQUEST.json"]);v=dict(actualq);prior=v.pop("current_request_projection")
for e in rp["actual_544_field_changes"]:assert v[e["key"]]==e["before"];v[e["key"]]=e["after"]
assert v==rp["after_without_projection_pin"]
for e in reversed(rp["actual_544_field_changes"]):assert v[e["key"]]==e["after"];v[e["key"]]=e["before"]
v["current_request_projection"]=prior;assert v==actualq
assert q["new_execution_contract"]["selected_case_ids"]==list(range(512,640))
assert q["new_execution_contract"]["reference_population"]==3043
assert q["new_execution_contract"]["full3043_qualification"]is False
assert q["current_source_contract"]["diagnostic"]["observer"]==dict(path=str(root/"CPU_OBSERVER.py"),**pin(files["CPU_OBSERVER.py"]))
for n in("plan","reference","reference_authority","owner_dependencies","fixed_reference_controller","strict_comparer","common","python","client_kind"):
 assert q[n]==oldq[n]
baseline=files["baseline/NATIVE_DIAGNOSTIC128.original.py"];baselineq=json.loads(files["baseline/REQUEST.original.json"])
assert pin(baseline)=={"bytes":35603,"sha256":"71fc38eb5348e34d32b12d4d26d15305668ebde10c21cf3f2c15f9f9d9b570ab"}
assert pin(files["baseline/REQUEST.original.json"])=={"bytes":44177,"sha256":"f6b2c2a632343d8049d3ad414551154992e3a4c62cbe968e040975b7ea5e13fb"}
assert defs(baseline)==defs(worker)
paired=cp["paired_from_original128"]
assert paired==json.loads(files["COMPLETE_BASELINE128_TO_PAIRED_CONTROLLER_INVERSE.json"])
assert paired["whole_before_utf8"].encode()==baseline and paired["whole_after_utf8"].encode()==worker
assert transform(baseline.decode(),paired["edits"]).encode()==worker and reverse(worker.decode(),paired["edits"]).encode()==baseline
tail_anchor=b'\nreference_code=read(q["fixed_reference_controller"]).decode();comparer_code=read(q["strict_comparer"]).decode()\n'
assert baseline.count(tail_anchor)==worker.count(tail_anchor)==1
assert worker[worker.index(tail_anchor):]==baseline[baseline.index(tail_anchor):]
assert pin(worker[worker.index(tail_anchor):])=={"bytes":12094,"sha256":"c310a00f0fc09e24bc87db5add50e7777979a94a834bfa440dc3a3c18cc5ba92"}
assert pin(files["CPU_OBSERVER.py"])=={"bytes":14382,"sha256":"ec243eeb8fc9bab0376be082339301dcbf9ef1bc94ee5479788c360b74261d2f"}
pairedq=rp["paired_from_original128"]
assert pairedq["whole_before_utf8"].encode()==files["baseline/REQUEST.original.json"]
assert pairedq["after_without_projection_pin"]=={k:v for k,v in q.items()if k!="current_request_projection"}
v=dict(baselineq);prior=v.pop("current_request_projection")
allowed={"binding","binding_request","client_root","cold_authority","cold_report","current_control_projection","current_source_contract","native","output","source_index","worker"}
assert len({e["key"]for e in pairedq["changes"]})==len(pairedq["changes"])
for e in pairedq["changes"]:
 assert e["key"]in allowed and v[e["key"]]==e["before"];v[e["key"]]=e["after"]
assert v==pairedq["after_without_projection_pin"]
for e in reversed(pairedq["changes"]):assert v[e["key"]]==e["after"];v[e["key"]]=e["before"]
v["current_request_projection"]=prior;assert v==baselineq
assert q["source_index"]!=baselineq["source_index"]and q["native"]!=baselineq["native"]
br=json.loads(files["COMPLETE_BINDING_FORWARD_INVERSE.json"])
assert br["whole_after_utf8"].encode()==files["SOURCE_COLD_CLIENT_BINDING.py"]
assert transform(br["whole_before_utf8"],br["edits"])==br["whole_after_utf8"]
assert reverse(br["whole_after_utf8"],br["edits"])==br["whole_before_utf8"]
launch=json.loads(files["LAUNCH.json"])
assert launch["stdin"].encode()==files["REQUEST.json"]and launch["args"]==["-I","-S","-B",q["worker"]["path"]]
assert launch["timeout_seconds"]==1200 and launch["memory_max_bytes"]==4294967296
assert launch["env"]=={"PYTHONHASHSEED":"0"}and launch["nice"]==0 and launch["cpu_quota_percent"]is None
op=json.loads(files["COMPLETE_OPERATOR_AND_PREFIX_INVERSES.json"])
for n,r in list(op["revisions"].items())+list(op["paired_revisions"].items()):
 assert files[n]==r["whole_after_utf8"].encode()and pin(files[n])==r["after"]
 assert pin(r["whole_before_utf8"].encode())==r["before"]
 assert transform(r["whole_before_utf8"],r["edits"])==r["whole_after_utf8"]
 assert reverse(r["whole_after_utf8"],r["edits"])==r["whole_before_utf8"]
obs={};exec(compile(files["CPU_OBSERVER.py"],str(root/"CPU_OBSERVER.py"),"exec"),obs)
import struct
for opcode,sub,action,expected in[(96,7,2,"96/7/2"),(96,7,3,"other"),(57,0,0,"other")]:
 body=b"HTINSP01"+struct.pack("<3Q",1,96,1)+struct.pack("<8Q",opcode,23,sub,action,0,0,0,0)
 assert obs["command_group"](body)[0]==expected
assert obs["command_group"](b"")[0]=="other"
combined_code=json.loads(files["COMPLETE_UNROLL_TO_COMBINED_CODE_INVERSES.json"])
for n,r in combined_code["files"].items():
 assert files[n]==r["whole_after_utf8"].encode()and pin(files[n])==r["after"]
 assert pin(r["whole_before_utf8"].encode())==r["before"]
 assert transform(r["whole_before_utf8"],r["edits"])==r["whole_after_utf8"]
 assert reverse(r["whole_after_utf8"],r["edits"])==r["whole_before_utf8"]
address_code=combined_code["address_layer"]
assert address_code["schema"]=="r47.query96.combined-to-address.complete-code-inverse.v1"
for n,r in address_code["files"].items():
 assert files[n]==r["whole_after_utf8"].encode()and pin(files[n])==r["after"]
 assert pin(r["whole_before_utf8"].encode())==r["before"]
 assert transform(r["whole_before_utf8"],r["edits"])==r["whole_after_utf8"]
 assert reverse(r["whole_after_utf8"],r["edits"])==r["whole_before_utf8"]
report=dict(status="PASS_DIAGNOSTIC_CONTROLS_AST_AND_COMPLETE_INVERSES_ONLY",files=len(files),original_definitions=13,
 worker=pin(worker),original_parent=pin(parent),edits=len(cp["diagnostic_from_original3043"]["edits"]),
 exact_ids=list(range(512,640)),native_executed=False,full3043_qualification=False,
 observers_not_instantiated=True,physical_clients_unchanged=True,source_and_native_explicitly_rebound=True,baseline128_whole_numerical_owner_replay_tail_unchanged=True)
print(json.dumps(report,sort_keys=True),flush=True)
