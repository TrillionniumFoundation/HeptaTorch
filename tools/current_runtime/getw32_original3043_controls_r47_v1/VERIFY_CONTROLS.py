"""Verify complete full3043 control bytes, all original functions, and both request inverses; no native execution."""
import ast,hashlib,json,os,stat,sys
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def stable_read(p,e):
 assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;b=f.read();z=os.fstat(f.fileno())
 assert all(getattr(a,k)==getattr(z,k)==getattr(p.stat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
 assert pin(b)=={k:e[k]for k in("bytes","sha256")};return b
def original_definitions(raw):
 text=raw.decode();lines=text.splitlines(keepends=True)
 return {n.name:"".join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def project(text,edits,reverse=False):
 for e in reversed(edits)if reverse else edits:
  a,z=(e["after"],e["before"])if reverse else(e["before"],e["after"])
  assert text.count(a)==e["count"];text=text.replace(a,z,e["count"])
 return text
def guard(event,args):
 if event=="subprocess.Popen"or event in("os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("control verifier cannot run processes")
sys.addaudithook(guard)
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
assert len(sys.argv)==4
root=Path(sys.argv[1]).absolute();manifest_raw=(root/"CONTROL_MANIFEST.json").read_bytes();assert pin(manifest_raw)["sha256"]==sys.argv[2]
manifest=json.loads(manifest_raw);raw={}
for name,e in manifest["files"].items():
 p=Path(name);assert str(p)==name and not p.is_absolute()and".."not in p.parts
 raw[name]=stable_read(root/p,e)
 if name.endswith(".py"):ast.parse(raw[name]);compile(raw[name],str(root/p),"exec")
C=raw["NATIVE_ORIGINAL3043.py"];orig=raw["history/PUBLISHED_CONTROLLER.py"];actual=raw["history/ACTUAL544_CONTROLLER.py"]
defs=original_definitions(orig);assert len(defs)==13 and original_definitions(actual)==defs==original_definitions(C)
anchor=b'\nreference_code=read(q["fixed_reference_controller"]).decode();comparer_code=read(q["strict_comparer"]).decode()\n'
assert all(x.count(anchor)==1 for x in(orig,actual,C))
tail=orig[orig.index(anchor)+1:];assert actual[actual.index(anchor)+1:]==C[C.index(anchor)+1:]==tail
assert pin(tail)=={"bytes":9567,"sha256":"fca398ce467827a70d2b856e45bd51cd2f27b82192eb85919c0f834837208de5"}
P=json.loads(raw["COMPLETE_CONTROLLER_FORWARD_INVERSE.json"])
assert P["whole_before_utf8"].encode()==orig and P["whole_after_utf8"].encode()==C and P["before"]==pin(orig)and P["after"]==pin(C)
assert project(orig.decode(),P["edits"]).encode()==C and project(C.decode(),P["edits"],True).encode()==orig
assert project(actual.decode(),P["actual_544_to_current_edits"]).encode()==C and project(C.decode(),P["actual_544_to_current_edits"],True).encode()==actual
OP=json.loads(raw["operator/COMPLETE_OPERATOR_FORWARD_INVERSE.json"])
for r in OP["files"]:
 assert r["whole_after_utf8"].encode()==raw["operator/"+r["name"]]and pin(r["whole_before_utf8"].encode())==r["before"]and pin(r["whole_after_utf8"].encode())==r["after"]
 assert project(r["whole_before_utf8"],r["edits"])==r["whole_after_utf8"]and project(r["whole_after_utf8"],r["edits"],True)==r["whole_before_utf8"]
runner=ast.parse(raw["operator/RUN_LOCAL_TASK.py"]);constant={}
for n in ast.walk(runner):
 if isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)and n.targets[0].id in("entry_pin","verifier_pin"):constant[n.targets[0].id]=ast.literal_eval(n.value)
assert constant["entry_pin"]==pin(raw["operator/LOCAL_TASK_STAGE_ENTRY.py"])and constant["verifier_pin"]==pin(raw["operator/OPERATOR_RECORDS.py"])
assert b'choices=("native3043",)'in raw["operator/RUN_LOCAL_TASK.py"]
assert pin(raw["SOURCE_COLD_CLIENT_BINDING.py"])=={"bytes":5788,"sha256":"7703507643e97851b363bb487b6a4b1f6d5dfc23dc199204835d0ffd1f3363c1"}
oldQ=json.loads(raw["history/PUBLISHED_REQUEST.json"]);actualQ=json.loads(raw["history/ACTUAL544_REQUEST.json"]);actualL=json.loads(raw["history/ACTUAL544_LAUNCH.json"])
assert actualL["stdin"].encode()==raw["history/ACTUAL544_REQUEST.json"]
proofs={}
for role in("canonical","matching"):
 q=json.loads(raw[role+"/REQUEST.json"]);p=json.loads(raw[role+"/COMPLETE_REQUEST_FORWARD_INVERSE.json"]);l=json.loads(raw[role+"/LAUNCH.json"])
 assert q["client_kind"]==role and q["worker"]==dict(path=str(root/"NATIVE_ORIGINAL3043.py"),**pin(C))
 assert q["current_control_projection"]==dict(path=str(root/"COMPLETE_CONTROLLER_FORWARD_INVERSE.json"),**pin(raw["COMPLETE_CONTROLLER_FORWARD_INVERSE.json"]))
 assert q["current_request_projection"]==dict(path=str(root/role/"COMPLETE_REQUEST_FORWARD_INVERSE.json"),**pin(raw[role+"/COMPLETE_REQUEST_FORWARD_INVERSE.json"]))
 after={k:v for k,v in q.items()if k!="current_request_projection"}
 assert p["whole_before_utf8"].encode()==raw["history/PUBLISHED_REQUEST.json"]and p["after_without_projection_pin"]==after and p["whole_after_without_projection_pin_utf8"].encode()==enc(after)
 current=dict(oldQ)
 for e in p["field_changes"]:assert current[e["key"]]==e["before"];current[e["key"]]=e["after"]
 for k,v in p["added_fields"].items():assert k not in current;current[k]=v
 assert current==after
 for k,v in p["added_fields"].items():assert current.pop(k)==v
 for e in reversed(p["field_changes"]):assert current[e["key"]]==e["after"];current[e["key"]]=e["before"]
 assert current==oldQ
 current=dict(actualQ);saved=current.pop("current_request_projection")
 for e in p["actual_544_field_changes"]:assert current[e["key"]]==e["before"];current[e["key"]]=e["after"]
 assert current==after
 for e in reversed(p["actual_544_field_changes"]):assert current[e["key"]]==e["after"];current[e["key"]]=e["before"]
 current["current_request_projection"]=saved;assert current==actualQ
 assert l["stdin"].encode()==raw[role+"/REQUEST.json"]and l["args"]==["-I","-S","-B",q["worker"]["path"]]
 for k in actualL:
  if k not in("stdin","args","idempotency_key"):assert l[k]==actualL[k]
 assert l["timeout_seconds"]==1200 and l["memory_max_bytes"]==4294967296
 assert l["env"]=={"PYTHONHASHSEED":"0"}and l["nice"]==0 and l["cpu_quota_percent"]is None
 proofs[role]=dict(request=pin(raw[role+"/REQUEST.json"]),launch=pin(raw[role+"/LAUNCH.json"]),original_request_inverse=True,actual544_request_inverse=True,resources_unchanged=True)
R=dict(status="PASS_ORIGINAL3043_STATIC_CONTROL_VERIFICATION_ONLY",controller=pin(C),original_controller=pin(orig),actual544_controller=pin(actual),original_functions={k:pin(v.encode())for k,v in defs.items()},whole_numerical_owner_tail=pin(tail),controller_forward_inverse=True,operator_forward_inverse=True,operator_internal_pins=True,roles=proofs,all_control_files=len(raw),native_executed=False,compiler_executed=False,Torch_executed=False,prefix_executed=False)
out=Path(sys.argv[3]).absolute();assert not out.exists();out.mkdir(parents=True)
data=enc(R)
with(out/"REPORT.json").open("xb")as f:f.write(data);f.flush();os.fsync(f.fileno())
assert(out/"REPORT.json").read_bytes()==data
print(json.dumps(dict(report=dict(path=str(out/"REPORT.json"),**pin(data)),status=R["status"]),sort_keys=True),flush=True)
