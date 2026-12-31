#!/usr/bin/env python3
"""Restore, compose, bind and prepare one fixed final candidate at one Git head."""
import argparse,hashlib,json,os,resource,runpy,signal,stat,subprocess,sys,time,traceback
from pathlib import Path
EXPECTED_INPUTS={"bytes":31063,"sha256":"984cf99d6f405a3eaac851d478e8657dcff3183ea40759f9d66ac776c1c0c1bd"}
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
 def alarm(signum,frame):raise TimeoutError("complete original 180-second preparation budget")
 signal.signal(signal.SIGALRM,alarm);signal.alarm(180)
 repo=a.repo.resolve();output=a.output.absolute();need(not output.exists()and repo not in output.parents and output not in repo.parents,"fresh preparation outside repository");output.mkdir(parents=True,exist_ok=False);started=time.monotonic();code=1
 report={"schema":"heptatorch.external-owner.same-head-preparation-result.v1","status":"RUNNING","head":a.head,"processes":[],"native_executed":False,"fresh65_qualification":None,"machine64_qualification":None,"original3043_qualification":None,"original_production_source_origin_admission":False}
 try:
  need(len(a.head)==40 and all(c in "0123456789abcdef"for c in a.head),"exact head")
  need(subprocess.check_output(["git","--no-replace-objects","-C",str(repo),"rev-parse","HEAD"],timeout=10).decode().strip()==a.head,"actual checkout head")
  self_path=Path(__file__).resolve();self_raw=read(self_path);same_head(repo,a.head,self_path,self_raw)
  ip=self_path.with_name("CI_INPUTS.json");ir=read(ip,EXPECTED_INPUTS);same_head(repo,a.head,ip,ir);doc=parse(ir)
  need(doc["schema"]=="heptatorch.external-owner.same-head-four-stage-preparation-inputs.v1"and doc["files_count"]==len(doc["files"])==99,"complete closed dependency population")
  before={}
  for row in doc["files"]:
   path=safe(repo,row["path"]);raw=read(path,row);same_head(repo,a.head,path,raw);need(row["path"]not in before,"unique dependency");before[row["path"]]={"version":list(version(path.stat())),**pin(raw),"git_blob_sha":git(raw)}
  put(output/"SAME_HEAD_INPUT_BINDINGS.json",enc({"head":a.head,"files":before,"files_count":len(before),"native_executed":False}))
  def launch(name,args):report["processes"].append(run(output,name,[sys.executable,"-I","-S","-B",*map(str,args)],repo,started))
  parent_stage=output/"fixed-parent-preparation"
  launch("original-parent-full112-strict13-and-active113",[repo/doc["parent_preparer"],"--repo",repo,"--head",a.head,"--output",parent_stage])
  pr=parse(read(parent_stage/"REPORT.json"));need(pr["status"]=="PASS_SAME_HEAD_FULL112_COMPOSITION_SCOPE_AND_ACTIVE113_NATIVE_BINDINGS"and pr["all_dependencies_unchanged"]is True and pr["native_executed"]is False,"entire unchanged original parent preparation")
  strict=parse(read(parent_stage/"strict-scope/REPORT.json"));need(strict["status"]=="PASS_EXACT13_ADDITIONS_ALL4470_ABIS_FULL112_INVERSES_AND_SOURCE64"and strict["all_inputs_unchanged"]is True,"complete parent strict13 and all4470 ABI gate")
  restored=output/"complete-frozen-source-and-component"
  launch("whole252-source-native-capsule-reader",[repo/doc["source_reader"],"--capsule",repo/doc["source_capsule"],"--output",restored])
  rr=parse(read(restored/"READBACK_REPORT.json"));need(rr["status"]=="PASS_ALL252_COMPLETE112_INVERSE_AND_ORIGINAL_MACHINE_READER"and rr["logical_files"]==252 and rr["complete112_forward_inverse_equal"]is True and rr["native_tools_executed"]is False,"all252 originals and full112 inverse readback")
  expected_parent=parse(read(repo/doc["parent_complete_inventory"]));need(len(expected_parent["files"])==112,"complete parent112")
  parent=parent_stage/"composition/package";parent_alias=restored/"parent112"
  for row in expected_parent["files"]:need(read(safe(parent,row["path"]),row)==read(safe(parent_alias,row["path"]),row),"whole strict-parent and frozen-parent byte equality")
  pprofile=parse(read(parent/"PROFILE.json"));builder=parent/pprofile["builder"]["path"];read(builder,pprofile["builder"]);M=runpy.run_path(str(builder),run_name="_fixed_original_builder")
  rt="source82/tools/current_runtime/source/runtime.hepta";target="native_f32_graph_external_owner_r46_v1";rb=M["parse_source"](read(parent/rt));ra=M["parse_source"](read(restored/"successor112"/rt))
  need(rb["signatures"]==ra["signatures"]and len(ra["definitions"])==4483 and [n for n in rb["definitions"]if rb["definitions"][n]!=ra["definitions"][n]]==[target],"all4483 inherited ABI and exactly one body edit")
  model=parse(read(repo/doc["semantic_model_bindings"]));names={r["name"]for r in model["all_complete_functions"]};need(len(names)==395,"whole model closure population")
  for label,parsed in (("parent",rb),("candidate",ra)):
   found=set();todo=[target]
   while todo:
    name=todo.pop()
    if name in found:continue
    found.add(name);todo.extend(parsed["calls"][name]-found)
   need(found==names,"complete395 transitive closure")
   for row in model["all_complete_functions"]:need(pin(parsed["definitions"][row["name"]])==row[label],"whole model body "+row["name"])
  derivation_inputs=output/"successor-derivation-inputs";put(derivation_inputs/"BEFORE.hepta",rb["definitions"][target]);put(derivation_inputs/"CANDIDATE.hepta",ra["definitions"][target]);put(derivation_inputs/"COMPLETE_SOURCE_RELATION.json",read(repo/doc["semantic_relation"]))
  derived=output/"actual-successor-source"
  launch("deterministic-full112-successor-derivation",[repo/doc["source_deriver"],"--parent",parent,"--candidate",derivation_inputs,"--expected-parent",repo/doc["parent_complete_inventory"],"--output",derived])
  dr=parse(read(derived/"REPORT.json"));need(dr["status"]=="PASS_COMPLETE112_AND_ORIGINAL_SOURCE_GATE"and dr["all4482_other_runtime_bodies_unchanged"]is True and dr["all108_other_files_unchanged"]is True and dr["native_executed"]is False,"complete actual successor derivation")
  need(dr["physical_all_calls"]==51476 and dr["aggregate_runtime_calls"]==51351 and dr["physical_imported_call_occurrences"]==26552,"all exact distinct call counts")
  expected=parse(read(repo/doc["expected_successor_inventory"]));need(len(expected["files"])==112,"complete successor112")
  dest=repo/doc["installed_package"];dest.mkdir(parents=True,exist_ok=True);installed=[]
  for row in expected["files"]:
   source=safe(derived/"package",row["path"]);raw=read(source,row);need(raw==read(safe(restored/"successor112",row["path"]),row),"all deterministic and frozen successor bytes equal")
   target_path=safe(dest,row["path"]);existed=target_path.exists()
   if existed:need(read(target_path,row)==raw,"tracked candidate body matches whole generated result")
   else:put(target_path,raw)
   need(read(target_path,row)==raw,"all installed source bytes")
   installed.append({"path":row["path"],**pin(raw),"git_blob_sha":git(raw),"already_present":existed,"installed_path":str(target_path),"retained_complete_body_path":str(source)})
  need(read(dest/"PROFILE.json",doc["candidate_profile"])==read(repo/"runtime/current110_external_owner_byte_compare_v1/PROFILE.json",doc["candidate_profile"]),"whole tracked successor profile")
  preflight=output/"native-bindings";launch("four-original-adapters-and-active113",[repo/doc["native_controls"]/"CHECK_NATIVE_BINDINGS.py","--repo",repo,"--head",a.head,"--package",dest,"--output",preflight])
  pf=parse(read(preflight/"REPORT.json"));need(pf["status"]=="PASS_FOUR_COMPLETE_DERIVATIONS_AND_ACTIVE113_SOURCE"and pf["source110_and_all113_inputs_unchanged"]is True and pf["native_dispatched"]is False and pf["allowed_native_stages"]==["source","toolchain","native","machine"],"all strict native adapter gates")
  active=read(dest/"tools/stack_budget/inspect_stack.py",{"bytes":4962,"sha256":"71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"});put(output/"ACTIVE_INSPECTOR.py",active)
  for row in doc["files"]:
   path=safe(repo,row["path"]);raw=read(path,row);need(before[row["path"]]=={"version":list(version(path.stat())),**pin(raw),"git_blob_sha":git(raw)},"all frozen same-head controls and versions unchanged")
  for row in installed:read(Path(row["installed_path"]),row)
  put(output/"COMPLETE_INSTALLED112_BINDING.json",enc({"head":a.head,"files":installed,"active_logical_files":113,"active_inspector":{"actual_path":str(dest/"tools/stack_budget/inspect_stack.py"),"retained_complete_body_path":str(output/"ACTIVE_INSPECTOR.py"),**pin(active)}}))
  put(output/"STRICT13_TO_SUCCESSOR_SOURCE_BRIDGE.json",enc({"parent_strict_scope":pin(read(parent_stage/"strict-scope/REPORT.json")),"whole_parent112_aliases_equal":True,"all4483_ABI_equal":True,"new_definitions":[],"removed_definitions":[],"only_changed_body":"native_f32_graph_external_owner_r46_v1","complete395_model_bodies_equal":True,"semantic_model_execution_repeated":False,"runtime_qualification_inherited":False}))
  report.update(status="PASS_SAME_HEAD_PARENT_STRICT13_SUCCESSOR112_AND_ACTIVE113",all_dependencies_unchanged=True,dependency_files=99,installed_source_files=110,installed_active_logical_files=113,package=str(dest),source_counts=doc["source_counts"],all14_limits_unchanged=True,aggregate_runtime_calls=51351,physical_all_calls=51476,physical_imported_calls=26552,parent_preparation_report=pin(read(parent_stage/"REPORT.json")),complete_source_capsule_report=pin(read(restored/"READBACK_REPORT.json")),successor_source_report=pin(read(derived/"REPORT.json")),native_binding_report=pin(read(preflight/"REPORT.json")),original_four_native_stages_ready=True,new_numerical_stages_admitted=False)
  code=0
 except BaseException as error:report.update(status="FAIL_COMPLETE_RETAINED_SUCCESSOR_PREPARATION",error={"type":type(error).__name__,"message":str(error),"traceback":traceback.format_exc()})
 finally:
  report["elapsed_seconds"]=time.monotonic()-started;raw=enc(report);put(output/"REPORT.json",raw);print(json.dumps({"status":report["status"],"report":pin(raw),"elapsed_seconds":report["elapsed_seconds"],"native_executed":False},sort_keys=True));signal.alarm(0)
 return code
if __name__=="__main__":sys.exit(main())
