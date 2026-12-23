import argparse,concurrent.futures,hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def need(v,m):
 if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(v):return(json.dumps(v,indent=2,sort_keys=True)+"\n").encode()
def stable(p,keep=True):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute nonsymlink input")
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  s=os.fstat(f.fileno());need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"ordinary unique regular input "+str(p))
  ph={k:str(getattr(s,k))for k in FIELDS};h=hashlib.sha256();parts=[];size=0
  while True:
   b=f.read(1<<20)
   if not b:break
   size+=len(b);h.update(b)
   if keep:parts.append(b)
  need(ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in FIELDS},"descriptor changed while hashing "+str(p))
 need(ph=={k:str(getattr(p.lstat(),k))for k in FIELDS},"path changed while hashing "+str(p))
 return b"".join(parts)if keep else None,dict(bytes=size,sha256=h.hexdigest(),mode=stat.S_IMODE(s.st_mode),physical=ph)
def put(p,v):
 raw=enc(v)
 with p.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 back,pin=stable(p);need(back==raw,"complete output readback");return pin
def inventory(root):
 names=[]
 for directory,dirs,files in os.walk(root,followlinks=False):
  for d in dirs:need(not(Path(directory)/d).is_symlink(),"no source directory links")
  names.extend(str((Path(directory)/name).relative_to(root))for name in files)
 need(len(names)==len(set(names)),"source path inventory unique")
 def one(rel):return rel,stable(root/rel,keep=False)[1]
 with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:rows=dict(pool.map(one,sorted(names)))
 return rows
def main():
 q=json.load(sys.stdin);root=Path(q["output"]);need(root.is_absolute()and not root.exists(),"fresh cold build root");root.mkdir()
 report=dict(schema="heptatorch.r40.original-r3-cold-rebuild.v1",status="RUNNING",runtime_qualified=False,resource_native_executed=False,full_pytorch_rewrite_complete=False)
 before=None;record=None
 try:
  need(not sys.flags.optimize and __debug__,"all original assertions enabled")
  hist_raw,hist_pin=stable(Path(q["historical_build"]["path"]))
  need({k:hist_pin[k]for k in("bytes","sha256")}=={k:q["historical_build"][k]for k in("bytes","sha256")},"complete original cold receipt")
  history=json.loads(hist_raw);need(history["status"]=="PASS_NATIVE_BUILD_ONLY"and len(history["units"])==42 and len(history["processes"])==43,"original complete cold denominator")
  before={}
  for path,pin in history["inputs"].items():
   raw,observed=stable(Path(path));need({k:observed[k]for k in("bytes","sha256")}==pin,"complete original input "+path);before[path]=observed
  put(root/"original-inputs-before.json",before)
  supervisor=Path(q["supervisor"]);sr,sp=stable(supervisor);need(sp["sha256"]=="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523","original process supervisor")
  spec=importlib.util.spec_from_file_location("original_r3_rebuild_supervisor",supervisor);P=importlib.util.module_from_spec(spec);sys.modules[spec.name]=P
  exec(compile(sr,str(supervisor),"exec",dont_inherit=True,optimize=0),P.__dict__)
  source=Path(q["source_repository"]);entry=source/"tools/current_runtime/build.py";manifest=source/"tools/current_runtime/source/manifest.json"
  need(str(entry)in before and str(manifest)in before,"fixed original source builder and manifest")
  argv=[sys.executable,"-I","-S","-B",str(entry),"--manifest",str(manifest),"--source-root",str(manifest.parent),"--compiler",q["compiler"],"--linker",q["linker"],"--output",str(root/"cold1")]
  phase=root/"process";phase.mkdir();put(root/"request.json",dict(argv=argv,cwd=str(source),timeout_seconds=3000))
  terminal=P.execute(argv,phase,3000,cwd=source,mirror_stderr=False);put(root/"terminal.json",terminal);report["terminal"]=terminal
  bad=("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")
  need(terminal["started"]and terminal["exit_code"]==0 and terminal["stdout_EOF"]and terminal["stderr_EOF"]and terminal["stderr_bytes"]==0 and not any(terminal.get(k)for k in bad),"original 43 process cold builder completed")
  raw,pin=stable(root/"cold1/build.json");build=json.loads(raw);report["build_receipt"]=dict(path=str(root/"cold1/build.json"),**pin)
  need(build["status"]=="PASS_NATIVE_BUILD_ONLY"and build["all_inputs_unchanged"]is True and build["objects_reused"]is False,"actual cold compilation, no object reuse")
  for key in("source_sha256","manifest_sha256","native_sha256","native_bytes","limits","functions","units_planned","global_exports","module_dependencies"):
   need(build[key]==history[key],"same original whole build field "+key)
  need(len(build["units"])==42 and build["units"]==history["units"],"same complete 42 original object outputs and all unit summaries")
  need(len(build["processes"])==43,"all 42 compiles plus original link")
  for now,prior in zip(build["processes"],history["processes"]):
   need(now["started"]and now["exit_code"]==0 and now["stdout_EOF"]and now["stderr_EOF"]and now["stderr_bytes"]==0,"actual successful native compiler/link process")
   for key in("name","input_sha256","input_bytes","stdout_sha256","stdout_bytes","stderr_sha256","stderr_bytes"):
    need(now[key]==prior[key],"same whole compiler/link request and output "+key)
  products=inventory(root/"cold1");need(products["heptatorch"]["sha256"]==history["native_sha256"]and products["heptatorch"]["bytes"]==history["native_bytes"],"same whole original executable")
  for unit in history["units"]:
   need(products[unit["name"]+".o"]["sha256"]==unit["object_sha256"]and products[unit["name"]+".o"]["bytes"]==unit["object_bytes"],"same entire object bytes "+unit["name"])
  report["products"]=put(root/"complete-cold-products.json",products)
  report.update(status="PASS_ORIGINAL_R3_EXACT_COLD_REBUILD",native_image_sha256=history["native_sha256"],source_sha256=history["source_sha256"],native_compiler_processes=42,native_link_processes=1,complete_object_outputs_unchanged=True,original_limits_unchanged=True)
 except BaseException as e:report.update(status="FAIL_ORIGINAL_R3_COLD_REBUILD",error=repr(e),traceback=traceback.format_exc())
 finally:
  try:
   if before is not None:
    after={path:stable(Path(path),keep=False)[1]for path in before};report["inputs_after"]=put(root/"original-inputs-after.json",after)
    need(after==before,"all original input bytes and nine physical fields unchanged")
    report["all_original_input_bytes_and_nine_fields_unchanged"]=True
  except BaseException as e:report.update(status="FAIL_ORIGINAL_R3_COLD_REBUILD",fence_error=repr(e),fence_traceback=traceback.format_exc())
 receipt=put(root/"REPORT.json",report)
 print(json.dumps(dict(status=report["status"],error=report.get("error"),fence_error=report.get("fence_error"),build_receipt=report.get("build_receipt"),report=dict(path=str(root/"REPORT.json"),bytes=receipt["bytes"],sha256=receipt["sha256"])),sort_keys=True),flush=True)
 return 0 if report["status"]=="PASS_ORIGINAL_R3_EXACT_COLD_REBUILD"else 1
if __name__=="__main__":raise SystemExit(main())
