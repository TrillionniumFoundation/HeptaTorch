"""Run the unchanged original graph group inside the parent's original SOURCE cgroup."""
import hashlib,json,os,resource,sys,time,traceback
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary absolute child input")
 a=p.stat();need(p.is_file()and a.st_nlink==1,"ordinary single-link child input");b=p.read_bytes();z=p.stat()
 need(all(getattr(a,k)==getattr(z,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable whole child input")
 if e is not None:need(pin(b)=={k:e[k]for k in("bytes","sha256")},"complete child input pin")
 return b
def put(p,b):
 p=Path(p)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"whole durable child record");return dict(path=str(p),**pin(b))
def cgroup():
 text=Path("/proc/self/cgroup").read_text();rows=[r[3:]for r in text.splitlines()if r.startswith("0::")];need(len(rows)==1,"one unified cgroup")
 root=Path("/sys/fs/cgroup")/rows[0].lstrip("/")
 return dict(text=text,path=rows[0],memory_max=(root/"memory.max").read_text(),cpu_max=(root/"cpu.max").read_text(),cpu_limits=list(resource.getrlimit(resource.RLIMIT_CPU)),address_space_limits=list(resource.getrlimit(resource.RLIMIT_AS)))
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"original isolated flags")
 rawq=sys.argv[1].encode();q=json.loads(rawq);out=Path(q["output"]);rawself=read(Path(__file__).absolute(),q["controller"])
 need(not out.exists()and out.parent.is_dir(),"fresh child observation");out.mkdir()
 put(out/"SOURCE.py",rawself);put(out/"INPUTS.json",rawq)
 initial=cgroup();need(initial==q["parent_cgroup"]and initial["memory_max"].strip()=="2147483648","same original2GiB SOURCE cgroup and inherited limits")
 need("heptatorch-r47-c188-complex-real-export-copy-format-source-precision-v5a-followupv2.service"in initial["path"],"original declared180s stage unit")
 need(q["outer_resource"]==dict(timeout_seconds=180,memory_max_bytes=2147483648),"unchanged total SOURCE budget")
 model=read(q["model"]["path"],q["model"]);need(pin(model)==dict(bytes=10447,sha256="46ba0c019772a74a03943dbf1352f4c226bae3125373518498b0d55c41276699"),"complete unchanged graph callable")
 started=time.time_ns();clock=time.monotonic_ns();cpu=time.process_time_ns();saved=sys.argv
 R=dict(schema="r47.getw32-fp8.graph-original-group-child.v1",status="STARTING",pid=os.getpid(),ppid=os.getppid(),uid=os.getuid(),gid=os.getgid(),started_ns=started,original_model=q["model"],original_argv=q["model_argv"],initial_cgroup=initial,outer_resource=q["outer_resource"],scope="ORIGINAL_GROUP_WITHIN_SAME_COMPLETE_SOURCE",native_executed=False,compiler_executed=False,Torch_executed=False)
 exit_code=1
 try:
  need(q["model_argv"]==[q["model"]["path"],"--output",q["model_output"]],"exact original graph CLI")
  sys.argv=list(q["model_argv"]);namespace=dict(__name__="__main__",__file__=q["model"]["path"],__package__=None)
  try:exec(compile(model,q["model"]["path"],"exec"),namespace)
  except SystemExit as e:need(e.code is None or(type(e.code)is int and e.code==0),"original model SystemExit0")
  result=read(Path(q["model_output"])/"REPORT.json");value=json.loads(result)
  need(value["status"]=="PASS_DIFFERENTIAL_CLIENT_LIFECYCLE_MODEL"and value["comparison_count"]==40 and len(value["negative_controls"])==4,"complete original40/4")
  proof=read(value["proof"]["path"],value["proof"]);need(pin(proof)==q["expected_proof"],"whole proof equals measured same-input original observation")
  need(read(q["model"]["path"],q["model"])==model and read(Path(__file__).absolute(),q["controller"])==rawself,"all executable input bytes unchanged")
  R.update(status="PASS_ORIGINAL_GRAPH40_AND4_SAME_SOURCE_CGROUP",original_report=dict(path=str(Path(q["model_output"])/"REPORT.json"),**pin(result)),original_proof=value["proof"]);exit_code=0
 except BaseException as e:
  R.update(status="FAIL_ORIGINAL_GRAPH_GROUP_CHILD",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()));traceback.print_exc()
 finally:
  sys.argv=saved;final=cgroup();need(final==initial,"exact resource/cgroup identity unchanged")
  R.update(finished_ns=time.time_ns(),elapsed_ns=time.monotonic_ns()-clock,cpu_ns=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,final_cgroup=final,exit_code=exit_code)
  put(out/"ACTUAL.json",enc(R))
 return exit_code
if __name__=="__main__":raise SystemExit(main())
