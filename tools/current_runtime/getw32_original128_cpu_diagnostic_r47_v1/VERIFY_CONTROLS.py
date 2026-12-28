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
for n in("native","source_index","binding","binding_request","plan","reference","reference_authority","owner_dependencies","fixed_reference_controller","strict_comparer","common","python","client_root","client_kind"):
 assert q[n]==oldq[n]
launch=json.loads(files["LAUNCH.json"])
assert launch["stdin"].encode()==files["REQUEST.json"]and launch["args"]==["-I","-S","-B",q["worker"]["path"]]
assert launch["timeout_seconds"]==1200 and launch["memory_max_bytes"]==4294967296
assert launch["env"]=={"PYTHONHASHSEED":"0"}and launch["nice"]==0 and launch["cpu_quota_percent"]is None
op=json.loads(files["COMPLETE_OPERATOR_AND_PREFIX_INVERSES.json"])
for n,r in op["revisions"].items():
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
report=dict(status="PASS_DIAGNOSTIC_CONTROLS_AST_AND_COMPLETE_INVERSES_ONLY",files=len(files),original_definitions=13,
 worker=pin(worker),original_parent=pin(parent),edits=len(cp["diagnostic_from_original3043"]["edits"]),
 exact_ids=list(range(512,640)),native_executed=False,full3043_qualification=False,
 observers_not_instantiated=True,physical_source_native_clients_unchanged=True)
print(json.dumps(report,sort_keys=True),flush=True)
