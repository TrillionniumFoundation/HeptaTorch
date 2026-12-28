import ast,hashlib,json,os,resource,signal,sys,time,traceback
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(30)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return dict(path=str(p),**pin(b))
qraw=sys.argv[1].encode();q=json.loads(qraw);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
put(O/"SOURCE.py",sys.orig_argv[-2].encode());put(O/"INPUTS.json",qraw)
R=dict(status="STARTING",compiler_executed=False,native_executed=False);start=time.time_ns()
try:
 t=Path(q["transport"]["path"]).read_bytes();assert pin(t)=={k:q["transport"][k]for k in("bytes","sha256")}
 files={n:b.encode()for n,b in json.loads(t)["files"].items()};assert set(files)==set(q["files"])
 mf=json.loads(files["MANIFEST.json"]);lock=json.loads(files["LOCK.json"])
 assert set(mf["files"])|{"MANIFEST.json","LOCK.json"}==set(files)==set(lock["files"])and pin(files["MANIFEST.json"])==lock["manifest"]
 for n,b in files.items():
  assert str(Path(n))==n and not Path(n).is_absolute()and ".."not in Path(n).parts and pin(b)==q["files"][n]
  if n in mf["files"]:assert pin(b)==mf["files"][n]
  if n.endswith(".py"):ast.parse(b,n);compile(b,n,"exec")
 L=json.loads(files["LAUNCH.json"]);assert L["stdin"].encode()==files["REQUEST.json"]and L["args"]==["-I","-S","-B","-c",files["COLLECT.py"].decode()]and L["env"]=={}and L["timeout_seconds"]==600 and L["memory_max_bytes"]==4294967296
 C=Path(q["controls"]);C.mkdir(parents=True,exist_ok=False);rows={n:put(C/n,b)for n,b in files.items()}
 assert {p.name for p in C.iterdir()}==set(files)
 R.update(status="PASS_READONLY65_CONTROLS_AST_MATERIALIZED",files=rows,python_AST=[n for n in files if n.endswith(".py")],native_model_source_gate_executed=False)
except BaseException as e:R.update(status="FAIL_READONLY65_CONTROLS_PREPARATION",error=dict(type=type(e).__name__,text=str(e)),traceback=traceback.format_exc())
R.update(started_ns=start,finished_ns=time.time_ns());rp=put(O/"REPORT.json",enc(R));hp=put(O/"HANDOFF.json",enc(dict(status=R["status"],report=rp)))
print(json.dumps(dict(status=R["status"],report=rp,handoff=hp),sort_keys=True));raise SystemExit(0 if R["status"].startswith("PASS_")else 1)
