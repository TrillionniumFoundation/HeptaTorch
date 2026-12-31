#!/usr/bin/env python3
"""Bound the unchanged original ENTRY.build; this is a local diagnostic."""
import argparse,hashlib,json,os,resource,signal,stat,subprocess,sys,time,traceback
from pathlib import Path
PINS={
"entry":(11421,"95448c84b56b15d031fad9567630b10d3fed43570bb55a33da7976657c60843f"),
"profile":(22499,"87679e70c5d752d5c08976552c3bf07fd004124e7e99050c2ddccf6da834c240"),
"compiler":(729088,"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"),
"linker":(450560,"9bfa0583f822697d54669542fbf3dd0f31893bee145384947a538114b4534322")}
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def need(v,m):
 if not v:raise ValueError(m)
def whole(p,expected=None):
 p=Path(os.path.abspath(p));need(not any(x.is_symlink() for x in(p,*p.parents)),"symlink refused")
 with p.open("rb") as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,"regular single-link file")
  raw=f.read();z=os.fstat(f.fileno())
 fields=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
 version=lambda s:[getattr(s,k) for k in fields]
 need(version(a)==version(z)==version(p.lstat()) and len(raw)==a.st_size,"complete stable read")
 if expected is not None:need((len(raw),pin(raw)["sha256"])==expected,"fixed input pin")
 return raw,dict(path=str(p),**pin(raw),version=version(z),EOF=True)
def save(p,v):
 raw=(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 with p.open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
 need(whole(p)[0]==raw,"complete saved output");return dict(path=str(p),**pin(raw))
def alive(pid):
 try:os.killpg(pid,0);return True
 except ProcessLookupError:return False
p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
for n in("entry","package","compiler","linker","output"):p.add_argument("--"+n,type=Path,required=True)
a=p.parse_args()
need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated Python")
out=Path(os.path.abspath(a.output));package=Path(os.path.abspath(a.package))
need(not out.exists() and out!=package and package not in out.parents and out not in package.parents,"fresh output outside package")
out.mkdir(parents=True,exist_ok=False);start=time.monotonic();process=None;watched=[]
r=dict(schema="heptatorch.complete-original65.local-diagnostic.v1",status="FAIL_LOCAL_DIAGNOSTIC",
 execution_origin="new-independent-local-executor-diagnostic",aggregate_cgroup_admission=False,
 original_systemd_stage_admission=False,supervised65_gate_admission=False,machine64_gate_admission=False,
 runtime_qualified=False,full_pytorch_rewrite_complete=False,application_executed=False,
 original_H_or_GitHub_execution_claimed=False,error=None,
 actual_native_tool_process_count=None,
 resource_policy=dict(wall_seconds=600,per_process_RLIMIT_AS_bytes=4294967296,
 RLIMIT_CPU="infinity",nice=0,aggregate_cgroup_memory_limit=None,ancestor_CPU_quota_observed=False))
save(out/"REQUEST.json",r)
try:
 for role,path in(("entry",a.entry),("profile",package/"PROFILE.json"),("compiler",a.compiler),("linker",a.linker)):
  raw,row=whole(path,PINS[role]);watched.append((path,raw,row))
 whole(Path(__file__))
 resource.setrlimit(resource.RLIMIT_AS,(4294967296,4294967296))
 resource.setrlimit(resource.RLIMIT_CPU,(resource.RLIM_INFINITY,resource.RLIM_INFINITY))
 os.setpriority(os.PRIO_PROCESS,0,0)
 need(resource.getrlimit(resource.RLIMIT_AS)==(4294967296,4294967296) and resource.getrlimit(resource.RLIMIT_CPU)==(-1,-1)
      and os.getpriority(os.PRIO_PROCESS,0)==0,"actual local process limits")
 r["observed_local_limits"]=dict(RLIMIT_AS=list(resource.getrlimit(resource.RLIMIT_AS)),
  RLIMIT_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),nice=os.getpriority(os.PRIO_PROCESS,0),
  cgroup_mount_present=Path("/sys/fs/cgroup").is_dir(),aggregate_cgroup_limit_observed=False)
 command=[sys.executable,"-I","-S","-B",str(a.entry),"--package",str(package),"build","--compiler",str(a.compiler),"--linker",str(a.linker),"--output",str(out/"build")]
 r.update(argv=command,environment={"PATH":""},inputs=[row for _,_,row in watched]);save(out/"LAUNCH.json",r)
 with (out/"entry.stdout").open("xb") as so,(out/"entry.stderr").open("xb") as se:
  process=subprocess.Popen(command,stdin=subprocess.DEVNULL,stdout=so,stderr=se,cwd=out,env={"PATH":""},start_new_session=True)
  try:code=process.wait(timeout=600);r["timed_out"]=False
  except subprocess.TimeoutExpired:
   r["timed_out"]=True;os.killpg(process.pid,signal.SIGKILL);code=process.wait(timeout=10)
 r.update(exit_code=code,process_reaped=True,both_EOF=True,
  stdout=whole(out/"entry.stdout")[1],stderr=whole(out/"entry.stderr")[1])
 deadline=time.monotonic()+3
 while alive(process.pid) and time.monotonic()<deadline:time.sleep(0.02)
 r["owned_process_group_gone"]=not alive(process.pid)
 if (out/"build/build.json").exists():
  raw,row=whole(out/"build/build.json");build=json.loads(raw)
  r.update(complete_original_build_report=row,original_build_status=build["status"],
   actual_native_tool_process_count=sum(x.get("started") is True for x in build["processes"]))
 need(code==0 and not r["timed_out"] and r["stderr"]["bytes"]==0 and r["owned_process_group_gone"],"original complete ENTRY.build failed")
 raw,row=whole(out/"build/CURRENT110_ENTRY.json");entry=json.loads(raw)
 need(entry["status"]=="PASS_NATIVE_BUILD_ONLY" and entry["complete_tool_processes"]==65
      and entry["runtime_qualified"] is False and entry["numerical_acceptance_executed"] is False,"original unqualified entry result")
 need(build["status"]=="PASS_NATIVE_BUILD_ONLY" and build["all_inputs_unchanged"] is True
      and len(build["units"])==64 and len(build["processes"])==65,"original complete64 and link")
 need(all(x.get("started") is True and x.get("exit_code")==0 and x.get("stdout_EOF") is True
      and x.get("stderr_EOF") is True and x.get("stderr_bytes")==0 and not x.get("timed_out") for x in build["processes"]),"all65 terminal streams")
 native_raw,native=whole(out/"build/heptatorch",(build["native_bytes"],build["native_sha256"]))
 need(native["bytes"]<=16777216,"original image limit")
 for path,before,row0 in watched:
  after,current=whole(path,(row0["bytes"],row0["sha256"]))
  need(after==before and current["version"]==row0["version"],"input changed after actual build")
 r.update(status="PASS_COMPLETE_ORIGINAL65_LOCAL_BUILD_DIAGNOSTIC_ONLY",complete_entry=row,native=native,
  original14_limits=build["limits"],actual_stack=build["stack"],all_bound_inputs_unchanged=True,all65_native_children_completed=True)
except BaseException:
 r["error"]=traceback.format_exc()
 if process is not None and process.poll() is None:os.killpg(process.pid,signal.SIGKILL);process.wait(timeout=10)
 for name in("entry.stdout","entry.stderr"):
  if (out/name).exists():r[name.replace(".","_")]=whole(out/name)[1]
r["elapsed_seconds"]=time.monotonic()-start;receipt=save(out/"REPORT.json",r)
print(json.dumps(dict(status=r["status"],report=receipt,actual_native_tool_process_count=r["actual_native_tool_process_count"],
 aggregate_cgroup_admission=False,runtime_qualified=False),sort_keys=True))
if r["error"]:print(r["error"],file=sys.stderr)
raise SystemExit(1 if r["error"] else 0)
