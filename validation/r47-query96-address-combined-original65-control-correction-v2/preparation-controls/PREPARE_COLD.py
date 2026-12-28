"""Create exact cold controls and validate the complete SOURCE binding without compiler/native."""
import argparse,ast,hashlib,json,os,stat,sys,traceback,types
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
WATCH={}
def read(e):
 p=Path(e["path"]);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary absolute input")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"ordinary single-link input");b=f.read();z=os.fstat(f.fileno())
 need(all(getattr(a,k)==getattr(z,k)==getattr(p.lstat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable input")
 need(pin(b)==ident(e),"complete input "+str(p));WATCH[str(p)]=dict(path=str(p),**pin(b));return b
def put(p,value):
 b=value if isinstance(value,bytes)else enc(value);p.parent.mkdir(parents=True,exist_ok=True)
 need(not p.exists()and not p.is_symlink(),"fresh output")
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"complete output readback");return dict(path=str(p),**pin(b))
def check_inverse(row):
 before=row["whole_before_utf8"].encode();after=row["whole_after_utf8"].encode()
 need(pin(before)==row["before"]and pin(after)==row["after"],"entire inverse endpoints")
 if "edits"in row:
  current=before
  for e in row["edits"]:
   a=e["before_utf8"].encode();b=e["after_utf8"].encode();need(current.count(a)==1,"one exact forward span");current=current.replace(a,b,1)
  need(current==after,"entire forward control")
  for e in reversed(row["edits"]):
   a=e["before_utf8"].encode();b=e["after_utf8"].encode();need(current.count(b)==1,"one exact reverse span");current=current.replace(b,a,1)
  need(current==before,"entire reverse control")
 else:
  current=json.loads(before)
  for e in row["changes"]:
   target=current
   for k in e["path"][:-1]:target=target[k]
   k=e["path"][-1]
   if e.get("before_absent"):need(k not in target,"absent before field")
   else:need(target[k]==e["before"],"exact before field")
   if e.get("after_absent"):del target[k]
   else:target[k]=e["after"]
  need(enc(current)==after,"entire metadata forward")
  for e in reversed(row["changes"]):
   target=current
   for k in e["path"][:-1]:target=target[k]
   k=e["path"][-1]
   if e.get("after_absent"):need(k not in target,"absent after field")
   else:need(target[k]==e["after"],"exact after field")
   if e.get("before_absent"):del target[k]
   else:target[k]=e["before"]
  need(enc(current)==before,"entire metadata inverse")
 return before,after
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--bundle",required=True,type=Path);a=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated preparation")
 raw=a.bundle.read_bytes();q=json.loads(raw);need(q["schema"]=="r47.query96.combined-original65-preparation-inputs.v1","fixed preparation schema")
 out=Path(q["output"]);need(not out.exists(),"fresh preparation output");out.mkdir(parents=True)
 R=dict(schema="r47.query96.combined-original65-preparation-report.v1",status="STARTING",SOURCE_executed=False,model_executed=False,compiler_executed=False,native_executed=False,Torch_executed=False,cgroup_limit_claimed=False)
 rc=1
 try:
  root=Path(q["controls"]);need(root.is_absolute()and not any(p.is_symlink()for p in(root,*root.parents)),"ordinary controls")
  root.mkdir(parents=True,exist_ok=True);written={};preserved={}
  need(len(q["files"])==11,"exact eleven cold controls")
  for name,e in q["files"].items():
   p=Path(name);need(not p.is_absolute()and ".."not in p.parts and str(p)==name,"normalized control member")
   b=e["whole_utf8"].encode();need(pin(b)==ident(e),"whole transported control")
   target=root/p
   if target.exists():need(read(dict(path=str(target),**pin(b)))==b,"same-byte existing control");preserved[name]=dict(path=str(target),**pin(b))
   else:written[name]=put(target,b)
   if name.endswith(".py"):ast.parse(b,str(target));compile(b,str(target),"exec")
  R.update(written=written,preserved=preserved)
  mf=json.loads((root/"CONTROL_MANIFEST.json").read_bytes());need(set(mf["files"])==set(q["files"])-{"README.md","CONTROL_MANIFEST.json"},"whole cold control manifest")
  for n,e in mf["files"].items():read(dict(path=str(root/n),**ident(e)))
  inv=json.loads((root/"COMPLETE_CONTROL_INVERSE.json").read_bytes())
  for row in inv["code"]+inv["metadata"]:
   before,after=check_inverse(row);need(after==(root/row["path"]).read_bytes(),"current full inverse endpoint")
  need(len(inv["code"])==len(inv["metadata"])==3 and inv["actual_cold"]is None and inv["actual_native"]is None,"complete six control relations")
  binding=(root/"SOURCE_COLD_BINDING.py").read_bytes();verify=binding[binding.index(b"def verify(read,q):"):]
  need(pin(verify)==ident(inv["original65_verify_unchanged"])and verify==inv["original65_verify_unchanged"]["whole_utf8"].encode(),"whole original3503 cold verifier")
  need(pin((root/"COLD.py").read_bytes())==inv["unchanged"]["COLD"]and pin((root/"LOCAL_TASK_STAGE_ENTRY.py").read_bytes())==inv["unchanged"]["observer"],"original cold/observer bytes")
  request_raw=(root/"REQUEST.json").read_bytes();request=json.loads(request_raw);launch=json.loads((root/"LAUNCH.json").read_bytes())
  need(launch["stdin"].encode()==request_raw and launch["args"]==["-I","-S","-B","-c",(root/"COLD.py").read_text()]and launch["timeout_seconds"]==600 and launch["memory_max_bytes"]==4294967296 and launch["env"]=={},"complete unchanged original cold interface")
  def audit(event,args):
   if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("read-only preparation has no processes or network")
  sys.addaudithook(audit)
  BM=types.ModuleType("_combined_query65_preflight");BM.__file__=str(root/"SOURCE_COLD_BINDING.py");sys.modules[BM.__name__]=BM;exec(compile(binding,BM.__file__,"exec"),BM.__dict__)
  verified=BM.source(read,request)
  need(verified["index"]==json.loads(read(request["source_index"]))and verified["fact"]["counts"]==request["source_counts"],"whole actual source binding")
  fact=put(out/"COMPLETE_READONLY_SOURCE_BINDING.json",verified["fact"])
  for e in list(WATCH.values()):read(e)
  R.update(status="PASS_PREPARED_ORIGINAL65_CONTROLS_AND_COMPLETE_SOURCE_BINDING_ONLY",binding_fact=fact,source_index=request["source_index"],source_counts=request["source_counts"],controls={n:dict(path=str(root/n),**ident(e))for n,e in q["files"].items()},all11_AST_and_full_inverse_passed=True,original_COLD_and_verify_unchanged=True,all_inputs_unchanged=True,watched_inputs=WATCH,watched_count=len(WATCH))
  rc=0
 except BaseException as e:R.update(status="FAIL_COMBINED_ORIGINAL65_PREPARATION",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()),watched_inputs=WATCH,watched_count=len(WATCH))
 finally:
  rp=put(out/"REPORT.json",R);print(json.dumps(dict(status=R["status"],report=rp),sort_keys=True),flush=True)
 return rc
if __name__=="__main__":raise SystemExit(main())
