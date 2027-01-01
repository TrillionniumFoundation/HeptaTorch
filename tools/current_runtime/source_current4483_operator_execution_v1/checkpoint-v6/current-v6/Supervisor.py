"""Execute two new follow-up source-only CLIs under observed user cgroups.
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
 need(name=="current4483-source-7d8a-v6" and unit=="heptatorch-current4483-source-7d8a-v6.service","explicit new local unit")
 need(stage["timeout_seconds"]==180 and stage["memory_max_bytes"]==2147483648,"fixed new source resource declaration")
 need(command[:5]==["/usr/bin/python3","-I","-S","-B",str(repo/relative(stage["script"]))],"exact CLI prefix")
 read(command[4],cfg["repository_inputs"][stage["script"]])
 d=out/"receipts"/name;d.mkdir(parents=True,exist_ok=False)
 before=manager_query(unit,env);bp=put(d/"UNIT_BEFORE.json",before)
 need(before.get("exit_code") in(0,1,4) and "LoadState=not-found" in before.get("stdout",""),"unit must not already exist")
 q=dict(schema="r47.c188.local-source-stage-request.v1",unit=unit,command=command,cwd=str(repo),uid=os.getuid(),gid=os.getgid(),
  timeout_seconds=180,memory_max_bytes=2147483648,stdin=None,source_script=ident(cfg["repository_inputs"][stage["script"]]),
  env={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","PYTHONHASHSEED":"0","MALLOC_ARENA_MAX":"1"},new_local_execution=True,GitHub_execution=False,
  historical_H_job_restarted=False,original_source_limits_unchanged=True)
 rq=put(d/"REQUEST.json",q);obs=d/"OBSERVED_CGROUP.json"
 argv=["/usr/bin/systemd-run","--user","--quiet","--wait","--pipe","--service-type=exec","--unit="+unit,
  "--working-directory="+str(repo),"--property=MemoryAccounting=yes","--property=MemoryMax=2147483648",
  "--property=RuntimeMaxSec=180","--property=Nice=0","--property=CPUWeight=100","--property=KillMode=control-group",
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
 ap=argparse.ArgumentParser(description="Run the two fixed follow-up source CLIs after four successful source gates recorded in two independent executions.")
 ap.add_argument("--inputs",type=Path,required=True);a=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"invoke /usr/bin/python3 -I -S -B")
 code=Path(__file__).absolute().parent;input_raw=read(a.inputs.absolute());cfg=parse(input_raw)
 need(cfg["schema"]=="r47.c188.complex-generic-followup-inputs.v1","explicit follow-up schema")
 repo=Path(cfg["repository"]);out=Path(cfg["output"])
 need(repo.is_dir() and not out.exists() and repo not in out.parents and out not in repo.parents,"fresh independent follow-up output")
 out.mkdir(parents=True)
 R=dict(schema="r47.c188.complex-generic-followup-report.v1",status="PREPARING",stages=[],started_time_ns=time.time_ns(),
  new_local_execution=True,GitHub_execution=False,old_H_job_replayed=False,compiler_executed=False,linker_executed=False,
  native_executed=False,Torch_executed=False,cold_qualification=None,native_qualification=None,full_SOURCE_admission=None)
 def capacity():
  v=os.statvfs(out);return dict(available_bytes=v.f_bavail*v.f_frsize,available_inodes=v.f_favail)
 try:
  R["initial_capacity"]=capacity();need(R["initial_capacity"]["available_bytes"]>=1073741824,"one GiB initial output reserve")
  cm=parse(read(code/"CONTROL_MANIFEST.json"))
  need(members(code)==set(cm["files"])|{"CONTROL_MANIFEST.json"},"whole current control directory")
  for name,e in cm["files"].items():read(code/relative(name),e)
  need(members(repo)==set(cfg["repository_inputs"]),"exact fixed follow-up repository membership")
  for name,e in cfg["repository_inputs"].items():read(repo/relative(name),e)
  need(Path("/sys/fs/cgroup/cgroup.controllers").is_file(),"actual cgroup v2")
  uid=os.getuid();runtime=Path("/run/user")/str(uid)
  need(runtime.is_dir() and runtime.stat().st_uid==uid and (runtime/"bus").exists(),"same account user manager")
  env={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","XDG_RUNTIME_DIR":str(runtime),"DBUS_SESSION_BUS_ADDRESS":"unix:path="+str(runtime/"bus")}
  identity=dict(uid=uid,gid=os.getgid(),pid=os.getpid(),python=sys.version,flags=str(sys.flags),uname=list(os.uname()),
   boot_id=Path("/proc/sys/kernel/random/boot_id").read_text().strip(),cwd=str(Path.cwd()),user_bus=str(runtime/"bus"))
  R["identity"]=identity;put(out/"IDENTITY.json",identity);put(out/"INPUTS.json",input_raw)
  predecessor=cfg["predecessor"];prior=parse(read(predecessor["report"]["path"],predecessor["report"]))
  need(prior["status"]=="PASS_NEW_LOCAL_REMAINING_TWO_SOURCE_GATES_ONLY" and prior["new_local_execution"] is True and prior["GitHub_execution"] is False,"actual successful independent source predecessor")
  need(prior["compiler_executed"] is False and prior["native_executed"] is False and prior["full_SOURCE_admission"] is None,"parent source-only boundary")
  need(prior["earlier_two_stages_reexecuted"] is False and len(prior["prior_source_gates"])==2 and len(prior["stages"])==2,"explicit prior two plus newly executed two")
  parent_stages=prior["prior_source_gates"]+prior["stages"]
  need([r["name"] for r in parent_stages]==["combined-source","unified-half-clients","bfloat16-fill","half-channels-last"],"complete actual parent stage population")
  actual_parent=[]
  for stage in parent_stages:
   need(stage["status"]=="PASS","all four parent source gates actually completed")
   e=stage["actual_receipt"];receipt=parse(read(e["path"],e))
   need(receipt["exit_code"]==0 and receipt["output_complete"] and not receipt["supervisor_timeout"] and receipt["error"] is None,"complete zero parent receipt")
   need(receipt["timeout_seconds"]==180 and receipt["memory_max_bytes"]==2147483648 and receipt["observation_check"] is True,"original parent resource observations")
   for key in ("request","launch","unit_before","unit_after","observed_cgroup","stdout","stderr"):
    read(receipt[key]["path"],receipt[key])
   actual_parent.append(dict(name=stage["name"],receipt=e))
  parent_index_raw=read(predecessor["index"]["path"],predecessor["index"]);parent_index=parse(parent_index_raw)
  need(prior["stages"][-1]["source_index"]==predecessor["index"],"exact final parent source index")
  need(parent_index["schema"]=="r47.half-channels-last-direct-cast-source.v1" and parent_index["unit_count"]==64 and parent_index["limits"]==cfg["limits"],"exact format input schema and64/14")
  vr=read(code/"ORIGINAL_CI_SOURCE_CHECKS.py",ORIGINAL_VERIFIER)
  V=types.ModuleType("_exact_published_followup_source_checks");V.__file__=str(code/"ORIGINAL_CI_SOURCE_CHECKS.py");sys.modules[V.__name__]=V
  exec(compile(vr,V.__file__,"exec"),V.__dict__)
  before=V.verify_assembly(Path(predecessor["assembly"]),parent_index,True)
  R["predecessor"]=dict(report=predecessor["report"],index=predecessor["index"],actual_parent=actual_parent,complete110=before)
  need([s["name"] for s in cfg["stages"]]==["complex-source","generic-fill"] and len(cfg["stages"])==2,"exact two follow-up stages")
  succeeded=set();indices={}
  for stage in cfg["stages"]:
   name=stage["name"]
   if not set(stage["dependencies"])<=succeeded:
    R["stages"].append(dict(name=name,status="SKIPPED_DEPENDENCY_FAILED",dependencies=stage["dependencies"]));continue
   row=dict(name=name,status="STARTING");R["stages"].append(row)
   try:
    rp,actual=run_bounded(stage,repo,out,code,env,cfg);row["actual_receipt"]=rp
    need(actual["output_complete"] and not actual["supervisor_timeout"] and actual["error"] is None,"complete actual source stage")
    need(actual["observed_cgroup"] is not None and actual["observation_check"] is True and actual["exit_code"]==0,"successful bounded source stage")
    destination=out/relative(stage["output"]);report_path=destination/relative(stage["report"]);report=parse(read(report_path))
    need(report["status"]==stage["expected_status"] and report["compiler_executed"] is False and report["native_executed"] is False,"exact source-only report")
    ixpath=destination/"STATIC_SOURCE_INDEX.json";index=parse(read(ixpath));counts=index["counts"] if name=="complex-source" else index
    need(index["schema"]==stage["index_schema"] and counts["unit_count"]==64 and index["limits"]==cfg["limits"],"complete original64/14 output index")
    validated=V.verify_assembly(destination/relative(stage["assembly"]),index,True)
    row.update(status="PASS",report=entry(report_path),source_index=entry(ixpath),complete110=validated)
    if name=="complex-source":
     need(report["all_read_inputs_unchanged"] is True and report["cold65"] is None and report["actual318"] is None,"complex source-only boundaries")
     si=report["complete_source_inverse"];ci=report["complete_client_inverse"]
     source_inverse=parse(read(si["path"],si));client_inverse=parse(read(ci["path"],ci))
     need(source_inverse["all82_forward_inverse"] is True and set(client_inverse)=={"matching","canonical"} and all(r["full14_forward_inverse"] is True for r in client_inverse.values()),"complete source/client inverse records")
     for group,role in (("client14","matching"),("canonical_client14","canonical")):
      for n,e in parent_index[group].items():
       if n!="heptatorch/_tensor.py":need(ident(e)==ident(index[group][n]),"other26 clients preserved")
      spec=parse(read(repo/("tools/current_runtime/half_complex_source_draft_r47_v1/FRONTEND_"+role.upper()+".json"),cfg["repository_inputs"]["tools/current_runtime/half_complex_source_draft_r47_v1/FRONTEND_"+role.upper()+".json"]))
      need(ident(parent_index[group]["heptatorch/_tensor.py"])==ident(spec["before"]) and ident(index[group]["heptatorch/_tensor.py"])==ident(spec["after"]),"complete two frontend identities")
     row["source_inverse"]=si;row["client_inverse"]=ci
    else:
     need(report["all28_unchanged"] is True and report["actual_cold"] is None and report["actual_native"] is None and report["full_SOURCE_admission"] is None,"generic source-only boundaries")
     for group in ("client14","canonical_client14"):
      need({n:ident(e) for n,e in index[group].items()}=={n:ident(e) for n,e in indices["complex-source"][group].items()},"whole28 unchanged by generic fill")
     spec=parse(read(repo/"tools/current_runtime/tocopy_generic_nograd_fill_r47_v1/PATCH_SPEC.json",cfg["repository_inputs"]["tools/current_runtime/tocopy_generic_nograd_fill_r47_v1/PATCH_SPEC.json"]))
     expected={"tools/current_runtime/source/runtime.hepta","tools/current_runtime/source/manifest.json",*spec["changed_owner_paths"]}
     changed={n for n,e in index["source82"].items() if ident(e)!=ident(indices["complex-source"]["source82"][n])}
     need(changed==expected and sorted(changed)==report["changed_files"],"exact generic source-member changes")
     row["source_inverse"]=report["inverse"];read(report["inverse"]["path"],report["inverse"])
     read(report["inverse_identity"]["path"],report["inverse_identity"])
    succeeded.add(name);indices[name]=index
   except BaseException as e:
    row.update(status="FAIL",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
  need(V.verify_assembly(Path(predecessor["assembly"]),parent_index,True)==before and read(predecessor["index"]["path"],predecessor["index"])==parent_index_raw,"parent whole110 remains frozen")
  for name,e in cfg["repository_inputs"].items():read(repo/relative(name),e)
  need(members(repo)==set(cfg["repository_inputs"]),"fixed follow-up source package membership unchanged")
  R["status"]="PASS_NEW_LOCAL_COMPLEX_AND_GENERIC_SOURCE_GATES_ONLY" if len(succeeded)==2 else "FAIL_NEW_LOCAL_FOLLOWUP_SOURCE_STAGE"
 except BaseException as e:
  R.update(status="FAIL_NEW_LOCAL_FOLLOWUP_CONTROL_OR_VERIFICATION",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
 finally:
  R["finished_time_ns"]=time.time_ns();R["final_capacity"]=capacity();rp=put(out/"FINAL_REPORT.json",R)
  inventory={name:entry(out/relative(name)) for name in sorted(members(out))}
  ip=put(out/"ALL_ARTIFACTS.json",dict(schema="r47.c188.complete-followup-source-artifacts.v1",files=inventory,files_count=len(inventory),bytes=sum(e["bytes"] for e in inventory.values())))
  hp=put(out/"HANDOFF.json",dict(schema="r47.c188.followup-source-handoff.v1",status=R["status"],report=rp,artifacts=ip,original14limits=cfg["limits"],new_local_execution=True,GitHub_execution=False,old_H_job_replayed=False,compiler_executed=False,native_executed=False,actual_cold=None,actual_native=None,full_SOURCE_admission=None))
  print("R47_C188_FOLLOWUP_FINAL="+json.dumps(dict(status=R["status"],handoff=hp,report=rp),sort_keys=True),flush=True)
 return 0 if R["status"]=="PASS_NEW_LOCAL_COMPLEX_AND_GENERIC_SOURCE_GATES_ONLY" else 1
if __name__=="__main__":raise SystemExit(main())
