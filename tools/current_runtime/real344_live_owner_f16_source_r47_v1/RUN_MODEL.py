import ast,base64,copy,hashlib,json,lzma,os,resource,sys,time,traceback,types
from pathlib import Path
started=time.monotonic()
p=json.loads("".join(sys.argv[1:]))
root=Path(p["root"])
root.mkdir(parents=True,exist_ok=True)
resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
resource.setrlimit(resource.RLIMIT_CPU,(180,180))
def pin(raw):
 if isinstance(raw,str):raw=raw.encode()
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def write(name,raw):
 if isinstance(raw,str):raw=raw.encode()
 path=root/name;path.parent.mkdir(parents=True,exist_ok=True)
 if path.exists():assert path.read_bytes()==raw,("existing artifact differs",str(path))
 else:
  with path.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 assert path.read_bytes()==raw
 return dict(path=str(path),**pin(raw))
def module(name,raw):
 m=types.ModuleType(name);exec(compile(raw,name+".py","exec"),m.__dict__);return m
files={}
try:
 for name,raw in p["files"].items():
  if name.endswith(".py"):ast.parse(raw,filename=name)
  files[name]=write("controls/"+name,raw)
 spec=json.loads(p["files"]["PATCH_SPEC.json"])
 vm=module("frozen_vm",p["files"]["original/FROZEN_VM.py"])
 orig=module("original_model",p["files"]["original/MODEL.py"])
 model=module("candidate_model",p["files"]["MODEL.py"])
 app=module("exact_apply",p["files"]["APPLY.py"])
 original_spec=json.loads(p["files"]["original/PATCH_SPEC.json"])
 parent=p["parent"];parent_raw=Path(parent["path"]).read_bytes()
 assert pin(parent_raw)=={k:parent[k]for k in("bytes","sha256")}==spec["expected_parent_index"]
 index=json.loads(parent_raw);units={};reads={}
 for name,e in index["source82"].items():
  if name.startswith("tools/current_runtime/source/units/")and name.endswith(".hepta"):
   raw=Path(e["path"]).read_bytes()
   assert pin(raw)=={k:e[k]for k in("bytes","sha256")},name
   units[name]=raw.decode();reads[name]=e
 assert len(units)==64
 updated,application=app.apply(units,spec)
 row=spec["functions"][0];owner=row["owner"]
 assert [k for k in units if units[k]!=updated[k]]==[owner]
 report,raw=model.verify(spec,vm,original_spec,orig)
 assert pin(raw)==report["full_records"]
 mutations=[]
 def reject(name,u,s):
  try:app.apply(u,s)
  except(AssertionError,KeyError):mutations.append(dict(name=name,rejected=True))
  else:raise AssertionError(("mutation accepted",name))
 u=dict(units);u[owner]=u[owner].replace(row["whole_before"],row["whole_before"]+"\n"+row["whole_before"],1)
 reject("duplicate-function",u,spec)
 u=dict(units);u[owner]=u[owner].replace(row["whole_before"],"",1)
 reject("missing-whole-preimage",u,spec)
 u=dict(units);u[owner]=u[owner].replace(row["whole_before"],row["whole_after"],1)
 reject("already-applied-not-silently-reapplied",u,spec)
 s=copy.deepcopy(spec);s["expected_parent_index"]["sha256"]="0"*64
 reject("wrong-parent-index",units,s)
 s=copy.deepcopy(spec);s["functions"][0]["owner"]="wrong.hepta"
 reject("wrong-owner",units,s)
 s=copy.deepcopy(spec);s["functions"][0]["whole_after"]+="\n"
 reject("altered-after-body",units,s)
 s=copy.deepcopy(spec);s["imports"]=[dict(name="unexpected")]
 reject("unexpected-import",units,s)
 s=copy.deepcopy(spec);s["relocations"]=[dict(name="unexpected")]
 reject("unexpected-relocation",units,s)
 complete=write("actual/COMPLETE_MODEL.json",raw)
 packed=lzma.compress(raw,format=lzma.FORMAT_XZ,preset=6)
 assert lzma.decompress(packed)==raw
 compressed=write("actual/COMPLETE_MODEL.json.xz",packed)
 encoded=base64.b64encode(packed).decode()+"\n"
 assert base64.b64decode(encoded)==packed
 encoded_record=write("actual/COMPLETE_MODEL.json.xz.b64",encoded)
 files["parent-index"]=write("actual/PARENT_SOURCE_INDEX.raw.json",parent_raw)
 report.update(actual_parent=parent,full64_source_units_read=reads,
  actual_apply=application,changed_units=[owner],apply_negative_controls=mutations,
  complete_model=complete,complete_model_xz=compressed,complete_model_base64=encoded_record,
  whole_compressed_roundtrip=True)
 files["model-report"]=write("actual/MODEL_REPORT.json",json.dumps(report,indent=2,sort_keys=True)+"\n")
 actual=dict(schema="heptatorch.real344.live-owner-f16.actual-model.v1",
  status="PASS_BOUNDED_MODEL_AND_EXACT_PARENT_APPLICATION",pid=os.getpid(),
  elapsed_seconds=time.monotonic()-started,address_space_max_bytes=2147483648,
  cpu_time_limit_seconds=180,cgroup_claim=False,compiler_executed=False,native_executed=False,
  parent_source=parent,files=files,complete_model=complete,
  complete_model_xz=compressed,complete_model_base64=encoded_record)
 result=write("actual/ACTUAL.json",json.dumps(actual,indent=2,sort_keys=True)+"\n")
 print(json.dumps(dict(status=actual["status"],actual=result,report=files["model-report"],
  states=report["states"],selector_negatives=len(report["mutations"]),
  apply_negatives=len(mutations),elapsed_seconds=actual["elapsed_seconds"]),sort_keys=True),flush=True)
except BaseException as error:
 failure=dict(schema="heptatorch.real344.live-owner-f16.actual-model.v1",status="FAIL_MODEL",
  error=repr(error),traceback=traceback.format_exc(),elapsed_seconds=time.monotonic()-started,
  pid=os.getpid(),files=files,compiler_executed=False,native_executed=False)
 record=write("actual/FAILURE.json",json.dumps(failure,indent=2,sort_keys=True)+"\n")
 print(json.dumps(dict(status="FAIL_MODEL",record=record,error=repr(error))),flush=True)
 raise
