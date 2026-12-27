"""Execute a new bounded GitHub Actions experiment; retain every original test and failure."""
import argparse,copy,hashlib,json,os,pathlib,re,signal,stat,subprocess,sys,time,traceback
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def stable(p):
 p=Path(p);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;b=f.read();z=os.fstat(f.fileno())
 assert all(getattr(a,k)==getattr(z,k)==getattr(p.lstat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
 return b
def entry(p):return dict(path=str(p),**pin(stable(p)))
def put(p,value):
 b=value if isinstance(value,bytes)else enc(value);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert stable(p)==b;return dict(path=str(p),**pin(b))
def run_bounded(name,command,stdin,timeout,memory,repo,out,code,identity):
 assert re.fullmatch("[a-z0-9-]+",name)and timeout>0 and memory>0
 d=out/"receipts"/name;d.mkdir(parents=True,exist_ok=False)
 unit="ht-retained-r47-"+identity["run_id"]+"-"+identity["run_attempt"]+"-"+name+".service"
 assert re.fullmatch("[A-Za-z0-9_.-]{1,240}",unit)
 q=dict(unit=unit,command=command,cwd=str(repo),uid=os.getuid(),gid=os.getgid(),timeout_seconds=timeout,memory_max_bytes=memory,
 env={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","PYTHONHASHSEED":"0"},new_CI_execution=True)
 rq=put(d/"REQUEST.json",q);obs=d/"OBSERVED_CGROUP.json"
 argv=["/usr/bin/sudo","-n","/usr/bin/systemd-run","--quiet","--wait","--pipe","--service-type=exec","--unit="+unit,
 "--uid="+str(q["uid"]),"--gid="+str(q["gid"]),"--working-directory="+str(repo),
 "--property=MemoryAccounting=yes","--property=MemoryMax="+str(memory),"--property=RuntimeMaxSec="+str(timeout),
 "--property=Nice=0","--property=KillMode=control-group","--property=TimeoutStopSec=15s","--property=OOMPolicy=stop",
 sys.executable,"-I","-S","-B",str(code/"STAGE_ENTRY.py"),rq["path"],str(obs)]
 launch=put(d/"LAUNCH.json",dict(argv=argv,stdin=stdin,environment={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8"},cwd=str(repo),identity=identity))
 p=None;error=None;timed_out=False;start=time.monotonic();so=d/"stdout.log";se=d/"stderr.log"
 try:
  with so.open("xb")as stdout,se.open("xb")as stderr,open(os.devnull if stdin is None else stdin["path"],"rb")as inp:
   if stdin is not None:assert pin(stable(stdin["path"]))=={k:stdin[k]for k in("bytes","sha256")}
   p=subprocess.Popen(argv,stdin=inp,stdout=stdout,stderr=stderr,cwd=repo,env={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8"},start_new_session=True)
   try:p.wait(timeout=timeout+45)
   except subprocess.TimeoutExpired:
    timed_out=True
    try:subprocess.run(["/usr/bin/sudo","-n","/usr/bin/systemctl","kill","--kill-whom=all",unit],capture_output=True,timeout=10)
    except Exception:pass
    if p.poll()is None:os.killpg(p.pid,signal.SIGKILL)
    p.wait(timeout=10)
   stdout.flush();stderr.flush();os.fsync(stdout.fileno());os.fsync(stderr.fileno())
 except BaseException as e:
  error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc())
  if p is not None and p.poll()is None:
   try:subprocess.run(["/usr/bin/sudo","-n","/usr/bin/systemctl","kill","--kill-whom=all",unit],capture_output=True,timeout=10)
   except Exception:pass
   if p.poll()is None:os.killpg(p.pid,signal.SIGKILL)
   p.wait(timeout=10)
 observed=entry(obs)if obs.is_file()else None
 if observed:
  a=json.loads(stable(obs));assert a["unit"]==unit and a["actual_command"]==command and a["memory_max"]==str(memory)and a["runtime_max_seconds"]==timeout
 record=dict(schema="github-actions.actual-bounded-stage.r47.v1",name=name,unit=unit,command=command,cwd=str(repo),stdin=stdin,
 timeout_seconds=timeout,memory_max_bytes=memory,observed_cgroup=observed,launch=launch,identity=identity,
 exit_code=None if p is None else p.poll(),supervisor_timeout=timed_out,elapsed_seconds=time.monotonic()-start,
 output_complete=p is not None and p.poll()is not None and so.is_file()and se.is_file(),
 stdout=entry(so)if so.is_file()else None,stderr=entry(se)if se.is_file()else None,
 error=error,new_CI_execution=True,original_ai395_readback=False)
 rp=put(d/"RECEIPT.json",record)
 print(json.dumps(dict(stage=name,exit_code=record["exit_code"],receipt=rp,observed_cgroup=observed),sort_keys=True),flush=True)
 return rp,record
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--repository",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
 repo=a.repository.absolute();out=a.output.absolute();code=Path(__file__).absolute().parent
 assert not out.exists()and repo.is_dir()and out not in repo.parents and repo not in out.parents
 out.mkdir(parents=True);cfg=json.loads(stable(code/"INPUTS.json"));R=dict(schema="github-actions.retained-cast-experiment.r47.v1",status="PREPARING",stages=[],original_ai395_readback=False)
 py=[sys.executable,"-I","-S","-B"];identity={k:os.environ.get(n,"")for k,n in(("run_id","GITHUB_RUN_ID"),("run_attempt","GITHUB_RUN_ATTEMPT"),("commit","GITHUB_SHA"),("workflow","GITHUB_WORKFLOW"),("repository","GITHUB_REPOSITORY"))}
 assert re.fullmatch("[0-9]+",identity["run_id"])and re.fullmatch("[0-9]+",identity["run_attempt"])and re.fullmatch("[0-9a-f]{40}",identity["commit"])
 assert identity["repository"]=="TrillionniumFoundation/HeptaTorch"
 head=subprocess.run(["/usr/bin/git","-C",str(repo),"rev-parse","HEAD"],capture_output=True,check=True).stdout.decode().strip();assert head==identity["commit"]
 R["identity"]=identity;R["host"]=dict(uname=list(os.uname()),python=sys.version,executable=sys.executable)
 def check(path,e):
  b=stable(path);assert pin(b)=={k:e[k]for k in("bytes","sha256")};return dict(path=str(path),**pin(b))
 def bound(name,command,stdin,seconds,memory,allow_failure=False):
  rp,r=run_bounded(name,command,stdin,seconds,memory,repo,out,code,identity);R["stages"].append(rp)
  assert r["observed_cgroup"]is not None and r["output_complete"]and not r["supervisor_timeout"]and r["error"]is None
  assert r["exit_code"]==0 or(allow_failure and r["exit_code"]==1)
  return rp,r
 try:
  assert os.statvfs(out).f_bavail*os.statvfs(out).f_frsize>=1073741824,"initial output capacity"
  assert Path("/sys/fs/cgroup/cgroup.controllers").is_file(),"cgroup v2 required"
  assert subprocess.run(["/usr/bin/sudo","-n","true"],capture_output=True,timeout=10).returncode==0,"bounded systemd execution requires passwordless sudo"
  for n,e in cfg["scripts"].items():check(code/n,e);compile(stable(code/n),str(code/n),"exec")if n.endswith(".py")else None
  for n,e in cfg["repository_inputs"].items():check(repo/n,e)
  inv=json.loads(stable(code/"CONTROL_INVERSE.json"))
  for label,name in(("cold","COLD.py"),("qualification","QUALIFY.py"),("collector","COLLECT.py")):
   row=inv[label];s=row["whole_before"]
   for before,after in row["edits"]:assert s.count(before)==1;s=s.replace(before,after,1)
   assert s==row["whole_after"]==stable(code/name).decode()
   for before,after in reversed(row["edits"]):assert s.count(after)==1;s=s.replace(after,before,1)
   assert s==row["whole_before"]
  put(out/"INPUTS.json",stable(code/"INPUTS.json"));put(out/"CONTROL_INVERSE.json",stable(code/"CONTROL_INVERSE.json"))
  material=cfg["materializers"]
  bound("parent",py+[str(repo/material["parent"]),"--output",str(out/"parent-materialization")],None,300,2147483648)
  bound("recover",py+[str(repo/material["recovery"]),"--repository",str(repo),"--output",str(out/"recovered822e"),"--parent-assembly",str(out/"parent-materialization/candidate")],None,120,1073741824)
  bound("clients",py+[str(repo/material["clients"]),"--output",str(out/"unified-clients")],None,120,1073741824)
  bound("toolchain",py+[str(repo/material["tools"]),"--repository",str(repo),"--output",str(out/"toolchain")],None,120,1073741824)
  tool_report=json.loads(stable(out/"toolchain/toolchain.json"));assert tool_report["status"]=="PASS_EXACT_TOOLCHAIN_RECOVERY"
  tools={k:check(out/"toolchain"/name,e)for k,name,e in(("compiler","stack-module-compiler",cfg["compiler"]),("linker","stack-linker-session",cfg["linker"]))}
  sq=dict(output=str(out/"source"),checkpoint=entry(repo/cfg["checkpoint"]),parent_original_index=entry(repo/cfg["parent_original_index"]),
   unified_endpoints=entry(repo/cfg["unified_endpoints"]),historical_parent_index=cfg["historical_parent_index"],
   parent_assembly=str(out/"recovered822e/candidate"),unified_assembly=str(out/"unified-clients"),limits=cfg["limits"],builder=cfg["builder"])
  source_request=put(out/"controls/SOURCE_REQUEST.json",sq)
  sr,_=bound("source",py+[str(code/"CANDIDATE.py")],source_request,120,1073741824)
  H=json.loads(stable(out/"source/HANDOFF.json"));I=json.loads(stable(H["source_index"]["path"]))
  bq=dict(candidate_module=entry(code/"CANDIDATE.py"),static_handoff=entry(out/"source/HANDOFF.json"),source_index=H["source_index"],
   static_authority=sr,builder=cfg["builder"],limits=cfg["limits"],**tools)
  cq=dict(bq,binding=entry(code/"BINDING.py"),output=str(out/"cold"))
  cold_request=put(out/"controls/COLD_REQUEST.json",cq)
  cr,_=bound("cold",py+["-c",stable(code/"COLD.py").decode()],cold_request,600,4294967296)
  CH=json.loads(stable(out/"cold/HANDOFF.json"))
  assert CH["native"]["bytes"]<=cfg["limits"]["image_bytes"]
  bq.update(cold_authority=cr,cold_handoff=entry(out/"cold/HANDOFF.json"),cold_report=CH["report"],native=CH["native"])
  bqp=put(out/"controls/BINDING_REQUEST.json",bq)
  records=json.loads(stable(repo/cfg["original_records"]))
  original=records["files"][cfg["original_request_path"]];rawq=original["whole_utf8"].encode()
  assert pin(rawq)=={k:original["pin"][k]for k in("bytes","sha256")}
  oldq=json.loads(rawq);q=copy.deepcopy(oldq)
  def relocate(e):
   old=e["path"];assert old.count("/repository/")==1
   rel=old.split("/repository/",1)[1];assert rel in cfg["repository_inputs"]
   return check(repo/rel,e)
  q["qualifiers"]=[dict(x,script=relocate(x["script"]))for x in oldq["qualifiers"]]
  q["original_qualification_records"]=[relocate(x)for x in oldq["original_qualification_records"]]
  q["original_development"]=relocate(oldq["original_development"])
  q["original_resource_controller"]=relocate(oldq["original_resource_controller"])
  for k in("selector","unified_interface","unified_static_actual","unified_static_handoff","unified_parent_client_roots","whole_controller_inverse"):q.pop(k,None)
  q.update(binding=entry(code/"BINDING.py"),binding_request=bqp,source_index=H["source_index"],native=CH["native"],
   output=str(out/"qualification"),expected_binding_status="PASS_NEW_CI_RETAINED_CAST_SOURCE_AND_ACTUAL65_ONLY",
   client_roots={"matching":str(out/"source/candidate/client14"),"canonical":str(out/"source/candidate/canonical-client14")},
   new_CI_execution=True,original_ai395_readback=False)
  nq=put(out/"controls/QUALIFICATION_REQUEST.json",q)
  put(out/"controls/ORIGINAL_QUALIFICATION_REQUEST.json",rawq)
  put(out/"controls/COMPLETE_QUALIFICATION_REQUEST_PROJECTION.json",dict(whole_before=rawq.decode(),whole_after=stable(nq["path"]).decode(),
   changed_fields={k:dict(before=oldq.get(k),after=q.get(k))for k in set(oldq)|set(q)if oldq.get(k)!=q.get(k)},
   all12_qualifier_scripts_unchanged=True,complete_populations_unchanged=True,original_resource_scope_unchanged=oldq["resource_scope"]==q["resource_scope"],
   new_source_and_native=True,old_ai395_job_reused=False))
  qr,qualified=bound("qualification",py+[str(code/"QUALIFY.py")],nq,3900,4294967296,True)
  QH=json.loads(stable(out/"qualification/HANDOFF.json"));QQ=json.loads(stable(QH["report"]["path"]))
  kq=dict(output=str(out/"collection"),control_inverse=entry(code/"CONTROL_INVERSE.json"),qualification_authority=qr,
   report=QH["report"],handoff=entry(out/"qualification/HANDOFF.json"),native_request=nq,native_controller=entry(code/"QUALIFY.py"),
   functions=["rankn_cast_ad_header_r46_v1","normalization_cast_local_r46_v1"])
  kp=put(out/"controls/COLLECTION_REQUEST.json",kq)
  kr,collected=bound("collection",py+[str(code/"COLLECT.py")],kp,600,4294967296,True)
  R.update(status="PASS_NEW_CI_ORIGINAL64_AND_ALL12"if qualified["exit_code"]==collected["exit_code"]==0 else"FAIL_NEW_CI_ORIGINAL12_OR_COLLECTION",
   source_index=H["source_index"],cold_handoff=entry(out/"cold/HANDOFF.json"),native=CH["native"],qualification_handoff=entry(out/"qualification/HANDOFF.json"),
   collection_handoff=entry(out/"collection/HANDOFF.json")if(out/"collection/HANDOFF.json").is_file()else None,
   public_cast1208=QQ.get("public_cast1208"),int642582=QQ.get("int642582"),original14_limits=cfg["limits"],
   compiler_processes=64,linker_processes=1,qualification_processes=len(QQ["stages"]),original_qualifiers_unchanged=True,
   original822e_object_comparison=None,original822e_build_missing=True,default_profile_modified=False)
 except BaseException as e:
  R.update(status="FAIL_NEW_CI_CONTROL_OR_STAGE",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
 finally:
  R["final_capacity_bytes"]=os.statvfs(out).f_bavail*os.statvfs(out).f_frsize
  R["new_CI_execution"]=True;R["old_ai395_pending_jobs_restarted"]=False
  put(out/"FINAL_REPORT.json",R)
  print(json.dumps(R,sort_keys=True),flush=True)
 return 0 if R["status"]=="PASS_NEW_CI_ORIGINAL64_AND_ALL12"else 1
if __name__=="__main__":raise SystemExit(main())
