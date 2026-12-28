"""Create-only cold controls and exact full readonly prefix; no compiler/native."""
import argparse,ast,hashlib,json,os,stat,sys,time,traceback,types
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def ident(e):return{k:e[k]for k in("bytes","sha256")}
def need(v,m):
 if not v:raise ValueError(m)
WATCH={}
def read(e):
 p=Path(e["path"]);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute ordinary input")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link input");b=f.read();z=os.fstat(f.fileno())
 end=p.lstat()
 need(all(getattr(a,k)==getattr(z,k)==getattr(end,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"input stable during complete read")
 need(pin(b)==ident(e),"complete pin "+str(p));WATCH[str(p)]=dict(path=str(p),**pin(b));return b
def put(p,b):
 b=b if isinstance(b,bytes)else enc(b);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"complete output readback");return dict(path=str(p),**pin(b))
def body(raw,name):
 lines=raw.splitlines(keepends=True);rows=[n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)and n.name==name]
 need(len(rows)==1,"one function "+name);n=rows[0];return b"".join(lines[n.lineno-1:n.end_lineno])
def forbidden(event,args):
 if event in("subprocess.Popen","os.system","os.exec","os.posix_spawn","ctypes.dlopen","socket.connect"):raise RuntimeError("readonly prefix forbids "+event)
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--bundle",required=True);ap.add_argument("--bundle-sha256",required=True);a=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated exact checks")
 raw=Path(a.bundle).read_bytes();need(pin(raw)["sha256"]==a.bundle_sha256,"complete frozen bundle");q=json.loads(raw);need(q["schema"]=="r47.query96.unroll.original65.preparation-bundle.v1","bundle schema")
 out=Path(q["output"]);need(not out.exists(),"fresh preparation output");out.mkdir(parents=True)
 started=time.monotonic();R=dict(schema="r47.query96.unroll.original65.preparation-report.v1",status="CHECKING",compiler_executed=False,native_executed=False,SOURCE_executed=False,semantic_models_reexecuted=False,created=[],existing_equal=[])
 try:
  root=Path(q["controls"]);need(root.is_absolute()and not any(p.is_symlink()for p in(root,*root.parents)),"ordinary controls root");root.mkdir(parents=True,exist_ok=True)
  need(len(q["files"])==11 and len({str(root/n)for n in q["files"]})==11,"eleven unique fixed targets")
  originals={}
  for n,e in q["files"].items():
   need(Path(n).name==n,"one-level normalized member");b=e["whole_utf8"].encode();need(pin(b)==ident(e),"whole transported original");p=root/n
   if p.exists():need(read(dict(path=str(p),**ident(e)))==b,"existing complete bytes");R["existing_equal"].append(n)
   else:put(p,b);R["created"].append(n)
   originals[n]=read(dict(path=str(p),**ident(e)))
   if n.endswith(".py"):ast.parse(b,filename=str(p));compile(b,str(p),"exec")
  manifest=json.loads(originals["CONTROL_MANIFEST.json"]);need(len(manifest["files"])==9,"complete nine control manifest")
  for n,e in manifest["files"].items():need(pin(originals[n])==e,"manifest whole identity")
  inv=json.loads(originals["COMPLETE_CONTROL_INVERSE.json"]);need(inv["schema"]=="r47.query96.unroll.source-original65-control-inverse.v1","inverse schema")
  need(len(inv["code"])==3 and len(inv["metadata"])==3,"complete three code and three metadata endpoints")
  for row in inv["code"]+inv["metadata"]:
   old=row["whole_before_utf8"].encode();new=row["whole_after_utf8"].encode()
   need(pin(old)==row["before"]and pin(new)==row["after"]and originals[row["path"]]==new,"complete revision endpoints")
   if "edits"in row:
    v=old
    for e in row["edits"]:
     x=e["before_utf8"].encode();y=e["after_utf8"].encode();need(v.count(x)==1,"unique forward span");v=v.replace(x,y,1)
    need(v==new,"complete control forward")
    for e in reversed(row["edits"]):
     x=e["before_utf8"].encode();y=e["after_utf8"].encode();need(v.count(y)==1,"unique reverse span");v=v.replace(y,x,1)
    need(v==old,"complete control reverse")
  b=inv["code"][0];need(b["path"]=="SOURCE_COLD_BINDING.py"and len(b["edits"])==30,"exact binder revisions")
  need(body(b["whole_before_utf8"].encode(),"verify")==body(originals["SOURCE_COLD_BINDING.py"],"verify")==b["original65_verify_whole_utf8"].encode(),"whole original65 verifier retained")
  need(pin(body(originals["SOURCE_COLD_BINDING.py"],"verify"))==b["original65_verify"],"original verifier complete pin")
  need(body(b["whole_before_utf8"].encode(),"donor_rebuild")==body(originals["SOURCE_COLD_BINDING.py"],"donor_rebuild"),"whole original donor reconstruction")
  need(pin(originals["COLD.py"])==q["original_cold"]and pin(originals["LOCAL_TASK_STAGE_ENTRY.py"])==q["original_observer"],"unchanged original controller and observer")
  request=json.loads(originals["REQUEST.json"]);launch=json.loads(originals["LAUNCH.json"])
  need(launch["stdin"].encode()==originals["REQUEST.json"],"whole original stdin")
  need(launch["args"]==["-I","-S","-B","-c",originals["COLD.py"].decode()],"whole complete-code invocation")
  need(launch["timeout_seconds"]==600 and launch["memory_max_bytes"]==4294967296 and launch["env"]=={}and launch["nice"]==0 and launch["cpu_quota_percent"]is None,"all original cold resources")
  need(request["ready"]is True and request["binding"]==dict(path=str(root/"SOURCE_COLD_BINDING.py"),**pin(originals["SOURCE_COLD_BINDING.py"])),"current endpoint binder")
  need(request["operator_records"]==dict(path=str(root/"OPERATOR_RECORDS.py"),**pin(originals["OPERATOR_RECORDS.py"])),"current exact operator")
  run_tree=ast.parse(originals["RUN_LOCAL_TASK.py"]);bindings={}
  for n in ast.walk(run_tree):
   if isinstance(n,ast.Assign):
    for t in n.targets:
     if isinstance(t,ast.Name)and t.id in("entry_pin","verifier_pin"):bindings[t.id]=ast.literal_eval(n.value)
  need(bindings==dict(entry_pin=pin(originals["LOCAL_TASK_STAGE_ENTRY.py"]),verifier_pin=pin(originals["OPERATOR_RECORDS.py"])),"actual supervisor internal pins")
  R.update(controls_AST_compile=True,all_control_inverses=True,original65_verifier=b["original65_verify"],original65_controller=pin(originals["COLD.py"]),resources=manifest["budget"])
  put(out/"CONTROL_CHECK.json",R)
  sys.addaudithook(forbidden)
  m=types.ModuleType("_query96_cold_full_readonly_prefix");m.__file__=str(root/"SOURCE_COLD_BINDING.py");sys.modules[m.__name__]=m;exec(compile(originals["SOURCE_COLD_BINDING.py"],m.__file__,"exec"),m.__dict__)
  verified=m.source(read,request);fact=verified["fact"]
  need(fact["status"]=="PASS_EXACT_COMPLETED_QUERY96_UNROLL_SOURCE_BINDING_ONLY","complete actual source prefix passed")
  R["source_fact"]=put(out/"SOURCE_FACT.json",fact)
  R["source_index"]=request["source_index"];R["source_counts"]=request["source_counts"]
  for e in list(WATCH.values()):read(e)
  R.update(status="PASS_COMPLETE_COLD_CONTROLS_AND_READONLY_SOURCE_PREFIX",all_inputs_unchanged=True,watched_input_count=len(WATCH),watched_inputs=WATCH)
 except BaseException as e:
  R.update(status="FAIL_COLD_CONTROL_PREPARATION_OR_READONLY_PREFIX",error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc(),watched_input_count=len(WATCH),watched_inputs=WATCH)
 finally:
  R["elapsed_seconds"]=time.monotonic()-started;rp=put(out/"REPORT.json",R);print(json.dumps(dict(status=R["status"],report=rp,inputs=len(WATCH)),sort_keys=True),flush=True)
 return 0 if R["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
