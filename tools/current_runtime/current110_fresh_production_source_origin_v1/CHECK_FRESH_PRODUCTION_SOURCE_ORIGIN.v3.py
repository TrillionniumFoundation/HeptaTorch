#!/usr/bin/env python3
"""Independently read a fresh complete production-source origin and its byte inverses."""
import argparse,copy,hashlib,json,os,resource,signal,stat,subprocess,sys,time,traceback,types
from pathlib import Path,PurePosixPath
PROFILE={"bytes":22499,"sha256":"87679e70c5d752d5c08976552c3bf07fd004124e7e99050c2ddccf6da834c240"}
PACKAGE={"bytes":32557,"sha256":"e0ffdafbda5da3dd804b043bad5b7f97bb0f2618f37939d6619ec4f0f90e7747"}
PRODUCER={"bytes":24359,"sha256":"675271bbb39deba6b29f1c6a53f7dcb72c2daac80dad8f0d60c5bce8dc1653a0","git_blob_sha":"c73b87a3bfa303c9cf86a294227dabd57ce56835"}
SCOPE={"bytes":23457,"sha256":"1f01212d2726dff7ac5b3fae6d237a32d2fecb451e92a7abdb7e3ee38c9db745"}
LOCK={"bytes":21583,"sha256":"692579ca23ddca41ac195dbfb662dc328e817b045648d1c3b95c292da14b609c"}
BUILDER={"bytes":18797,"sha256":"e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c"}
COUNTS={"functions":4483,"blocks":44388,"instructions":210013,"units_planned":64}
GROUPS=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
WATCH={}
def require(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def git_id(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def canonical(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def document(b):
 def unique(rows):
  out={}
  for k,v in rows:
   require(k not in out,"repeated field "+k);out[k]=v
  return out
 return json.loads(b,object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in ()).throw(ValueError("nonfinite JSON")))
def version(s):
 return dict(device=s.st_dev,inode=s.st_ino,bytes=s.st_size,mode=s.st_mode,uid=s.st_uid,gid=s.st_gid,nlink=s.st_nlink,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
def whole(path,want=None):
 path=Path(path).absolute();parts=path.parts
 require(path.is_absolute() and str(path)==os.path.normpath(str(path)) and all(n not in (".","..") for n in parts),"absolute normalized physical input")
 parents=[];fd=None
 try:
  current=os.open(path.anchor,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW);parents.append(current)
  for name in parts[1:-1]:current=os.open(name,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=current);parents.append(current)
  fd=os.open(parts[-1],os.O_RDONLY|os.O_NOFOLLOW,dir_fd=current);before=os.fstat(fd)
  require(stat.S_ISREG(before.st_mode),"only regular complete file")
  chunks=[]
  while True:
   b=os.read(fd,262144)
   if not b:break
   chunks.append(b)
  raw=b"".join(chunks);after=os.fstat(fd);at_path=os.stat(parts[-1],dir_fd=current,follow_symlinks=False)
  require(version(before)==version(after)==version(at_path) and len(raw)==before.st_size,"descriptor-bound full EOF and nine-field identity")
 finally:
  if fd is not None:os.close(fd)
  for f in reversed(parents):os.close(f)
 actual=pin(raw)
 if want is not None:
  require(actual=={k:want[k] for k in ("bytes","sha256")},"whole expected bytes "+str(path))
  if "git_blob_sha" in want:require(git_id(raw)==want["git_blob_sha"],"whole Git object")
 row={"path":str(path),**actual,"git_blob_sha":git_id(raw),"entity":version(after)}
 if str(path) in WATCH:require(WATCH[str(path)]==row,"unchanged file throughout independent verification")
 else:WATCH[str(path)]=row
 return raw
def relative(root,name):
 p=PurePosixPath(name);require(isinstance(name,str) and name and not p.is_absolute() and p.as_posix()==name and "\\" not in name and all(x not in ("",".","..") for x in p.parts),"strict relative logical member")
 return root.joinpath(*p.parts)
def put(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
 require(whole(path)==raw,"complete independent output")
def head_bytes(repo,head,path,raw):
 name=path.absolute().relative_to(repo).as_posix()
 actual=subprocess.check_output(["git","--no-replace-objects","-C",str(repo),"cat-file","blob",head+":"+name],timeout=10)
 require(actual==raw,"whole executing control belongs to head")
def load_code(raw,name,path):
 result=types.ModuleType(name);result.__file__=str(path);exec(compile(raw,str(path),"exec"),result.__dict__);return result
def reverse(raw,steps):
 for step in reversed(steps):
  require(pin(raw)==step["after_file"],"complete reverse file endpoint")
  before=step["before_utf8"].encode();after=step["after_utf8"].encode();at=step["offset"]
  require(type(at)is int and at>=0 and raw[at:at+len(after)]==after,"exact full reverse span")
  raw=raw[:at]+before+raw[at+len(after):];require(pin(raw)==step["before_file"],"complete restored preimage")
 return raw
def inspect_index(index,profile,members,observed_pin,scope_pin,inverse_pin,head,run_id,producer,expected_scope,expected_builder,expected_inspector):
 expected_keys={"schema","status","run_id","publication_head","source82","client14","canonical_client14","functions","blocks","instructions","external_calls","unit_count","limits","parent_index","original_index","actual_native","qualification","full_SOURCE_admission","original32_admission","model_gate_authorized","source_derivation","production_builder","production_stack_inspector","candidate_profile","source_origin_observations","composition_scope","created_by"}
 require(set(index)==expected_keys and index["schema"]=="heptatorch.current110.fresh-production-source-origin.v1","exact fresh origin schema; historical indexes are inadmissible")
 require(index["status"]=="FRESH_110_MEMBERS_AND_112_PACKAGE_PROVENANCE" and index["run_id"]==run_id and index["publication_head"]==head,"fresh current origin invocation")
 require(index["candidate_profile"]==PROFILE and index["source_derivation"]==profile["source_derivation"] and index["limits"]==profile["original14_limits"],"current profile, derivation and original14 limits")
 require({k:index[k] for k in ("functions","blocks","instructions","external_calls","unit_count")}==dict(functions=4483,blocks=44388,instructions=210013,external_calls=26550,unit_count=64),"all exact current physical counts")
 require(all(index[k] is None for k in ("parent_index","original_index","actual_native","qualification","full_SOURCE_admission","original32_admission")) and index["model_gate_authorized"] is False,"no old index authority or model/native/SOURCE grant")
 require(index["created_by"]==producer and index["source_origin_observations"]==observed_pin,"whole new producer and current observation record")
 require(index["composition_scope"]==expected_scope and index["production_builder"]==expected_builder and index["production_stack_inspector"]==expected_inspector,"all exact scope fields and actual production builder/stack inspector")
 for group,directory,count in GROUPS:
  expected={r["name"]:r["source"] for r in members if r["group"]==group}
  require(len(expected)==count and index[group]==expected,"complete group with actual current paths "+group)
def negative_index_controls(index,validate):
 cases=[]
 def reject(name,change):
  bad=copy.deepcopy(index);change(bad)
  try:validate(bad)
  except AssertionError as e:cases.append({"name":name,"status":"REJECTED","reason":str(e)})
  else:raise AssertionError("bad source origin accepted "+name)
 reject("historical_index_schema",lambda d:d.update(schema="r54.copy112-complex-compact8.complete110-input.v1"))
 reject("deleted_source_member",lambda d:d["source82"].pop(next(iter(d["source82"]))))
 reject("extra_source_member",lambda d:d["source82"].update(unapproved=dict(next(iter(d["source82"].values())))))
 reject("changed_current_runtime_count",lambda d:d.update(functions=4470))
 reject("stale_support_instance_external_count",lambda d:d.update(external_calls=26562))
 reject("wrong_profile_identity",lambda d:d["candidate_profile"].update(sha256="0"*64))
 reject("changed_observation_identity",lambda d:d["source_origin_observations"].update(sha256="0"*64))
 reject("changed_member_path",lambda d:next(iter(d["source82"].values())).update(path="/wrong-current-source"))
 reject("inherited_parent_index",lambda d:d.update(parent_index={"bytes":42712,"sha256":"b21a7167aac74c5c2f473ce99fd50464606008bbc4a0f2483db628f913086a7c"}))
 reject("invented_full_SOURCE_pass",lambda d:d.update(full_SOURCE_admission={"status":"PASS"}))
 reject("premature_Core_authorization",lambda d:d.update(model_gate_authorized=True))
 reject("changed_original14_limit",lambda d:d["limits"].update(objects=65))
 reject("changed_active_stack_inspector_identity",lambda d:d["production_stack_inspector"].update(sha256="0"*64))
 require(len(cases)==13,"all thirteen independent origin refusal controls")
 return cases

def inspect_production_metadata(production,observed,origin):
 false_fields=("candidate_profile_mutated","SOURCE_executed","native_executed","Torch_executed","Core_models_started","Core_gate_grant_issued","full_pytorch_rewrite_complete")
 null_fields=("original32_admission","full_SOURCE_admission","fresh65_qualification","machine64_qualification","original3043_qualification")
 true_fields=("original_strict_scope_reexecuted","original_twenty_four_scope_refusals_passed")
 for name in false_fields:require(production[name] is False,"producer cannot carry contradictory execution claim "+name)
 for name in null_fields:require(production[name] is None,"producer cannot carry transferred qualification "+name)
 for name in true_fields:require(production[name] is True,"producer successful original scope claim "+name)
 initial=observed["initial_cgroup"];final=production["final_cgroup"]
 require(type(initial) is dict and type(final) is dict and type(initial["path"]) is str and initial["path"].startswith("/") and "\x00" not in initial["path"] and final["path"]==initial["path"],"same actual producer cgroup before and after; reader identity remains independent")
 require(initial["memory_max_bytes"]==final["memory_max_bytes"]==2147483648,"both original producer aggregate memory observations remain2GiB")
 require(production["readiness"]["path"]==str(origin/"FULL_SOURCE_READINESS.json"),"exact readiness output role under this origin")
 return dict(same_producer_cgroup=initial["path"],producer_and_reader_cgroup_equality_required=False,readiness_path=production["readiness"]["path"],false_fields=list(false_fields),null_fields=list(null_fields),true_fields=list(true_fields))

def negative_production_metadata_controls(production,observed,origin):
 rows=[]
 def reject(name,change):
  p=copy.deepcopy(production);o=copy.deepcopy(observed);change(p,o)
  try:inspect_production_metadata(p,o,origin)
  except AssertionError as error:rows.append(dict(name=name,status="REJECTED",reason=str(error)))
  else:raise AssertionError("contradictory producer metadata admitted "+name)
 reject("producer_final_cgroup_path",lambda p,o:p["final_cgroup"].update(path=p["final_cgroup"]["path"]+"-wrong"))
 reject("producer_initial_cgroup_path",lambda p,o:o["initial_cgroup"].update(path=o["initial_cgroup"]["path"]+"-wrong"))
 reject("producer_initial_cgroup_limit",lambda p,o:o["initial_cgroup"].update(memory_max_bytes=2147483649))
 reject("producer_final_cgroup_limit",lambda p,o:p["final_cgroup"].update(memory_max_bytes=2147483649))
 reject("readiness_output_role",lambda p,o:p["readiness"].update(path=str(origin/"WRONG_READINESS.json")))
 for name in ("candidate_profile_mutated","SOURCE_executed","native_executed","Torch_executed","Core_models_started","Core_gate_grant_issued","full_pytorch_rewrite_complete"):reject("contradictory_"+name,lambda p,o,n=name:p.update({n:True}))
 for name in ("original32_admission","full_SOURCE_admission","fresh65_qualification","machine64_qualification","original3043_qualification"):reject("contradictory_"+name,lambda p,o,n=name:p.update({n:dict(status="PASS")}))
 for name in ("original_strict_scope_reexecuted","original_twenty_four_scope_refusals_passed"):reject("contradictory_"+name,lambda p,o,n=name:p.update({n:False}))
 require(len(rows)==19,"all nineteen independent actual-production metadata refusal controls")
 return rows

def main():
 ap=argparse.ArgumentParser();ap.add_argument("--repo",type=Path,required=True);ap.add_argument("--head",required=True);ap.add_argument("--candidate-package",type=Path,required=True);ap.add_argument("--parent-package",type=Path,required=True);ap.add_argument("--expected-package",type=Path,required=True);ap.add_argument("--scope-inputs",type=Path,required=True);ap.add_argument("--scope-checker",type=Path,required=True);ap.add_argument("--origin-root",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
 signal.signal(signal.SIGALRM,lambda *x:(_ for _ in ()).throw(TimeoutError("independent origin reader wall120")));signal.alarm(120)
 started=time.monotonic_ns();out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
 repo=a.repo.absolute();candidate=a.candidate_package.absolute();parent=a.parent_package.absolute();origin=a.origin_root.absolute()
 report={"schema":"heptatorch.fresh-production-source-origin.independent-result.v1","status":"RUNNING","head":a.head,"SOURCE_executed":False,"Core_gate_grant_issued":False,"original32_admission":None,"full_SOURCE_admission":None,"native_executed":False,"full_native_SSA_CFG_gate_executed":False,"full_pytorch_rewrite_complete":False};code=1
 try:
  actual_head=subprocess.check_output(["git","--no-replace-objects","-C",str(repo),"rev-parse","HEAD"],timeout=10).decode().strip();require(actual_head==a.head,"same explicit publication head")
  self_path=Path(__file__).absolute();self_raw=whole(self_path);head_bytes(repo,a.head,self_path,self_raw)
  cg=[s.split(":",2)[2] for s in Path("/proc/self/cgroup").read_text().splitlines() if s.startswith("0::")];require(len(cg)==1,"one cgroup2 path")
  croot=Path("/sys/fs/cgroup")/cg[0].lstrip("/");require((croot/"memory.max").read_text().strip()=="2147483648","actual independent2GiB aggregate cgroup")
  package_raw=whole(a.expected_package,PACKAGE);head_bytes(repo,a.head,a.expected_package,package_raw);expected=document(package_raw)
  profile_raw=whole(candidate/"PROFILE.json",PROFILE);profile=document(profile_raw);require(profile["source_origin_index"] is None and profile["source_counts"]==COUNTS,"unchanged original candidate profile")
  lock_path=a.scope_inputs/"STRICT_SCOPE_INPUTS.json";lock_raw=whole(lock_path,LOCK);head_bytes(repo,a.head,lock_path,lock_raw);lock=document(lock_raw)
  scope_code=whole(a.scope_checker,SCOPE);head_bytes(repo,a.head,a.scope_checker,scope_code);Scope=load_code(scope_code,"_independent_original_strict_scope",a.scope_checker)
  binding_raw=whole(origin/"PRODUCTION_ORIGIN_BINDING.json");binding=document(binding_raw)
  require(binding["schema"]=="heptatorch.current110.fresh-production-origin-binding.v1" and binding["head"]==a.head and binding["candidate_package"]==str(candidate) and binding["parent_package"]==str(parent),"new binding and complete current package locations")
  require(binding["unchanged_candidate_profile"]==dict(path=str(candidate/"PROFILE.json"),**PROFILE) and binding["no_old_index_identity_reused"] is True and binding["original_candidate_profile_unchanged"] is True and binding["full_SOURCE_admission"] is None and binding["original32_admission"] is None and binding["Core_gate_grant_issued"] is False,"no source/native/Core authority transferred")
  for key,name in (("original_index","ORIGIN_SOURCE_INDEX.json"),("source_index","SOURCE_INDEX.json"),("derived_production_profile","DERIVED_PRODUCTION_PROFILE.json"),("member_path_map","MEMBER_PATH_MAP.json"),("complete_profile_inverse","COMPLETE_PROFILE_ORIGIN_INVERSE.json"),("complete_origin_observations","COMPLETE_ORIGIN_OBSERVATIONS.json"),("original_complete_scope_process","SCOPE_PROCESS.json")):
   require(binding[key]["path"]==str(origin/name),"exact create-only output role "+key)
  index_raw=whole(origin/"ORIGIN_SOURCE_INDEX.json",binding["original_index"]);require(whole(origin/"SOURCE_INDEX.json",binding["source_index"])==index_raw,"two exact independent origin/source files")
  index=document(index_raw);observed_raw=whole(origin/"COMPLETE_ORIGIN_OBSERVATIONS.json",binding["complete_origin_observations"]);observed=document(observed_raw)

  require(observed["schema"]=="heptatorch.fresh-production-source-origin.complete-observations.v1" and observed["run_id"]==binding["run_id"] and observed["head"]==a.head and observed["candidate_profile"]==PROFILE and observed["expected112"]==PACKAGE and observed["scope_controller"]==SCOPE and observed["strict_scope_lock"]==LOCK,"entire expected complete observations")
  require(observed["SOURCE_executed"] is False and observed["Core_gate_grant_issued"] is False and observed["all_source_member_entities_reobserved"] is True,"observations grant no SOURCE/Core authority")
  source_members=observed["source_members"];require(len(source_members)==110 and len({r["logical_path"] for r in source_members})==110 and len({(r["group"],r["name"]) for r in source_members})==110,"entire unique current110 observations")
  expected_members={r["path"]:r for r in expected["files"]};require(len(expected_members)==112 and set(expected_members)==set(profile["files"])|{"PROFILE.json",profile["builder"]["path"]},"all112 package roles")
  actual={}
  for name,want in expected_members.items():actual[name]=whole(relative(candidate,name),want)
  active_inspector_path=relative(candidate,profile["stack_inspector"]["path"]);active_inspector_raw=whole(active_inspector_path,profile["stack_inspector"])
  require(active_inspector_raw==actual["source82/"+profile["stack_inspector"]["path"]],"entire active113 inspector equals the source82 original")
  expected_inspector=dict(path=str(active_inspector_path),**pin(active_inspector_raw))
  require(observed["active_stack_inspector"]==WATCH[str(active_inspector_path)] and observed["complete_active_logical_files"]==113 and binding["active_stack_inspector"]==expected_inspector,"complete actual113 inspector bytes and nine-field identity")
  require(len(observed["complete112_members"])==112 and {r["logical_path"] for r in observed["complete112_members"]}==set(actual),"full112 actual observations")
  for r in observed["complete112_members"]:
   observed_now=WATCH[str(relative(candidate,r["logical_path"]))]
   require({k:v for k,v in r.items() if k!="logical_path"}==observed_now,"exact same112 source bytes and nine-field entities")
  for g,d,count in GROUPS:
   found=set()
   for here,dirs,files in os.walk(candidate/d,followlinks=False):
    for n in dirs:require(not (Path(here)/n).is_symlink(),"no current source symlink directory")
    for n in files:found.add((Path(here)/n).relative_to(candidate).as_posix())
   require(len(found)==count and found=={n for n in profile["files"] if n.startswith(d+"/")},"full closed current source root "+d)
  for r in source_members:
   group=[x for x in GROUPS if x[0]==r["group"]];require(len(group)==1 and r["logical_path"]==group[0][1]+"/"+r["name"],"exact group member locator")
   path=relative(candidate,r["logical_path"]);require(r["source"]==dict(path=str(path),**pin(actual[r["logical_path"]])) and r["entity"]==WATCH[str(path)]["entity"] and r["git_blob_sha"]==git_id(actual[r["logical_path"]]),"entire actual member identity")
  producer_path=Path(index["created_by"]["path"]);producer_raw=whole(producer_path,PRODUCER);head_bytes(repo,a.head,producer_path,producer_raw)
  producer=dict(path=str(producer_path),**PRODUCER)
  scope_path=origin/"strict-scope"/"REPORT.json";scope_raw=whole(scope_path,observed["strict_scope_report"]);scope=document(scope_raw)
  inverse_path=origin/"strict-scope"/"COMPLETE_SOURCE_INVERSES.json";inverse_raw=whole(inverse_path,observed["strict_scope_inverse"]);inverses=document(inverse_raw)
  scope_row=dict(path=str(scope_path),**pin(scope_raw));inverse_row=dict(path=str(inverse_path),**pin(inverse_raw))
  require(observed["strict_scope_report"]==scope_row and observed["strict_scope_inverse"]==inverse_row,"exact scope output roles")
  expected_scope={"controller":SCOPE,"lock":LOCK,"report":scope_row,"complete_inverses":inverse_row,"all4470_original_ABIs_retained":True,"sole_frozen_internal_renaming":lock["sole_frozen_internal_SSA_and_entry_renaming"],"new_functions":lock["exact_added_function_names"],"changed_original_functions":lock["exact_changed_original_function_names"],"shared_helper_qualification_domain":lock["qualified_domains"]}
  expected_builder=dict(path=str(candidate/profile["builder"]["path"]),**BUILDER)
  validator=lambda value:inspect_index(value,profile,source_members,binding["complete_origin_observations"],scope_row,inverse_row,a.head,binding["run_id"],producer,expected_scope,expected_builder,expected_inspector)
  validator(index);origin_rejections=negative_index_controls(index,validator)
  require(scope["status"]=="PASS_EXACT13_ADDITIONS_ALL4470_ABIS_FULL112_INVERSES_AND_SOURCE64" and scope["head"]==a.head and scope["candidate_profile"]==PROFILE and scope["all_inputs_unchanged"] is True and scope["actual_complete_source_gate_executed"] is True,"complete original strict report")
  process_raw=whole(origin/"SCOPE_PROCESS.json",binding["original_complete_scope_process"]);process=document(process_raw)
  require(process["exit_code"]==0 and process["stdout_EOF"] is True and process["stderr_EOF"] is True and process["failure"] is None and process["original_scope_limits"]==dict(cpu_seconds=120,wall_seconds=180,address_space_bytes=2147483648),"complete actual original process record and budgets")

  expected_argv=[sys.executable,"-I","-S","-B",str(a.scope_checker),"--repo",str(repo),"--head",a.head,"--inputs",str(a.scope_inputs),"--parent-package",str(parent),"--candidate-package",str(candidate),"--candidate-profile-bytes",str(PROFILE["bytes"]),"--candidate-profile-sha256",PROFILE["sha256"],"--output",str(origin/"strict-scope")]
  require(process["argv"]==expected_argv and process["cwd"]==str(repo) and type(process["pid"]) is int and process["pid"]>0 and process["process_group"]==process["pid"],"exact observed process argv and identities")
  stdout=whole(origin/"scope.stdout",process["stdout"]);require(whole(origin/"scope.stderr",process["stderr"])==b"","complete successful original stderr EOF")
  terminal=[document(x) for x in stdout.splitlines() if x.strip()];require(len(terminal)==1 and terminal[0]["status"]==scope["status"] and terminal[0]["report"]==pin(scope_raw),"exact terminal/report binding")
  for r in scope["complete_inputs"]:
   whole(Path(r["path"]),r);require(WATCH[r["path"]]["entity"]==r["version"],"all original parent/candidate/control bytes and actual entities remain fixed")
  require(inverses["schema"]=="heptatorch.final-composition.complete-source-inverse-bindings.v1" and inverses["all_full_byte_inverses_checked"] is True,"complete original inverse document")
  rows=inverses["complete112_file_bindings"];require(len(rows)==112 and {r["path"] for r in rows}==set(actual),"all112 complete parent/current inverse roles")
  for r in rows:
   before=whole(relative(parent,r["path"]),r["parent"]);after=actual[r["path"]]
   require(pin(after)==r["candidate"] and (before==after)==r["unchanged"],"complete original/current112 relation")
  runtime_path="source82/tools/current_runtime/source/runtime.hepta"
  parent_raw=whole(parent/runtime_path,lock["parent_runtime"]);current_raw=actual[runtime_path]
  require(reverse(current_raw,inverses["parent_to_final_runtime_steps"])==parent_raw,"entire final runtime reverse to exact parent")
  original_raw=reverse(parent_raw,inverses["canonical_to_parent_steps"]);require(pin(original_raw)==lock["original_runtime"]==inverses["canonical_runtime"],"entire original4470 runtime reconstructed")
  require(pin(current_raw)==inverses["final_runtime"] and pin(parent_raw)==inverses["parent_runtime"],"all original runtime endpoint hashes")
  original_defs=Scope.functions(original_raw);current_defs=Scope.functions(current_raw)
  changed={}
  for name,row in lock["exact_changed_original_functions"].items():
   before=original_defs[name];after=current_defs[name]
   require(pin(before)=={k:row["before"][k] for k in ("bytes","sha256")} and pin(after)=={k:row["after"][k] for k in ("bytes","sha256")},"every complete fixed changed original body")
   changed[name]=(before,after)
  added={}
  for name,row in lock["exact_added_functions"].items():
   require(pin(current_defs[name])=={k:row[k] for k in ("bytes","sha256")} and git_id(current_defs[name])==row["git_blob_sha"],"every complete fixed new function")
   added[name]=current_defs[name]
  actual_scope=Scope.strict_scope(original_defs,current_defs,lock,changed,added)
  require(actual_scope==scope["source_scope"],"independently replayed exact thirteen additions and eleven replacements; all4470 ABIs")
  old_rejections=Scope.negative_controls(original_defs,current_defs,lock,changed,added);require(len(old_rejections)==24 and all(r["status"]=="REJECTED" for r in old_rejections),"all24 original strict scope refusal controls re-executed")
  expected_units={"source82/tools/current_runtime/source/units/scan3920v1_"+n+".hepta" for n in ("00","24","25","28")}
  require(set(inverses["changed_unit_steps"])==expected_units,"exact four complete changed unit inverses")
  for name,steps in inverses["changed_unit_steps"].items():require(reverse(actual[name],steps)==whole(parent/name),"entire current unit reverse")
  require(reverse(actual[profile["source_manifest"]],inverses["whole_manifest_steps"])==whole(parent/profile["source_manifest"]),"entire manifest reverse")
  require(reverse(profile_raw,inverses["whole_profile_steps"])==whole(parent/"PROFILE.json",lock["parent_profile"]),"entire parent-profile reverse")

  production_raw=whole(origin/"REPORT.json");production=document(production_raw)
  production_metadata=inspect_production_metadata(production,observed,origin)
  production_metadata_rejections=negative_production_metadata_controls(production,observed,origin)
  require(production["status"]=="PASS_FRESH_110_SOURCE_ORIGIN_AND_COMPLETE113_ACTIVE_PROVENANCE" and production["head"]==a.head and production["run_id"]==binding["run_id"] and production["source_counts"]==COUNTS and production["external_calls"]==26550 and production["unit_function_instances"]==4513,"actual complete producer success and populations")
  require(production["all113_active_inputs_unchanged"] is True and production["active_logical_files"]==113 and production["active_stack_inspector"]==expected_inspector and production["all110_sources_and112_package_inputs_unchanged"] is True and production["all_original14_limits_unchanged"] is True and production["old_index_identity_reused"] is False and production["SOURCE_executed"] is False and production["Core_gate_grant_issued"] is False and production["original32_admission"] is None and production["full_SOURCE_admission"] is None,"original producer final readback and no authority transfer")
  require(0<=production["total_CPU_seconds"]<=180 and 0<=production["elapsed_ns"]<420000000000 and production["final_cgroup"]["memory_max_bytes"]==2147483648,"actual producer resource bounds")
  for r in production["complete_observed_files"]:
   whole(Path(r["path"]),r);require(WATCH[r["path"]]["entity"]==r["entity"],"all producer inputs/outputs remain the same physical entities")
  require(production["origin_index"]==binding["original_index"] and production["source_index"]==binding["source_index"] and production["derived_profile"]==binding["derived_production_profile"] and production["member_path_map"]==binding["member_path_map"] and production["profile_inverse"]==binding["complete_profile_inverse"] and production["observations"]==binding["complete_origin_observations"] and production["binding"]==dict(path=str(origin/"PRODUCTION_ORIGIN_BINDING.json"),**pin(binding_raw)),"every producer result points to the exact observed artifact")
  derived_raw=whole(origin/"DERIVED_PRODUCTION_PROFILE.json",binding["derived_production_profile"]);derived=document(derived_raw)
  expected_profile=copy.deepcopy(profile);expected_profile["source_origin_index"]=pin(index_raw)
  require(derived==expected_profile and canonical(derived)==derived_raw,"exact new source-origin field with all other profile fields unchanged")
  profile_inverse_raw=whole(origin/"COMPLETE_PROFILE_ORIGIN_INVERSE.json",binding["complete_profile_inverse"]);profile_inverse=document(profile_inverse_raw)
  require(profile_inverse["schema"]=="heptatorch.fresh-production-source-origin.profile-field-inverse.v1" and profile_inverse["only_changed_field"]=="source_origin_index" and profile_inverse["before_value"] is None and profile_inverse["after_value"]==pin(index_raw) and profile_inverse["complete_inverse_equal"] is True and profile_inverse["candidate_file_modified"] is False,"full profile inverse claim matches exact scope")
  require(profile_inverse["before"]["whole_utf8"].encode()==profile_raw and profile_inverse["after"]["whole_utf8"].encode()==derived_raw,"both complete original and derived profile bodies")
  reverted=copy.deepcopy(derived);reverted["source_origin_index"]=None;require(canonical(reverted)==profile_raw,"independent entire profile byte inverse")
  mapping_raw=whole(origin/"MEMBER_PATH_MAP.json",binding["member_path_map"]);mapping=document(mapping_raw)
  wanted_mapping={"schema":"heptatorch.current110.ci-source110-logical-path-map.v1","original_source_index":pin(index_raw),"canonical_profile":pin(derived_raw),"members":[{"group":r["group"],"name":r["name"],"before":r["source"],"after":r["source"],"whole_bytes_equal":True} for r in source_members],"full_SOURCE_admission":None}
  require(mapping==wanted_mapping,"exact complete110 origin/profile/path-map bijection")
  builder_raw=actual[profile["builder"]["path"]];require(pin(builder_raw)==BUILDER,"whole production builder")
  B=load_code(builder_raw,"_independent_fixed_production_builder",candidate/profile["builder"]["path"]);require(B.LIMITS==lock["original14_limits"]==index["limits"],"all14 original limits independently checked")
  root=candidate/"source82/tools/current_runtime/source";manifest=document(actual[profile["source_manifest"]]);read_names=[]
  def bound(path,digest):
   name=Path(path).relative_to(candidate).as_posix();raw=actual[name];require(pin(raw)["sha256"]==digest,"independent complete source binding");read_names.append(name);return raw
  runtime,units,summary=B.check_sources(manifest,root,bound)
  require(runtime==current_raw and len(units)==64 and len(read_names)==65 and {k:summary[k] for k in COUNTS}==COUNTS and summary["complete_core_bodies_matched"]==4483,"complete runtime and every64 actual physical partition")
  unit_rows=[];external=0;instances=0
  for entry,raw,parsed in units:
   count=sum(sum(n.decode() in parsed["imports"] for n in B.CALL.findall(body)) for body in parsed["definitions"].values());external+=count;instances+=parsed["functions"]
   unit_rows.append({"name":entry["name"],**pin(raw),"functions":parsed["functions"],"signatures":len(parsed["signatures"]),"blocks":parsed["blocks"],"instructions":parsed["instructions"],"external_call_instructions":count})
  require(external==26550 and instances==4513 and unit_rows==scope["complete_units"],"whole actual64 per-unit records,4513 instances and26550 external instructions")
  readiness= document(whole(origin/"FULL_SOURCE_READINESS.json",production["readiness"]))
  require(readiness["SOURCE_executed"] is False and readiness["Core_gate_grant_issued"] is False and readiness["original32_admission"] is None and readiness["full_SOURCE_admission"] is None and readiness["original_SOURCE_resources"]==dict(inner_seconds=180,outer_seconds=420,memory_max_bytes=2147483648) and len(readiness["pending_before_any_Core_gate_authorization"])==6,"full SOURCE and one-time actual gate remain separate pending obligations")
  for r in list(WATCH.values()):whole(Path(r["path"]),r)
  own=resource.getrusage(resource.RUSAGE_SELF);child=resource.getrusage(resource.RUSAGE_CHILDREN);elapsed=time.monotonic_ns()-started
  require(own.ru_utime+own.ru_stime+child.ru_utime+child.ru_stime<=90 and elapsed<120000000000,"independent reader actual CPU90/wall120 bounds")
  report.update(status="PASS_INDEPENDENT_COMPLETE_FRESH_ORIGIN_AND113_ACTIVE_INPUTS",origin_index=pin(index_raw),derived_profile=pin(derived_raw),original_candidate_profile=PROFILE,complete112_members=112,complete113_active_members=113,active_stack_inspector=expected_inspector,closed_source_members=110,source_summary=summary,external_calls=external,unit_function_instances=instances,scope_replay=actual_scope,original_scope_rejections=old_rejections,origin_rejections=origin_rejections,production_metadata=production_metadata,production_metadata_rejections=production_metadata_rejections,all64_complete_unit_records=unit_rows,all112_inverse_relations_reverified=True,all4470_ABIs_and_exact13_additions_reverified=True,whole_candidate_profile_unchanged=True,complete_profile_field_inverse=True,all_original14_limits_unchanged=True,all_physical_nine_field_readbacks_equal=True,actual_cgroup={"path":cg[0],"memory_max_bytes":2147483648})
  code=0
 except BaseException as e:report.update(status="FAIL_INDEPENDENT_FRESH_SOURCE_ORIGIN",error={"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()})
 finally:
  report["elapsed_ns"]=time.monotonic_ns()-started;report["complete_observed_files"]=list(WATCH.values());raw=canonical(report);put(out/"REPORT.json",raw);signal.alarm(0)
  print(json.dumps({"status":report["status"],"report":pin(raw),"SOURCE_executed":False,"full_SOURCE_admission":None},sort_keys=True))
 return code
if __name__=="__main__":raise SystemExit(main())
