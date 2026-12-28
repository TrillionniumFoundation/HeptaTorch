"""Create exact isolated controls and inspect Python AST; execute no HIA model."""
import argparse,ast,hashlib,json,os,resource,signal,stat,sys,time,traceback,types
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(20,20));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(60)
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary absolute input")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link input");raw=f.read();z=os.fstat(f.fileno())
 c=p.lstat();need(all(getattr(a,k)==getattr(z,k)==getattr(c,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable whole input")
 if e is not None:need(pin(raw)=={k:e[k]for k in("bytes","sha256")},"complete input pin "+str(p))
 return raw
def put(p,raw):
 p=Path(p);need(not any(x.is_symlink()for x in(p,*p.parents)),"ordinary new output")
 with p.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 need(read(p)==raw,"complete output readback");return dict(path=str(p),**pin(raw))
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--request",required=True);ap.add_argument("--request-sha256",required=True);a=ap.parse_args()
 qr=read(a.request);need(pin(qr)["sha256"]==a.request_sha256,"preparation request");q=json.loads(qr)
 out=Path(q["output"]);controls=Path(q["control_directory"]);need(not out.exists()and not controls.exists(),"two fresh isolated directories");out.mkdir();controls.mkdir()
 put(out/"SCRIPT.py",read(__file__));put(out/"REQUEST.json",qr)
 R=dict(schema=q["schema"],status="STARTING",host="desktop",started_ns=time.time_ns(),model_executed=False,SOURCE_executed=False,native_executed=False,limits=dict(cpu_seconds=20,address_space_bytes=536870912,alarm_seconds=60))
 started=time.monotonic();files={};original={}
 try:
  old=Path(q["original_directory"]);mr=read(q["original_manifest"]["path"],q["original_manifest"]);om=json.loads(mr)
  for name,e in om["files"].items():need(Path(name).name==name,"flat original controls");original[name]=read(old/name,e)
  files=dict(original)
  for name,e in q["sources"].items():files[name]=read(e["path"],e)
  for name,e in q["inline"].items():
   raw=e["whole_utf8"].encode();need(pin(raw)=={k:e[k]for k in("bytes","sha256")},"inline complete pin");files[name]=raw
  P=json.loads(files["OWNER_GETTER3_SPEC_PROJECTION.json"]);S=json.loads(files["SPEC38.original.json"])
  need(pin(files["SPEC38.original.json"])==P["before"],"original38 projection pin")
  for name,row in P["added_functions"].items():need(name not in S["functions"],"strictly new forwarding names");S["functions"][name]=row
  for name,row in P["added_top_level"].items():need(name not in S,"strictly new component declaration");S[name]=row
  sr=(json.dumps(S,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode();need(pin(sr)==P["after"],"whole41 exact specification");files["SPEC.json"]=sr
  for name,row in P["added_functions"].items():need(S["functions"].pop(name)==row,"exact added row inverse")
  for name,row in P["added_top_level"].items():need(S.pop(name)==row,"exact added declaration inverse")
  need((json.dumps(S,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode()==files["SPEC38.original.json"],"complete original38 restored")
  ci=json.loads(files["OWNER_GETTER3_CONTROLLER_INVERSE.json"]);text=ci["before"]["whole_utf8"]
  need(text.encode()==original["MODEL_CONTROLLER.py"],"original controller source")
  for e in ci["edits"]:need(text.count(e["before"])==1,"unique controller forward");text=text.replace(e["before"],e["after"],1)
  need(text.encode()==files["MODEL_CONTROLLER.py"]and text==ci["after"]["whole_utf8"],"whole controller forward")
  for e in reversed(ci["edits"]):need(text.count(e["after"])==1,"unique controller inverse");text=text.replace(e["after"],e["before"],1)
  need(text.encode()==original["MODEL_CONTROLLER.py"],"whole controller inverse")
  for f in json.loads(files["OWNER_GETTER3_REQUEST_INVERSE.json"])["files"]:
   need(f["before"]["whole_utf8"].encode()==original[f["name"]]and f["after"]["whole_utf8"].encode()==files[f["name"]],"complete original and new request")
   text=f["before"]["whole_utf8"]
   for e in f["exact_edits"]:need(text.count(e["before"])==1,"request unique");text=text.replace(e["before"],e["after"],1)
   need(text==f["after"]["whole_utf8"],"request whole forward")
   for e in reversed(f["exact_edits"]):need(text.count(e["after"])==1,"request inverse unique");text=text.replace(e["after"],e["before"],1)
   need(text==f["before"]["whole_utf8"],"request whole inverse")
  manifest=q["expected_manifest"]["whole_utf8"].encode();need(pin(manifest)=={k:q["expected_manifest"][k]for k in("bytes","sha256")},"exact final manifest")
  M=json.loads(manifest);need(set(files)==set(M["files"]),"complete control membership")
  for name,raw in files.items():need(pin(raw)==M["files"][name],"every control whole identity "+name)
  for name in("RUN_MODEL.py","ORIGINAL_SOURCE_SUPERVISOR.py","LOCAL_STAGE_ENTRY.py"):need(files[name]==original[name],"unchanged actual resource supervisor "+name)
  py=[]
  for name,raw in files.items():
   if name.endswith(".py"):ast.parse(raw,filename=name);compile(raw,name,"exec");py.append(name)
  R["AST_compile_files"]=py
  V=types.ModuleType("_fixed_getter3_static_verifier");exec(compile(files["GETTER3_VERIFY.py"],"GETTER3_VERIFY.py","exec"),V.__dict__);R["component_static_relation"]=V.verify(json.loads(files["GETTER3_SPEC.json"]))
  for name,raw in files.items():put(controls/name,raw)
  mp=put(controls/"CONTROL_MANIFEST.json",manifest);mi=q["manifest_inverse"]["whole_utf8"].encode();need(pin(mi)=={k:q["manifest_inverse"][k]for k in("bytes","sha256")},"manifest inverse identity");put(out/"MANIFEST_INVERSE.json",mi)
  Q=json.loads(files["REQUEST_OWNER.json"]);need(Q["timeout_seconds"]==180 and Q["memory_max_bytes"]==2147483648 and len(Q["inputs"])==12,"unchanged original model limits and exact input membership")
  R["inputs"]={n:dict(path=e["path"],**pin(read(e["path"],e)))for n,e in Q["inputs"].items()}
  R.update(status="PASS_COMPLETE_CONTROLS_AST_AND_EXACT_38_PLUS3_SOURCE_BINDING_ONLY",control_manifest=mp,controls={n:dict(path=str(controls/n),**pin(raw))for n,raw in files.items()},original_controls={n:pin(raw)for n,raw in original.items()},specification=pin(sr),full196_execution_pending=True)
 except BaseException as e:R.update(status="FAIL_CONTROL_PREPARATION",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
 R["elapsed_seconds"]=time.monotonic()-started;R["finished_ns"]=time.time_ns();rp=put(out/"REPORT.json",enc(R))
 print(json.dumps(dict(status=R["status"],report=rp,controls=len(files),AST=len(R.get("AST_compile_files",[]))),sort_keys=True),flush=True)
 return 0 if R["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
