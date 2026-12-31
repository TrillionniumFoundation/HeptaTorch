#!/usr/bin/env python3
"""Restore, compose, bind and prepare one fixed final candidate at one Git head."""
import argparse,hashlib,json,os,resource,signal,stat,subprocess,sys,time,traceback
from pathlib import Path
EXPECTED_INPUTS={"bytes":18205,"sha256":"c4331ee8dad09f63fddfdd74dac004ab39685e7306cfc6ee783b50e4d95c329a"}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def parse(b):
 def unique(pairs):
  d={}
  for k,v in pairs:need(k not in d,"duplicate JSON field");d[k]=v
  return d
 return json.loads(b,object_pairs_hook=unique)
def version(s):return (s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def safe(root,name):
 p=Path(name);need(not p.is_absolute() and p.as_posix()==name and ".." not in p.parts,"ordinary closed relative path");return root/p
def read(path,want=None):
 path=path.absolute();need(not any(p.is_symlink() for p in (path,*path.parents)),"ordinary whole path")
 with path.open("rb") as h:
  a=os.fstat(h.fileno());need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,"ordinary single-link input");raw=h.read();b=os.fstat(h.fileno())
 need(version(a)==version(b)==version(path.lstat()) and len(raw)==a.st_size,"whole stable input")
 if want is not None:
  need(pin(raw)=={k:want[k] for k in ("bytes","sha256")},"fixed entire input "+str(path))
  if "git_blob_sha" in want:need(git(raw)==want["git_blob_sha"],"whole Git body identity")
 return raw
def put(path,raw):
 need(not any(p.is_symlink() for p in (path,*path.parents)),"ordinary output path")
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb") as h:h.write(raw);h.flush();os.fsync(h.fileno())
 need(read(path)==raw,"whole created output")
def same_head(repo,head,path,raw):
 rel=path.absolute().relative_to(repo).as_posix()
 value=subprocess.check_output(["git","--no-replace-objects","-C",str(repo),"cat-file","blob",head+":"+rel],timeout=10)
 need(value==raw,"entire same-head file "+rel)
def run(output,name,argv,repo,started):
 d=output/"processes"/name;d.mkdir(parents=True,exist_ok=False);begin=time.monotonic();usage=resource.getrusage(resource.RUSAGE_CHILDREN);process=None;failure=None;timed=False
 try:
  with (d/"stdout.log").open("xb") as stdout,(d/"stderr.log").open("xb") as stderr:
   process=subprocess.Popen(argv,cwd=repo,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,start_new_session=True,close_fds=True)
   try:process.wait(timeout=max(0.001,180-(time.monotonic()-started)))
   except BaseException as error:
    timed=isinstance(error,(TimeoutError,subprocess.TimeoutExpired));failure=error
    try:os.killpg(process.pid,signal.SIGKILL)
    except ProcessLookupError:pass
    process.wait(timeout=5)
 finally:
  after=resource.getrusage(resource.RUSAGE_CHILDREN)
  row={"name":name,"argv":[str(x) for x in argv],"cwd":str(repo),"started":process is not None,"exit_code":None if process is None else process.returncode,"elapsed_seconds":time.monotonic()-begin,"child_user_seconds":after.ru_utime-usage.ru_utime,"child_system_seconds":after.ru_stime-usage.ru_stime,"timed_out":timed,"native_tool_execution":False}
  for role in ("stdout","stderr"):
   p=d/(role+".log")
   if p.exists():row[role]={"path":str(p),**pin(read(p))};row[role+"_EOF"]=True
   else:row[role]=None;row[role+"_EOF"]=False
  if failure is not None:row["error"]={"type":type(failure).__name__,"message":str(failure)}
  put(d/"PROCESS.json",enc(row))
 if failure is not None:raise failure
 need(process is not None and process.returncode==0 and row["stdout_EOF"] and row["stderr_EOF"] and row["stderr"]["bytes"]==0,"complete preparation child failed: "+name)
 return row
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--repo",type=Path,required=True);ap.add_argument("--head",required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_CPU,(120,120));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
 def alarm(signum,frame):raise TimeoutError("complete 180-second preparation budget")
 signal.signal(signal.SIGALRM,alarm);signal.alarm(180)
 repo=a.repo.resolve();output=a.output.absolute();need(not output.exists() and repo not in output.parents and output not in repo.parents,"new preparation outside repository")
 output.mkdir(parents=True,exist_ok=False);started=time.monotonic();code=1;report={"schema":"heptatorch.final-candidate.same-head-preparation-result.v1","status":"RUNNING","head":a.head,"processes":[],"native_executed":False,"image_identity":None,"fresh65_qualification":None,"machine64_qualification":None,"original3043_qualification":None,"original_production_source_origin_admission":False}
 try:
  need(len(a.head)==40 and all(c in "0123456789abcdef" for c in a.head),"exact head")
  need(subprocess.check_output(["git","--no-replace-objects","-C",str(repo),"rev-parse","HEAD"],timeout=10).decode().strip()==a.head,"actual checkout head")
  self_path=Path(__file__).resolve();self_raw=read(self_path);same_head(repo,a.head,self_path,self_raw)
  ip=self_path.with_name("CI_INPUTS.json");ir=read(ip,EXPECTED_INPUTS);same_head(repo,a.head,ip,ir);doc=parse(ir)
  need(doc["schema"]=="heptatorch.final-candidate.same-head-ci-preparation-inputs.v1" and doc["files_count"]==len(doc["files"])==58,"complete frozen dependency population")
  before={}
  for row in doc["files"]:
   path=safe(repo,row["path"]);raw=read(path,row);same_head(repo,a.head,path,raw);need(row["path"] not in before,"unique full dependency");before[row["path"]]={"version":list(version(path.stat())),**pin(raw),"git_blob_sha":git(raw)}
  put(output/"SAME_HEAD_INPUT_BINDINGS.json",enc({"head":a.head,"files":before,"files_count":len(before),"native_executed":False}))
  parent=output/"parent";composition=output/"composition";scope=output/"strict-scope"
  def launch(name,args):report["processes"].append(run(output,name,[sys.executable,"-I","-S","-B",*map(str,args)],repo,started))
  launch("restore-fixed-parent112",[repo/doc["source_restorer"],"--capsule",repo/doc["source_capsule"],"--output",parent])
  r=parse(read(parent/"RESTORATION_REPORT.json"));need(r["status"]=="PASS_COMPLETE112_AND_ORIGINAL_SOURCE_GATE" and len(r["files"])==112 and r["native_executed"] is False,"complete actual fixed restoration")
  controls=repo/doc["composition_controls"]
  launch("compose-exact-final112",[controls/"COMPOSE.py","--parent-package",parent/"package","--inputs",controls,"--output",composition])
  c=parse(read(composition/"COMPOSITION_REPORT.json"));need(c["status"]=="PASS_COMPLETE112_SOURCE_COMPOSITION_AND_ORIGINAL64_CHECK" and c["all_original_inputs_unchanged"] is True and c["native_processes"]==0,"complete exact original Python source composition")
  sp=repo/doc["strict_scope_controls"];cp=doc["candidate_profile"]
  launch("strict-thirteen-source-scope",[sp/"CHECK_STRICT_COMPOSITION_SOURCE.v2.py","--repo",repo,"--head",a.head,"--inputs",sp,"--parent-package",parent/"package","--candidate-package",composition/"package","--candidate-profile-bytes",cp["bytes"],"--candidate-profile-sha256",cp["sha256"],"--output",scope])
  s=parse(read(scope/"REPORT.json"));need(s["status"]=="PASS_EXACT13_ADDITIONS_ALL4470_ABIS_FULL112_INVERSES_AND_SOURCE64" and s["all_inputs_unchanged"] is True and s["source_counts"]==doc["core_counts"] and s["all64_external_call_instructions"]==26550 and s["aggregate_call_instructions"]==51351,"complete independent source scope and separate exact call counts")
  expected=parse(read(controls/"EXPECTED_COMPLETE_PACKAGE.json"));need(len(expected["files"])==112,"all new expected112 file identities")
  destination=repo/doc["installed_package"];destination.mkdir(parents=True,exist_ok=True);installed=[]
  for row in expected["files"]:
   source=safe(composition/"package",row["path"]);raw=read(source,row);target=safe(destination,row["path"]);existed=target.exists()
   if existed:need(read(target,row)==raw,"existing tracked candidate body equals exact prepared bytes")
   else:put(target,raw)
   need(read(target,row)==raw,"complete installed candidate body");installed.append({"path":row["path"],**pin(raw),"git_blob_sha":git(raw),"already_present":existed,"installed_path":str(target),"retained_complete_body_path":str(source)})
  need(read(destination/"PROFILE.json",cp)==read(repo/"runtime/current110_final_scalar_bulk_shared_v1/PROFILE.json",cp),"exact tracked profile installation")
  native=repo/doc["native_controls"];preflight=output/"native-bindings"
  launch("native-binding-and-active-inspector",[native/"CHECK_NATIVE_BINDINGS.v2.py","--repo",repo,"--head",a.head,"--package",destination,"--output",preflight])
  p=parse(read(preflight/"REPORT.json"));need(p["status"]=="PASS_EXACT_THREE_DERIVATIONS_113_ACTIVE_SOURCE_AND_ENTRY_CONTROLS" and p["source110_and_all113_package_inputs_unchanged"] is True and p["native_dispatched"] is False and p["driver_derivation"]["allowed_stages"]==["source","toolchain","native","machine"],"complete original native adapter preflight")
  active=read(destination/"tools/stack_budget/inspect_stack.py",{"bytes":4962,"sha256":"71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"});put(output/"ACTIVE_INSPECTOR.py",active)
  for row in doc["files"]:
   path=safe(repo,row["path"]);raw=read(path,row);need(before[row["path"]]=={"version":list(version(path.stat())),**pin(raw),"git_blob_sha":git(raw)},"all fixed original inputs and versions unchanged")
  for row in installed:read(Path(row["installed_path"]),row)
  put(output/"COMPLETE_INSTALLED112_BINDING.json",enc({"head":a.head,"files":installed,"all112_complete_body_aliases_verified":True,"active_inspector":{"actual_path":str(destination/"tools/stack_budget/inspect_stack.py"),"retained_complete_body_path":str(output/"ACTIVE_INSPECTOR.py"),**pin(active)},"active_logical_files":113}))
  report.update(status="PASS_SAME_HEAD_FULL112_COMPOSITION_SCOPE_AND_ACTIVE113_NATIVE_BINDINGS",all_dependencies_unchanged=True,dependency_files=58,installed_source_files=110,installed_active_logical_files=113,package=str(destination),source_counts=doc["core_counts"],all14_limits_unchanged=True,aggregate_runtime_call_instructions=51351,physical64_call_instructions=51476,physical64_external_call_instructions=26550,restoration_report=pin(read(parent/"RESTORATION_REPORT.json")),composition_report=pin(read(composition/"COMPOSITION_REPORT.json")),strict_scope_report=pin(read(scope/"REPORT.json")),native_binding_report=pin(read(preflight/"REPORT.json")),original_four_native_stages_ready=True,new_numerical_stages_admitted=False)
  code=0
 except BaseException as e:report.update(status="FAIL_COMPLETE_RETAINED_SAME_HEAD_PREPARATION",error={"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()})
 finally:
  report["elapsed_seconds"]=time.monotonic()-started;raw=enc(report);put(output/"REPORT.json",raw);print(json.dumps({"status":report["status"],"report":pin(raw),"elapsed_seconds":report["elapsed_seconds"],"native_executed":False},sort_keys=True));signal.alarm(0)
 return code
if __name__=="__main__":sys.exit(main())
