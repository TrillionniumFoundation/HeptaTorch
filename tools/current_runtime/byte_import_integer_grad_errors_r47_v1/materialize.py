"""Reconstruct the byte-import error overlay after its frozen HIA parent."""
import argparse,ast,contextlib,hashlib,io,json,os,pathlib,stat,sys,types,re
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def read(p):
 p=pathlib.Path(p);need(not any(x.is_symlink()for x in(p,*p.parents)),"symbolic link")
 with p.open("rb")as f:
  s=os.fstat(f.fileno());need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"regular single-link file");b=f.read();t=os.fstat(f.fileno())
 need(all(getattr(s,k)==getattr(t,k)==getattr(p.lstat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable input")
 return b
def rel(n):
 p=pathlib.PurePosixPath(n);need(str(p)==n and not p.is_absolute()and ".."not in p.parts,"relative member");return p
def dump(p,b):
 need(not any(x.is_symlink()for x in(p,*p.parents)),"output symlink");p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"output readback")
def encode(x):return (json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--output",required=True,type=pathlib.Path);ap.add_argument("--parent-package",type=pathlib.Path);ap.add_argument("--cast-graph-parent",type=pathlib.Path);a=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"invoke python3 -I -S -B")
 here=pathlib.Path(__file__).absolute().parent;parent=(a.parent_package or here.parent/"lowrank_permute_saved_metadata_r47_v1").absolute();out=a.output.absolute()
 need(not out.exists()and out!=here and here not in out.parents and out!=parent and parent not in out.parents,"fresh separate output")
 lock=json.loads(read(here/"LOCK.json"));manifest_bytes=read(here/"PACKAGE_MANIFEST.json");need(pin(manifest_bytes)==lock["manifest"],"manifest lock");manifest=json.loads(manifest_bytes)
 physical={p.relative_to(here).as_posix()for p in here.rglob("*")if p.is_file()}
 need(physical==set(manifest["files"])|{"LOCK.json","PACKAGE_MANIFEST.json"},"exact package members")
 for n,e in manifest["files"].items():need(pin(read(here/rel(n)))==e,"package member "+n)
 spec=json.loads(read(here/"SOURCE_INDEX.json"));dependency=json.loads(read(here/"PARENT.json"))
 need(len(dependency["files"])==37,"complete frozen parent package")
 for n,e in dependency["files"].items():need(pin(read(parent/rel(n)))==e,"parent package "+n)
 need({p.relative_to(parent).as_posix()for p in parent.rglob("*")if p.is_file()}==set(dependency["files"]),"exact parent membership")
 out.mkdir(parents=True);module=types.ModuleType("frozen_lowrank_permute_parent");module.__file__=str(parent/"materialize.py");sys.modules[module.__name__]=module
 exec(compile(read(parent/"materialize.py"),module.__file__,"exec"),module.__dict__);oldargv=sys.argv;log=io.StringIO()
 try:
  sys.argv=[module.__file__,"--output",str(out/"parent")]
  if a.cast_graph_parent:sys.argv+=["--parent-package",str(a.cast_graph_parent.absolute())]
  with contextlib.redirect_stdout(log):need(module.main()==0,"parent materialization")
 finally:sys.argv=oldargv
 dump(out/"PARENT_MATERIALIZATION.stdout.log",log.getvalue().encode())
 overlay=json.loads(read(here/"CLIENT_OVERLAY.json"));name=overlay["relative_path"];need(name=="heptatorch/_tensor.py"and overlay["before"]==spec["client14"],"exact parent client binding")
 old=read(here/"from_bytes.before.py.txt");new=read(here/"from_bytes.after.py.txt")
 need(old==overlay["before_function"].encode()and new==overlay["after_function"].encode(),"whole method endpoints")
 need(overlay["integer_codes"]==[1,2,9,10,11,12],"six integer/bool rejection codes")
 count=0
 for group,directory in(("source82","source82"),("client14","client14"),("canonical_client14","canonical-client14")):
  need(len(spec[group])==(82 if group=="source82"else 14),"all source and client members")
  for n,e in spec[group].items():
   b=read(out/"parent"/"candidate"/directory/rel(n));need(pin(b)==ident(e),"whole parent member")
   if group=="client14"and n==name:
    need(pin(b)==overlay["before_client"]and b.count(old)==1,"unique original method");v=b.replace(old,new,1)
    need(pin(v)==overlay["after_client"]and v.count(new)==1 and v.replace(new,old,1)==b,"whole client inverse")
   else:v=b
   if group=="client14"and n==name:need(v==read(here/"client/heptatorch/_tensor.py"),"whole published client")
   if group!="source82":ast.parse(v,n)
   if group=="client14":need(pin(v)==ident(overlay["after"][n]),"all14 exact overlay members")
   dump(out/"candidate"/directory/rel(n),v);count+=1
 need(count==110,"complete82 plus28 materialization")
 state=json.loads(read(here/"QUALIFICATION.json"));six={n:read(here/"evidence"/"actual3043"/n)for n in("exit.json","exit.witness.json","request.json","stdin.bin","stdout.log","stderr.log")}
 ex=json.loads(six["exit.json"]);w=json.loads(six["exit.witness.json"]);q=json.loads(six["request.json"])
 for x in(ex,w,q):need(x["job_id"]==state["job_id"]and x["launch_nonce"]==state["nonce"],"actual job identity")
 need(ex["exit_code"]==1 and ex["output_complete"]and ex["output_durable"]and not ex["timed_out"]and not ex["cancelled"]and six["stderr.log"]==b""and w["exit_sha256"]==pin(six["exit.json"])["sha256"],"actual complete partial result")
 need(q["timeout_seconds"]==1200 and q["memory_max_bytes"]==4294967296 and q["env"]=={"PYTHONHASHSEED":"0"},"original3043 resources")
 actual=json.loads(six["stdout.log"].decode().splitlines()[-1]);need(actual["counts"]==state["counts"]and state["counts"]["cases"]==3043 and actual["report"]==state["report"],"original population and counts")
 summary=json.loads(read(here/"evidence/COMPLETE_READBACK_SUMMARY.json"));need(summary["new_passed"]==list(range(3025,3043))and summary["regressions"]==[]and summary["all_other_observations_equal"],"recorded exact18 delta")
 need(overlay["native"]==state["native"]==json.loads(read(parent/"QUALIFICATION.json"))["native"],"same cold native")
 result={"status":"PASS_COMPLETE_BYTE_IMPORT_ERROR_OVERLAY_MATERIALIZATION","source_files":82,"client_files":28,"changed_methods":["Session.from_bytes"],"HIA_source_changed":False,"native_changed":False,"recorded_native":state["native"],"recorded_original3043":state["counts"],"compiler_executed":False,"native_executed":False,"Torch_executed":False,"full_SOURCE":None,"full_PyTorch":None}
 dump(out/"MATERIALIZATION_REPORT.json",encode(result));print(json.dumps(result,sort_keys=True),flush=True);return 0
if __name__=="__main__":raise SystemExit(main())
