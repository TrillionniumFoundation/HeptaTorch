import ast,hashlib,json,os,pathlib,runpy,sys,time,traceback
P=pathlib.Path
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return {"path":str(p),**pin(b)}
raw=sys.stdin.buffer.read();q=json.loads(raw);out=P(q["output"]);assert out.is_absolute()and not out.exists();out.mkdir(parents=True)
put(out/"INPUT.json",raw);put(out/"CONTROL.py",sys.orig_argv[-1].encode())
R={"schema":"r47.public60018.command-model.actual.v1","started_time_ns":time.time_ns(),"pid":os.getpid(),"native_executed":False,"compiler_executed":False,"source_gate_executed":False,"Torch_executed":False}
status=1
try:
 controls=out/"controls";controls.mkdir()
 assert set(q["files"])=={"PATCH_SPEC.json","MODEL.py","FROZEN_VM.py"}
 for name,row in q["files"].items():
  b=row["text"].encode();assert pin(b)=={k:row[k]for k in("bytes","sha256")};put(controls/name,b)
  if name.endswith(".py"):ast.parse(b,str(controls/name))
 cgroup=P("/proc/self/cgroup").read_text();R["cgroup"]=cgroup
 row=next(x for x in cgroup.splitlines()if x.startswith("0::"));memory=P("/sys/fs/cgroup")/row[3:].lstrip("/")/"memory.max"
 R["memory_max_path"]=str(memory);R["memory_max"]=memory.read_text().strip();assert R["memory_max"]=="2147483648"
 def audit(event,args):
  if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("bounded command model only")
 sys.addaudithook(audit)
 sys.argv=[str(controls/"MODEL.py"),"--output",str(out/"model")]
 runpy.run_path(str(controls/"MODEL.py"),run_name="__main__")
 report_raw=(out/"model/REPORT.json").read_bytes();report=json.loads(report_raw)
 assert report["status"]=="PASS_BOUNDED_COMPLETE_COMMAND_DISPATCH_AND_PUBLICATION_MODEL_ONLY"
 assert report["wire_descriptor_states"]==80232 and report["callee_contract_states"]==640 and len(report["negative_controls"])==22
 assert all(x["detected"]for x in report["negative_controls"])
 for name,row in q["files"].items():assert(controls/name).read_bytes()==row["text"].encode()
 assert not any(x=="torch"or x.startswith("torch.")for x in sys.modules)
 R.update(status="PASS_ORIGINAL80232_640_22_COMMAND_MODEL_ONLY",report={"path":str(out/"model/REPORT.json"),**pin(report_raw)},counts={"wire_descriptor_states":80232,"callee_contract_states":640,"negative_controls":22});status=0
except BaseException as e:R.update(status="FAIL_ORIGINAL_COMMAND_MODEL",error={"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()})
finally:
 R["finished_time_ns"]=time.time_ns();p=put(out/"ACTUAL_MODEL_REPORT.json",enc(R));print(json.dumps({"status":R["status"],"actual_report":p},sort_keys=True),flush=True)
raise SystemExit(status)
