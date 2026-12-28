"""Observation-only isolated execution of the exact original40+4 graph lifecycle group."""
import hashlib,json,os,resource,signal,stat,subprocess,sys,time,traceback
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,expected=None):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary absolute input")
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single ordinary input")
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
  z=os.fstat(fd);c=p.lstat();need(all(getattr(a,k)==getattr(z,k)==getattr(c,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input")
 finally:os.close(fd)
 if expected is not None:need(pin(b)=={k:expected[k]for k in("bytes","sha256")},"whole input pin")
 return b
def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"whole durable output");return dict(path=str(p),**pin(b))
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"strict isolated controller")
 rawq=sys.argv[1].encode();q=json.loads(rawq);start=time.time_ns();cpu=time.process_time_ns();out=Path(q["output"])
 need(out.is_absolute()and not out.exists(),"fresh observation");out.mkdir(parents=True)
 code=sys.orig_argv[-2].encode();need(pin(code)==q["controller"],"whole controller");put(out/"SOURCE.py",code);put(out/"INPUTS.json",rawq)
 R=dict(schema="r47.getw32-fp8.original-graph-isolation-observation.v1",status="STARTING",scope="OBSERVATION_ONLY",started_ns=start,full_SOURCE_admission=None,compiler_executed=False,native_executed=False,source_gate_executed=False,HIA_interpreter_executed=False,model_executed=False)
 try:
  inputs={n:read(v["path"],v)for n,v in q["fixed_inputs"].items()}
  need(len(inputs)==4 and pin(inputs["MODEL.py"])==dict(bytes=10447,sha256="46ba0c019772a74a03943dbf1352f4c226bae3125373518498b0d55c41276699"),"unchanged original graph callable")
  H=json.loads(inputs["HANDOFF.json"]);G=json.loads(inputs["REPORT.json"]);I=json.loads(inputs["BASELINE_CURRENT_SUPPORT_INDEX.json"])
  need(read(H["report"]["path"],H["report"])==inputs["REPORT.json"]and read(G["source_parent_index"]["path"],G["source_parent_index"])==inputs["BASELINE_CURRENT_SUPPORT_INDEX.json"],"exact original fixed input relations")
  support=[]
  for role in("client14","canonical_client14"):
   need(len(I[role])==len(G["client_files"][role])==14,"complete both28 support populations")
   for side,rows in(("before",I[role]),("after",G["client_files"][role])):
    for name,row in rows.items():read(row["path"],row);support.append(dict(role=role,side=side,name=name,**row))
  command=["/usr/bin/python3","-I","-S","-B",q["fixed_inputs"]["MODEL.py"]["path"],"--output",str(out/"result")]
  environment={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","PYTHONHASHSEED":"0"};cwd=str(out)
  launch=dict(command=command,cwd=cwd,env=environment,stdin="DEVNULL",stdout=str(out/"stdout.log"),stderr=str(out/"stderr.log"),controller=pin(code),original_model=q["fixed_inputs"]["MODEL.py"],fixed_inputs=q["fixed_inputs"],child_budget=dict(cpu_seconds=30,address_space_bytes=1073741824,alarm_seconds=60),scope="OBSERVATION_ONLY")
  put(out/"LAUNCH.json",enc(launch))
  def child_limits():
   resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(60)
   observed=dict(pid=os.getpid(),ppid=os.getppid(),uid=os.getuid(),gid=os.getgid(),cpu_limits=list(resource.getrlimit(resource.RLIMIT_CPU)),address_space_limits=list(resource.getrlimit(resource.RLIMIT_AS)),alarm_seconds_remaining=signal.alarm(60),cgroup=Path("/proc/self/cgroup").read_text(),started_ns=time.time_ns(),scope="OBSERVATION_ONLY")
   put(out/"OBSERVED_CHILD.json",enc(observed))
  with (out/"stdout.log").open("xb")as so,(out/"stderr.log").open("xb")as se:
   begin=time.monotonic_ns();p=subprocess.Popen(command,cwd=cwd,env=environment,stdin=subprocess.DEVNULL,stdout=so,stderr=se,preexec_fn=child_limits)
   resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(75)
   pid,status,usage=os.wait4(p.pid,0);elapsed=time.monotonic_ns()-begin;need(pid==p.pid,"exact original child");p.returncode=os.waitstatus_to_exitcode(status)
   so.flush();se.flush();os.fsync(so.fileno());os.fsync(se.fileno())
  wait=dict(pid=pid,status=status,exit_code=p.returncode,elapsed_ns=elapsed,user_cpu_seconds=usage.ru_utime,system_cpu_seconds=usage.ru_stime,maxrss_kib=usage.ru_maxrss,stdout=dict(path=str(out/"stdout.log"),**pin(read(out/"stdout.log"))),stderr=dict(path=str(out/"stderr.log"),**pin(read(out/"stderr.log"))),both_streams_EOF=True)
  wp=put(out/"WAIT4.json",enc(wait));R["wait4"]=wp
  observed=json.loads(read(out/"OBSERVED_CHILD.json"));need(observed["pid"]==pid and observed["cpu_limits"]==[30,30]and observed["address_space_limits"]==[1073741824,1073741824],"actual exact child limits")
  need(p.returncode==0,"whole original graph group exit0")
  rr=read(out/"result/REPORT.json");r=json.loads(rr);hr=read(out/"result/HANDOFF.json");h=json.loads(hr)
  need(read(h["report"]["path"],h["report"])==rr,"whole original graph handoff")
  need(r["status"]=="PASS_DIFFERENTIAL_CLIENT_LIFECYCLE_MODEL"and r["comparison_count"]==40 and len(r["negative_controls"])==4,"all original40/4 controls")
  for k in("all_application_grad_mode_and_finalizer_effects_equal","all_owner_final_states_equal","original_per_frame_sync_unchanged","exact_original_client_methods_used"):need(r[k]is True,"complete original predicate "+k)
  proof=read(r["proof"]["path"],r["proof"]);v=json.loads(proof)
  need(len(v["cases"])==40 and len(v["negative_controls"])==4,"complete original proof populations")
  for n,raw in inputs.items():need(read(q["fixed_inputs"][n]["path"],q["fixed_inputs"][n])==raw,"original input unchanged")
  for row in support:read(row["path"],row)
  printed=json.loads(read(out/"stdout.log").decode());need(printed["status"]==r["status"]and read(printed["handoff"]["path"],printed["handoff"])==hr,"complete original last output summary")
  R.update(status="PASS_ORIGINAL_GRAPH40_AND4_ISOLATED_OBSERVATION",model_executed=True,original_model=pin(inputs["MODEL.py"]),original_inputs=q["fixed_inputs"],all56_support_reads=support,original_report=dict(path=str(out/"result/REPORT.json"),**pin(rr)),original_handoff=dict(path=str(out/"result/HANDOFF.json"),**pin(hr)),original_proof=r["proof"],all_original_populations_and_predicates_retained=True,no_historical_result_substitution=True)
 except BaseException as e:R.update(status="FAIL_GRAPH_ISOLATION_OBSERVATION",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
 finally:
  R.update(finished_ns=time.time_ns(),parent_cpu_ns=time.process_time_ns()-cpu,parent_maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
  report=put(out/"REPORT.json",enc(R));print(json.dumps(dict(status=R["status"],report=report,wait4=R.get("wait4"),scope="OBSERVATION_ONLY",full_SOURCE_admission=None),sort_keys=True),flush=True)
 return 0 if R["status"]=="PASS_ORIGINAL_GRAPH40_AND4_ISOLATED_OBSERVATION"else 1
if __name__=="__main__":raise SystemExit(main())
