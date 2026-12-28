"""Create-only control materialization and AST/inverse verification; no SOURCE or HIA execution."""
import ast,concurrent.futures,hashlib,json,os,resource,signal,stat,sys,time,traceback
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def unique(rows):
 d={}
 for k,v in rows:need(k not in d,"duplicate JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def read(p,e=None):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary absolute input")
 a=p.stat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single ordinary input");b=p.read_bytes();z=p.stat()
 need(all(getattr(a,k)==getattr(z,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input")
 if e is not None:need(pin(b)=={k:e[k]for k in("bytes","sha256")},"whole input pin")
 return b
def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"whole durable output");return dict(path=str(p),**pin(b))
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"strict isolated flags")
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(60)
 rawq=sys.argv[1].encode();q=parse(rawq);start=time.time_ns();cpu=time.process_time_ns();out=Path(q["output"]);dest=Path(q["destination"])
 need(not out.exists()and not dest.exists()and out.is_absolute()and dest.is_absolute(),"fresh independent output directories");out.mkdir(parents=True)
 rawcode=sys.orig_argv[-2].encode();need(pin(rawcode)==q["controller"],"whole actual controller")
 put(out/"SOURCE.py",rawcode);put(out/"INPUTS.json",rawq)
 R=dict(schema="r47.getw32-fp8.source-control-materialization-actual.v1",status="STARTING",started_ns=start,budget=dict(cpu_seconds=10,address_space_bytes=536870912,alarm_seconds=60),source_executed=False,HIA_interpreter_executed=False,model_executed=False,compiler_executed=False,native_executed=False)
 try:
  payload=b"".join(read(p["path"],p)for p in q["parts"]);need(pin(payload)==q["transport"],"complete ordered transport")
  bundle=parse(payload);need(bundle["schema"]=="r47.getw32-fp8.source-controls-materialization.v1","fixed archive")
  files={n:s.encode()for n,s in bundle["files"].items()};need(len(files)==122,"complete122 controls")
  for n in files:
   p=Path(n);need(str(p)==n and not p.is_absolute()and all(x not in("..",".","")for x in p.parts),"normalized member")
  manifest=parse(files["CONTROL_MANIFEST.json"]);need(set(files)==set(manifest["files"])|{"CONTROL_MANIFEST.json"},"closed manifest")
  need(pin(files["CONTROL_MANIFEST.json"])==q["manifest"],"fixed complete manifest")
  for n,p in manifest["files"].items():need(pin(files[n])==p,"whole control "+n)
  dest.mkdir(parents=True)
  with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:
   futures=[pool.submit(put,dest/n,b)for n,b in files.items()];written=[future.result()for future in futures]
  compiled={}
  for n,b in files.items():
   if n.endswith(".py"):
    tree=ast.parse(b,filename=n);compile(tree,n,"exec");compiled[n]=pin(b)
  inverses={}
  pairs=(
   ("history/STRUCTURE_TO_SOURCE_WHOLE_INVERSE.json","history/STRUCTURE.original.py","history/SOURCE.bound-models-draft.py"),
   ("history/RUN_STRUCTURE_TO_SOURCE_WHOLE_INVERSE.json","history/RUN_STRUCTURE.original.py","history/RUN_SOURCE.bound-models-draft.py"),
   ("history/SOURCE_BOUND_SCOPE_WHOLE_INVERSE.json","history/SOURCE.bound-models-draft.py","SOURCE.py"),
   ("history/RUN_SOURCE_BOUND_SCOPE_WHOLE_INVERSE.json","history/RUN_SOURCE.bound-models-draft.py","RUN_SOURCE.py"))
  for path,before,after in pairs:
   spec=parse(files[path]);a=spec["whole_before_utf8"].encode();z=spec["whole_after_utf8"].encode()
   need(a==files[before]and z==files[after]and pin(a)==spec["before"]and pin(z)==spec["after"],"whole controller endpoints")
   value=a
   for e in spec["edits"]:
    x=e["before"].encode();y=e["after"].encode();need(value.count(x)==1,"unique forward span");value=value.replace(x,y,1)
   need(value==z,"whole forward controller")
   for e in reversed(spec["edits"]):
    x=e["before"].encode();y=e["after"].encode();need(value.count(y)==1,"unique reverse span");value=value.replace(y,x,1)
   need(value==a,"whole reverse controller")
   inverses[path]=dict(before=pin(a),after=pin(z),edits=len(spec["edits"]),both_directions=True)
  scope=parse(files["SEMANTIC_OBLIGATIONS.json"]);need(scope["full_original_semantic_core_reexecuted"]is False and scope["full_SOURCE_admission"]is None,"pending full semantic admission")
  for row in scope["historical_source_evidence"].values():need(pin(files[row["file"]])=={k:row[k]for k in("bytes","sha256")},"complete original SOURCE evidence")
  for row in scope["historical_semantic_groups"]:
   for a in row["original_source_anchors"]:need(files["history/EF9B_SOURCE.original.py"].count(a.encode())==1,"unique original semantic code anchor")
  need(len(scope["historical_semantic_groups"])==5,"all five historical groups retained")
  controls=parse(files["RUN_SOURCE_INPUTS.json"]);stage=controls["stage"]
  need(stage["timeout_seconds"]==180 and stage["memory_max_bytes"]==2147483648,"original source resources")
  need(stage["command"][:5]==["/usr/bin/python3","-I","-S","-B",str(dest/"SOURCE.py")],"exact actual controller")
  need(stage["unit"]=="heptatorch-r47-c188-"+stage["name"]+"-followupv2.service","original supervisor unit contract")
  need(len([n for n in files if n.startswith("component/")])==28 and len([n for n in files if n.startswith("model_records/")])==70,"original closed subdirectories")
  for n,b in files.items():need(read(dest/n)==b,"final whole control readback")
  R.update(status="PASS_COMPLETE_CONTROLS_AST_AND_INVERSES_ONLY",destination=str(dest),file_count=len(files),files={n:dict(path=str(dest/n),**pin(b))for n,b in files.items()},compiled=compiled,complete_controller_inverses=inverses,semantic_obligations=pin(files["SEMANTIC_OBLIGATIONS.json"]),historical_semantic_groups=5,full_original_semantic_core_reexecuted=False,full_SOURCE_admission=None,scope="METADATA_AND_AST_ONLY")
 except BaseException as e:R.update(status="FAIL_COMPLETE_CONTROL_MATERIALIZATION",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
 finally:
  R.update(finished_ns=time.time_ns(),cpu_ns=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
  row=put(out/"REPORT.json",enc(R));print(json.dumps(dict(status=R["status"],report=row,file_count=R.get("file_count"),source_executed=False),sort_keys=True),flush=True)
 return 0 if R["status"]=="PASS_COMPLETE_CONTROLS_AST_AND_INVERSES_ONLY"else 1
if __name__=="__main__":raise SystemExit(main())
