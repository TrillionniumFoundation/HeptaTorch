"""Execute four new local source-only CLIs under observed user cgroups.
This is an operator-host execution. It does not impersonate GitHub Actions or
resume any historical H job. Every output and failed stage remains on disk.
"""
import argparse,hashlib,json,os,re,signal,stat,subprocess,sys,time,traceback,types
from pathlib import Path
ORIGINAL_VERIFIER={"bytes":35061,"sha256":"d40e14c7a7d7052afe31077d849b315c648ee842e7f0c606e7a7b157b2d0de2e"}
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def ident(e):return {k:e[k] for k in("bytes","sha256")}
def unique(rows):
 out={}
 for k,v in rows:
  need(k not in out,"duplicate JSON key");out[k]=v
 return out
def parse(raw):return json.loads(raw,object_pairs_hook=unique)
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path,expected=None):
 p=Path(path);need(p.is_absolute() and not any(x.is_symlink() for x in(p,*p.parents)),"absolute non-symlink input")
 with p.open("rb") as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,"regular single-link input");raw=f.read();b=os.fstat(f.fileno())
 c=p.lstat();need(all(getattr(a,k)==getattr(b,k)==getattr(c,k) for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input")
 if expected is not None:need(pin(raw)==ident(expected),"complete fixed file "+str(p))
 return raw
def entry(path):return dict(path=str(path),**pin(read(path)))
def put(path,value):
 raw=value if isinstance(value,bytes) else enc(value)
 need(not any(x.is_symlink() for x in(path,*path.parents)),"ordinary output")
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
 need(read(path)==raw,"complete output readback");return dict(path=str(path),**pin(raw))
def relative(name):
 p=Path(name);need(name and str(p)==name and not p.is_absolute() and ".." not in p.parts,"normalized relative path");return p
def members(root):
 result=set()
 for path in root.rglob("*"):
  need(not path.is_symlink(),"symbolic member")
  mode=path.lstat().st_mode;need(stat.S_ISDIR(mode) or stat.S_ISREG(mode),"ordinary member")
  if stat.S_ISREG(mode):result.add(path.relative_to(root).as_posix())
 return result
def manager_query(unit,env):
 argv=["/usr/bin/systemctl","--user","show",unit,"--property=Id,LoadState,ActiveState,SubState,Result,ExecMainCode,ExecMainStatus,MainPID,ControlGroup,MemoryMax,RuntimeMaxUSec"]
 try:
  p=subprocess.run(argv,capture_output=True,timeout=10,env=env)
  return dict(argv=argv,exit_code=p.returncode,stdout=p.stdout.decode(),stderr=p.stderr.decode())
 except BaseException as e:return dict(argv=argv,error_type=type(e).__name__,error=str(e))
def kill_own_unit(unit,env):
 argv=["/usr/bin/systemctl","--user","kill","--kill-whom=all",unit]
 try:
  p=subprocess.run(argv,capture_output=True,timeout=10,env=env)
  return dict(argv=argv,exit_code=p.returncode,stdout=p.stdout.decode(),stderr=p.stderr.decode())
 except BaseException as e:return dict(argv=argv,error_type=type(e).__name__,error=str(e))
def run_bounded(stage,repo,out,code,env,cfg):
 name=stage["name"];unit=stage["unit"];command=stage["command"]
 need(re.fullmatch("[a-z0-9-]+",name) and unit=="heptatorch-r47-c188-"+name+"-v2.service","explicit new local unit")
 need(stage["timeout_seconds"]==180 and stage["memory_max_bytes"]==2147483648,"fixed new source resource declaration")
 need(command[:5]==["/usr/bin/python3","-I","-S","-B",str(repo/relative(stage["script"]))],"exact CLI prefix")
 read(command[4],cfg["repository_inputs"][stage["script"]])
 d=out/"receipts"/name;d.mkdir(parents=True,exist_ok=False)
 before=manager_query(unit,env);bp=put(d/"UNIT_BEFORE.json",before)
 need(before.get("exit_code") in(0,1,4) and "LoadState=not-found" in before.get("stdout",""),"unit must not already exist")
 q=dict(schema="r47.c188.local-source-stage-request.v1",unit=unit,command=command,cwd=str(repo),uid=os.getuid(),gid=os.getgid(),
  timeout_seconds=180,memory_max_bytes=2147483648,stdin=None,source_script=ident(cfg["repository_inputs"][stage["script"]]),
  env={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","PYTHONHASHSEED":"0"},new_local_execution=True,GitHub_execution=False,
  historical_H_job_restarted=False,original_source_limits_unchanged=True)
 rq=put(d/"REQUEST.json",q);obs=d/"OBSERVED_CGROUP.json"
 argv=["/usr/bin/systemd-run","--user","--quiet","--wait","--pipe","--service-type=exec","--unit="+unit,
  "--working-directory="+str(repo),"--property=MemoryAccounting=yes","--property=MemoryMax=2147483648",
  "--property=RuntimeMaxSec=180","--property=Nice=0","--property=KillMode=control-group",
  "--property=TimeoutStopSec=15s","--property=OOMPolicy=stop",
  "--setenv=XDG_RUNTIME_DIR="+env["XDG_RUNTIME_DIR"],"--setenv=DBUS_SESSION_BUS_ADDRESS="+env["DBUS_SESSION_BUS_ADDRESS"],
  "/usr/bin/python3","-I","-S","-B",str(code/"LOCAL_STAGE_ENTRY.py"),rq["path"],str(obs)]
 launch=put(d/"LAUNCH.json",dict(argv=argv,stdin=None,cwd=str(repo),environment=env,new_local_execution=True,unit_before=bp))
 p=None;error=None;timed_out=False;cleanup=[];start=time.monotonic();so=d/"stdout.log";se=d/"stderr.log"
 try:
  with so.open("xb") as stdout,se.open("xb") as stderr,open(os.devnull,"rb") as inp:
   p=subprocess.Popen(argv,stdin=inp,stdout=stdout,stderr=stderr,cwd=repo,env=env,start_new_session=True)
   try:p.wait(timeout=225)
   except subprocess.TimeoutExpired:
    timed_out=True;cleanup.append(kill_own_unit(unit,env))
    if p.poll() is None:os.killpg(p.pid,signal.SIGKILL)
    p.wait(timeout=10)
   stdout.flush();stderr.flush();os.fsync(stdout.fileno());os.fsync(stderr.fileno())
 except BaseException as e:
  error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc())
  if p is not None and p.poll() is None:
   cleanup.append(kill_own_unit(unit,env))
   if p.poll() is None:os.killpg(p.pid,signal.SIGKILL)
   p.wait(timeout=10)
 observed=entry(obs) if obs.is_file() else None
 observation_check=None
 if observed:
  try:
   a=parse(read(obs));need(a["unit"]==unit and a["actual_command"]==command and a["memory_max"]=="2147483648" and a["runtime_max_seconds"]==180,"whole actual observation")
   need(a["new_local_execution"] is True and a["GitHub_execution"] is False and a["old_H_job_replayed"] is False,"exact new execution scope")
   observation_check=True
  except BaseException as e:
   observation_check=False;error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc())
 after=put(d/"UNIT_AFTER.json",manager_query(unit,env))
 record=dict(schema="r47.c188.actual-local-source-stage.v1",name=name,unit=unit,command=command,cwd=str(repo),stdin=None,
  request=rq,launch=launch,unit_before=bp,unit_after=after,timeout_seconds=180,memory_max_bytes=2147483648,
  observed_cgroup=observed,observation_check=observation_check,exit_code=None if p is None else p.poll(),
  supervisor_timeout=timed_out,elapsed_seconds=time.monotonic()-start,supervisor_pid=None if p is None else p.pid,
  output_complete=p is not None and p.poll() is not None and so.is_file() and se.is_file(),
  stdout=entry(so) if so.is_file() else None,stderr=entry(se) if se.is_file() else None,cleanup=cleanup,error=error,
  new_local_execution=True,GitHub_execution=False,old_H_job_replayed=False)
 rp=put(d/"RECEIPT.json",record)
 print("R47_C188_STAGE="+json.dumps(dict(stage=name,exit_code=record["exit_code"],receipt=rp,observed_cgroup=observed),sort_keys=True),flush=True)
 return rp,record
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--inputs",type=Path,required=True);a=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"invoke /usr/bin/python3 -I -S -B")
 code=Path(__file__).absolute().parent;input_raw=read(a.inputs.absolute());cfg=parse(input_raw)
 need(cfg["schema"]=="r47.c188.local-source-validation-inputs.v1" and cfg["fixed_commit"]=="3637d2af3a758d0f9469df75a3e9aa50a8ffa955","fixed new input declaration")
 repo=Path(cfg["repository"]);out=Path(cfg["output"]);G=Path(cfg["preparation"])
 need(repo.is_dir() and not out.exists() and repo not in out.parents and out not in repo.parents,"fresh source output outside input repository")
 out.mkdir(parents=True)
 R=dict(schema="r47.c188.local-source-validation-report.v1",status="PREPARING",stages=[],started_time_ns=time.time_ns(),
  host=cfg["host"],pty_session=cfg["pty_session"],fixed_git_input_parent_commit=cfg["fixed_commit"],new_composer_overlay=cfg["new_source_overlay"],
  GitHub_execution=False,new_local_execution=True,old_H_job_replayed=False,compiler_executed=False,linker_executed=False,
  native_executed=False,Torch_executed=False,cold_qualification=None,native_qualification=None,full_SOURCE_admission=None)
 def capacity():
  v=os.statvfs(out);return dict(available_bytes=v.f_bavail*v.f_frsize,available_inodes=v.f_favail)
 try:
  R["initial_capacity"]=capacity();need(R["initial_capacity"]["available_bytes"]>=1073741824,"one GiB initial output reserve")
  manifest=parse(read(code/"CONTROL_MANIFEST.json"));need(members(code)==set(manifest["files"])|{"CONTROL_MANIFEST.json"},"exact local control directory")
  for name,expected in manifest["files"].items():read(code/relative(name),expected)
  read(G/"PREFLIGHT_TERMINAL_PREFIX.raw",cfg["original_preflight_terminal_prefix"])
  need(Path("/sys/fs/cgroup/cgroup.controllers").is_file(),"actual cgroup v2")
  uid=os.getuid();runtime=Path("/run/user")/str(uid)
  need(runtime.is_dir() and runtime.stat().st_uid==uid and (runtime/"bus").exists(),"current account user bus exists")
  env={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","XDG_RUNTIME_DIR":str(runtime),"DBUS_SESSION_BUS_ADDRESS":"unix:path="+str(runtime/"bus")}
  identity=dict(uid=uid,gid=os.getgid(),pid=os.getpid(),python=sys.version,flags=str(sys.flags),uname=list(os.uname()),
   boot_id=Path("/proc/sys/kernel/random/boot_id").read_text().strip(),cwd=str(Path.cwd()),user_bus=str(runtime/"bus"))
  R["identity"]=identity;put(out/"IDENTITY.json",identity)
  need(members(repo)==set(cfg["repository_inputs"]),"complete fixed leaf-input repository")
  for name,expected in cfg["repository_inputs"].items():read(repo/relative(name),expected)
  verifier_raw=read(code/"ORIGINAL_CI_SOURCE_CHECKS.py",ORIGINAL_VERIFIER)
  V=types.ModuleType("_exact_published_ci_source_checks");V.__file__=str(code/"ORIGINAL_CI_SOURCE_CHECKS.py");sys.modules[V.__name__]=V
  exec(compile(verifier_raw,V.__file__,"exec"),V.__dict__)
  parents={}
  for label in("CDE822e","half18"):
   row=cfg["parent_inputs"][label];ix=read(row["index"],row["identity"]);index=parse(ix)
   need(index["unit_count"]==64 and index["limits"]==cfg["limits"],"original input64/14")
   parents[label]=dict(index=entry(row["index"]),members=V.verify_assembly(Path(row["assembly"]),index,False))
  u=cfg["parent_inputs"]["unified28"];endpoints=parse(read(repo/relative(u["endpoints"]),cfg["repository_inputs"][u["endpoints"]]))["after"]
  parents["unified28"]={}
  for group in("client14","canonical_client14"):
   root=Path(u["assembly"])/group;need(members(root)==set(endpoints[group]) and len(endpoints[group])==14,"original unified14 membership")
   parents["unified28"][group]={name:pin(read(root/relative(name),e)) for name,e in endpoints[group].items()}
  put(out/"PARENTS_COMPLETE_READBACK.json",parents);put(out/"INPUTS.json",input_raw)
  need(len(cfg["stages"])==4 and [s["name"] for s in cfg["stages"]]==["combined-source","unified-half-clients","bfloat16-fill","half-channels-last"],"four original source stages")
  succeeded=set()
  for stage in cfg["stages"]:
   name=stage["name"]
   if not set(stage["dependencies"])<=succeeded:
    R["stages"].append(dict(name=name,status="SKIPPED_DEPENDENCY_FAILED",dependencies=stage["dependencies"]));continue
   row=dict(name=name,status="STARTING")
   R["stages"].append(row)
   try:
    rp,actual=run_bounded(stage,repo,out,code,env,cfg);row["actual_receipt"]=rp
    need(actual["output_complete"] and not actual["supervisor_timeout"] and actual["error"] is None,"complete source stage output")
    need(actual["observed_cgroup"] is not None and actual["observation_check"] is True,"actual matching resource observation")
    need(actual["exit_code"]==0,"source stage nonzero exit")
    report_path=out/relative(stage["output"])/relative(stage["report"]);report=parse(read(report_path))
    need(report["status"]==stage["expected_status"] and report["compiler_executed"] is False and report["native_executed"] is False,"actual source-only terminal report")
    row.update(status="PASS",report=entry(report_path),source_index=entry(report_path.parent/"STATIC_SOURCE_INDEX.json"))
    succeeded.add(name)
   except BaseException as e:
    row.update(status="FAIL",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
  if len(succeeded)==4:
   R["verification"]=dict(before_fill=V.verify_final(out,cfg),fill=V.verify_fill(out,cfg,repo),format=V.verify_format(out,cfg,repo))
   for name,expected in cfg["repository_inputs"].items():read(repo/relative(name),expected)
   need(members(repo)==set(cfg["repository_inputs"]),"fixed input membership unchanged")
   R["status"]="PASS_NEW_LOCAL_FOUR_SOURCE_GATES_ONLY"
  else:R["status"]="FAIL_NEW_LOCAL_SOURCE_STAGE"
 except BaseException as e:
  R.update(status="FAIL_NEW_LOCAL_SOURCE_CONTROL_OR_VERIFICATION",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
 finally:
  R["finished_time_ns"]=time.time_ns();R["final_capacity"]=capacity()
  rp=put(out/"FINAL_REPORT.json",R)
  inventory={name:entry(out/relative(name)) for name in sorted(members(out))}
  ip=put(out/"ALL_ARTIFACTS.json",dict(schema="r47.c188.complete-new-source-artifacts.v1",files=inventory,files_count=len(inventory),bytes=sum(e["bytes"] for e in inventory.values())))
  hp=put(out/"HANDOFF.json",dict(schema="r47.c188.local-source-handoff.v1",status=R["status"],report=rp,artifacts=ip,original14limits=cfg["limits"],
   new_local_execution=True,GitHub_execution=False,old_H_job_replayed=False,compiler_executed=False,native_executed=False,
   actual_cold=None,actual_native=None,full_SOURCE_admission=None))
  print("R47_C188_SOURCE_FINAL="+json.dumps(dict(status=R["status"],handoff=hp,report=rp),sort_keys=True),flush=True)
 return 0 if R["status"]=="PASS_NEW_LOCAL_FOUR_SOURCE_GATES_ONLY" else 1
if __name__=="__main__":raise SystemExit(main())
