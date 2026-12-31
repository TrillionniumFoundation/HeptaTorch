#!/usr/bin/env python3
"""Create a fresh source origin after the original complete composition check.

The candidate PROFILE and all candidate source members remain read-only.
This creates provenance, not full SOURCE, original32, native, or PyTorch admission.
"""
import argparse, copy, hashlib, json, os, resource, signal, stat, subprocess, sys, time, traceback, types, uuid
from pathlib import Path, PurePosixPath
EXPECTED_PROFILE={"bytes":22499,"sha256":"87679e70c5d752d5c08976552c3bf07fd004124e7e99050c2ddccf6da834c240"}
EXPECTED_PACKAGE={"bytes":32557,"sha256":"e0ffdafbda5da3dd804b043bad5b7f97bb0f2618f37939d6619ec4f0f90e7747"}
EXPECTED_SCOPE={"bytes":23457,"sha256":"1f01212d2726dff7ac5b3fae6d237a32d2fecb451e92a7abdb7e3ee38c9db745"}
EXPECTED_LOCK={"bytes":21583,"sha256":"692579ca23ddca41ac195dbfb662dc328e817b045648d1c3b95c292da14b609c"}
EXPECTED_BUILDER={"bytes":18797,"sha256":"e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c"}
COUNTS={"functions":4483,"blocks":44388,"instructions":210013,"units_planned":64}
GROUPS=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
WATCH={}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def git_id(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def parse(raw):
 def unique(pairs):
  out={}
  for k,v in pairs:need(k not in out,"duplicate JSON key "+k);out[k]=v
  return out
 return json.loads(raw,object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in ()).throw(ValueError("nonfinite JSON")))
def entity(s):
 return {"device":s.st_dev,"inode":s.st_ino,"bytes":s.st_size,"mode":s.st_mode,"uid":s.st_uid,"gid":s.st_gid,"nlink":s.st_nlink,"mtime_ns":s.st_mtime_ns,"ctime_ns":s.st_ctime_ns}
def absolute(path):
 p=Path(path).absolute();need(str(p)==os.path.normpath(str(p)),"normalized absolute path")
 current=Path(p.anchor)
 for part in p.parts[1:]:
  current/=part
  s=current.lstat();need(not stat.S_ISLNK(s.st_mode),"no symlink in input path "+str(current))
 return p
def safe(root,name):
 p=PurePosixPath(name);need(isinstance(name,str) and name and not p.is_absolute() and str(p)==name and "\\" not in name and all(x not in (".","..","") for x in p.parts),"closed normalized member")
 return absolute(root.joinpath(*p.parts))
def read(path,want=None):
 path=absolute(path);fd=os.open(str(path),os.O_RDONLY|os.O_NOFOLLOW)
 try:
  first=os.fstat(fd);need(stat.S_ISREG(first.st_mode),"regular complete input")
  with os.fdopen(fd,"rb",closefd=False) as f:raw=f.read();need(f.read(1)==b"","complete input EOF")
  last=os.fstat(fd);at_path=path.lstat()
 finally:os.close(fd)
 need(entity(first)==entity(last)==entity(at_path) and len(raw)==first.st_size,"all nine fields and complete bytes stable "+str(path))
 observed=pin(raw)
 if want is not None:
  need(observed=={k:want[k] for k in ("bytes","sha256")},"whole pinned input "+str(path))
  if "git_blob_sha" in want:need(git_id(raw)==want["git_blob_sha"],"complete Git input "+str(path))
 row={"path":str(path),**observed,"git_blob_sha":git_id(raw),"entity":entity(last)}
 if str(path) in WATCH:need(WATCH[str(path)]==row,"same actual source entity and bytes throughout")
 else:WATCH[str(path)]=row
 return raw
def put(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
 need(read(path)==raw,"whole create-only output")
 return {"path":str(path),**pin(raw)}
def same_head(repo,head,path,raw):
 relative=path.relative_to(repo).as_posix()
 actual=subprocess.check_output(["git","--no-replace-objects","-C",str(repo),"cat-file","blob",head+":"+relative],timeout=10)
 need(actual==raw,"entire control belongs to explicit publication head "+relative)
def closed_members(package,profile):
 expected=set(profile["files"]);found=set()
 for _,directory,count in GROUPS:
  root=safe(package,directory);rows=[]
  for parent,dirs,files in os.walk(root,followlinks=False):
   for name in dirs:need(not (Path(parent)/name).is_symlink(),"no symlink directory in closed source roots")
   for name in files:
    p=Path(parent)/name;need(p.is_file() and not p.is_symlink(),"ordinary closed source file")
    rows.append(p.relative_to(package).as_posix())
  need(len(rows)==count and set(rows)=={n for n in expected if n.startswith(directory+"/")},"exact closed source member population "+directory)
  found.update(rows)
 need(found==expected and len(found)==110,"complete three-root 110-member bijection")
def module(raw,name,path):
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),"exec"),m.__dict__);return m
def run_original_scope(a,out):
 argv=[sys.executable,"-I","-S","-B",str(a.scope_checker),"--repo",str(a.repo),"--head",a.head,"--inputs",str(a.scope_inputs),"--parent-package",str(a.parent_package),"--candidate-package",str(a.candidate_package),"--candidate-profile-bytes",str(EXPECTED_PROFILE["bytes"]),"--candidate-profile-sha256",EXPECTED_PROFILE["sha256"],"--output",str(out/"strict-scope")]
 started=time.monotonic_ns();p=None;stdout=stderr=b"";failure=None
 try:
  p=subprocess.Popen(argv,cwd=a.repo,env=dict(os.environ,PYTHONHASHSEED="0"),stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
  stdout,stderr=p.communicate(timeout=190)
 except BaseException as e:
  failure={"type":type(e).__name__,"message":str(e)}
  if p is not None and p.poll() is None:
   os.killpg(p.pid,signal.SIGKILL);stdout,stderr=p.communicate()
 finally:
  record={"schema":"heptatorch.fresh-source-origin.original-scope-process.v1","argv":argv,"cwd":str(a.repo),"pid":p.pid if p else None,"process_group":p.pid if p else None,"exit_code":p.returncode if p else None,"stdout_EOF":p is not None,"stderr_EOF":p is not None,"elapsed_ns":time.monotonic_ns()-started,"failure":failure,"original_scope_limits":{"cpu_seconds":120,"wall_seconds":180,"address_space_bytes":2147483648},"no_compiler_or_runtime_or_Torch":True}
  record["stdout"]=put(out/"scope.stdout",stdout);record["stderr"]=put(out/"scope.stderr",stderr)
  record_row=put(out/"SCOPE_PROCESS.json",enc(record))
 if failure is not None:raise RuntimeError("original complete scope process failed: "+str(failure))
 need(p.returncode==0 and stderr==b"","original complete source scope exit0 with both EOF")
 try:os.killpg(p.pid,0)
 except ProcessLookupError:pass
 else:raise AssertionError("original scope descendant process group remains")
 return record_row,record

def cgroup():
 rows=Path("/proc/self/cgroup").read_text().splitlines();v=[r.split(":",2)[2] for r in rows if r.startswith("0::")]
 need(len(v)==1,"one actual cgroup v2 identity");root=Path("/sys/fs/cgroup")/v[0].lstrip("/")
 maximum=(root/"memory.max").read_text().strip()
 need(maximum=="2147483648","fresh origin worker requires actual aggregate 2 GiB cgroup")
 return {"path":v[0],"memory_max_bytes":int(maximum),"memory_current_bytes":int((root/"memory.current").read_text()),"memory_events":(root/"memory.events").read_text()}
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--repo",type=Path,required=True);ap.add_argument("--head",required=True);ap.add_argument("--candidate-package",type=Path,required=True);ap.add_argument("--parent-package",type=Path,required=True);ap.add_argument("--expected-package",type=Path,required=True);ap.add_argument("--scope-inputs",type=Path,required=True);ap.add_argument("--scope-checker",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_CPU,(180,180));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
 def deadline(*args):raise TimeoutError("fresh origin total outer 420-second deadline")
 signal.signal(signal.SIGALRM,deadline);signal.alarm(420)
 started=time.monotonic_ns();run_id=str(uuid.uuid4())
 a.repo=absolute(a.repo);a.candidate_package=absolute(a.candidate_package);a.parent_package=absolute(a.parent_package);a.scope_inputs=absolute(a.scope_inputs);a.scope_checker=absolute(a.scope_checker);a.expected_package=absolute(a.expected_package)
 out=a.output.absolute();absolute(out.parent);out.mkdir(exist_ok=False)
 report={"schema":"heptatorch.fresh-production-source-origin.result.v1","status":"RUNNING","run_id":run_id,"head":a.head,"candidate_profile_mutated":False,"SOURCE_executed":False,"original32_admission":None,"full_SOURCE_admission":None,"native_executed":False,"Torch_executed":False,"Core_models_started":False,"Core_gate_grant_issued":False,"fresh65_qualification":None,"machine64_qualification":None,"original3043_qualification":None,"full_pytorch_rewrite_complete":False}
 code=1
 try:
  need(len(a.head)==40 and all(c in "0123456789abcdef" for c in a.head),"exact publication head")
  actual_head=subprocess.check_output(["git","--no-replace-objects","-C",str(a.repo),"rev-parse","HEAD"],timeout=10).decode().strip();need(actual_head==a.head,"checked-out immutable head")
  self_path=absolute(__file__);self_raw=read(self_path);same_head(a.repo,a.head,self_path,self_raw)
  scope_raw=read(a.scope_checker,EXPECTED_SCOPE);same_head(a.repo,a.head,a.scope_checker,scope_raw)
  lock_path=safe(a.scope_inputs,"STRICT_SCOPE_INPUTS.json");lock_raw=read(lock_path,EXPECTED_LOCK);same_head(a.repo,a.head,lock_path,lock_raw);lock=parse(lock_raw)
  package_raw=read(a.expected_package,EXPECTED_PACKAGE);same_head(a.repo,a.head,a.expected_package,package_raw);expected=parse(package_raw)
  profile_raw=read(a.candidate_package/"PROFILE.json",EXPECTED_PROFILE);profile=parse(profile_raw)
  need(enc(profile)==profile_raw and profile["source_origin_index"] is None,"entire exact candidate profile retains its original null origin")
  need(profile["source_counts"]==COUNTS and profile["runtime_qualified"] is False and profile["full_pytorch_rewrite_complete"] is False and profile["expected_native_sha256"] is None,"all candidate counts and no transferred qualification")
  need(profile["builder"]==dict(path="tools/current_runtime/build.py",**EXPECTED_BUILDER),"exact production builder including current Owner pin")
  need(len(profile["files"])==110 and expected["logical_file_count"]==len(expected["files"])==112,"all original110 and complete112 package roles")
  initial_cgroup=cgroup();process_row,process=run_original_scope(a,out)
  scope_path=out/"strict-scope"/"REPORT.json";scope_raw_result=read(scope_path);scope=parse(scope_raw_result)
  need(scope["status"]=="PASS_EXACT13_ADDITIONS_ALL4470_ABIS_FULL112_INVERSES_AND_SOURCE64" and scope["head"]==a.head and scope["actual_complete_source_gate_executed"] is True,"complete original strict source check really passed")
  need(scope["candidate_profile"]==EXPECTED_PROFILE and scope["source_counts"]==COUNTS and scope["all_inputs_unchanged"] is True,"same candidate bound to actual strict scope")
  need(scope["source_scope"]["new_function_count"]==13 and scope["source_scope"]["changed_original_functions"]==lock["exact_changed_original_function_names"] and scope["source_scope"]["complete_original_ABIs"]==4470 and scope["source_scope"]["complete_unchanged_declaration_lines"]==4469,"all thirteen additions, eleven changes, 4470 ABIs and sole exact internal renaming")
  need(len(scope["binding_negative_controls"])==24 and all(r["status"]=="REJECTED" for r in scope["binding_negative_controls"]),"all original twenty-four scope/limit refusal controls")
  need(scope["all64_external_call_instructions"]==26550 and scope["owners_external_call_instructions"]==58 and len(scope["complete_units"])==64 and sum(r["functions"] for r in scope["complete_units"])==4513,"complete current64 unit/Owner/external call populations")
  need(scope["native_executed"] is False and scope["fresh65_qualification"] is None and scope["machine64_qualification"] is None and scope["original3043_qualification"] is None,"strict source result carries no native qualification")
  inverse_path=out/"strict-scope"/"COMPLETE_SOURCE_INVERSES.json";inverse_raw=read(inverse_path,scope["complete_inverse"]);inverse=parse(inverse_raw)
  need(inverse["all_full_byte_inverses_checked"] is True and len(inverse["complete112_file_bindings"])==112,"all original complete112 inverse bindings")
  stdout=read(out/"scope.stdout",process["stdout"]);printed=[parse(line) for line in stdout.splitlines() if line.strip()]
  need(len(printed)==1 and printed[0]["status"]==scope["status"] and printed[0]["report"]==pin(scope_raw_result),"actual complete child terminal matches retained full report")
  old_inputs=scope["complete_inputs"];need(len({r["path"] for r in old_inputs})==len(old_inputs),"unique complete strict input records")
  for r in old_inputs:
   read(Path(r["path"]),r);need(WATCH[r["path"]]["entity"]==r["version"],"same nine-field original strict input entity")
  closed_members(a.candidate_package,profile)
  raw_members={};expected_by={r["path"]:r for r in expected["files"]};need(len(expected_by)==112,"unique complete expected package names")
  need(set(expected_by)==set(profile["files"])|{"PROFILE.json",profile["builder"]["path"]},"exact112 role names")
  for name,want in expected_by.items():raw_members[name]=read(safe(a.candidate_package,name),want)
  need(raw_members["PROFILE.json"]==profile_raw and all(pin(raw_members[n])==p for n,p in profile["files"].items()),"all candidate bytes against independent profile and112 manifest")
  active_inspector_path=safe(a.candidate_package,profile["stack_inspector"]["path"]);active_inspector_raw=read(active_inspector_path,profile["stack_inspector"])
  need(active_inspector_raw==raw_members["source82/"+profile["stack_inspector"]["path"]],"entire active113 stack inspector equals the independently fixed source82 original")
  B=module(raw_members[profile["builder"]["path"]],"_fresh_origin_fixed_builder",a.candidate_package/profile["builder"]["path"])
  need(B.LIMITS==lock["original14_limits"]==profile["original14_limits"],"all fourteen original compiler limits unchanged")
  source_root=safe(a.candidate_package,"source82/tools/current_runtime/source")
  manifest=parse(raw_members[profile["source_manifest"]]);reads=[]
  def bind(path,digest):
   name=Path(path).relative_to(a.candidate_package).as_posix();need(name in raw_members and pin(raw_members[name])["sha256"]==digest,"complete independent production source binding");reads.append(name);return raw_members[name]
  runtime,units,summary=B.check_sources(manifest,source_root,bind)
  need({k:summary[k] for k in COUNTS}==COUNTS and summary["complete_core_bodies_matched"]==4483 and len(units)==64 and len(reads)==65,"complete production parser and all64 physical partitions")
  imported=0
  for entry,raw,parsed in units:imported+=sum(sum(n.decode() in parsed["imports"] for n in B.CALL.findall(body)) for body in parsed["definitions"].values())
  need(imported==26550,"independent all64 imported-call census")
  groups={g:{} for g,d,n in GROUPS};members=[]
  for g,d,count in GROUPS:
   names=sorted(n for n in profile["files"] if n.startswith(d+"/"));need(len(names)==count,"entire exact group")
   for name in names:
    short=name[len(d)+1:];p=safe(a.candidate_package,name);row={"path":str(p),**pin(raw_members[name])};groups[g][short]=row
    members.append({"group":g,"name":short,"logical_path":name,"source":row,"entity":WATCH[str(p)]["entity"],"git_blob_sha":git_id(raw_members[name])})
  for r in list(WATCH.values()):read(Path(r["path"]),r)
  need(cgroup()["path"]==initial_cgroup["path"],"same actual aggregate cgroup")
  observations={"schema":"heptatorch.fresh-production-source-origin.complete-observations.v1","run_id":run_id,"head":a.head,"candidate_profile":EXPECTED_PROFILE,"expected112":EXPECTED_PACKAGE,"scope_controller":EXPECTED_SCOPE,"strict_scope_lock":EXPECTED_LOCK,"source_members":members,"complete112_members":[{"logical_path":n,**WATCH[str(safe(a.candidate_package,n))]} for n in sorted(raw_members)],"strict_scope_report":{"path":str(scope_path),**pin(scope_raw_result)},"strict_scope_inverse":{"path":str(inverse_path),**pin(inverse_raw)},"actual_original_scope_process":process_row,"active_stack_inspector":WATCH[str(active_inspector_path)],"complete_active_logical_files":113,"whole_strict_scope_inputs_reobserved":len(old_inputs),"all_source_member_entities_reobserved":True,"source_summary":summary,"external_calls":imported,"original14_limits":dict(B.LIMITS),"initial_cgroup":initial_cgroup,"SOURCE_executed":False,"Core_gate_grant_issued":False}
  observed_row=put(out/"COMPLETE_ORIGIN_OBSERVATIONS.json",enc(observations))

  index={"schema":"heptatorch.current110.fresh-production-source-origin.v1","status":"FRESH_110_MEMBERS_AND_112_PACKAGE_PROVENANCE","run_id":run_id,"publication_head":a.head,**groups,"functions":4483,"blocks":44388,"instructions":210013,"external_calls":26550,"unit_count":64,"limits":dict(B.LIMITS),"parent_index":None,"original_index":None,"actual_native":None,"qualification":None,"full_SOURCE_admission":None,"original32_admission":None,"model_gate_authorized":False,"source_derivation":copy.deepcopy(profile["source_derivation"]),"production_builder":{"path":str(a.candidate_package/profile["builder"]["path"]),**EXPECTED_BUILDER},"production_stack_inspector":{"path":str(active_inspector_path),**pin(active_inspector_raw)},"candidate_profile":EXPECTED_PROFILE,"source_origin_observations":observed_row,"composition_scope":{"controller":EXPECTED_SCOPE,"lock":EXPECTED_LOCK,"report":{"path":str(scope_path),**pin(scope_raw_result)},"complete_inverses":{"path":str(inverse_path),**pin(inverse_raw)},"all4470_original_ABIs_retained":True,"sole_frozen_internal_renaming":copy.deepcopy(lock["sole_frozen_internal_SSA_and_entry_renaming"]),"new_functions":list(lock["exact_added_function_names"]),"changed_original_functions":list(lock["exact_changed_original_function_names"]),"shared_helper_qualification_domain":lock["qualified_domains"]},"created_by":{"path":str(self_path),**pin(self_raw),"git_blob_sha":git_id(self_raw)}}
  index_raw=enc(index);origin_row=put(out/"ORIGIN_SOURCE_INDEX.json",index_raw);source_row=put(out/"SOURCE_INDEX.json",index_raw)
  derived=copy.deepcopy(profile);derived["source_origin_index"]=pin(index_raw);derived_raw=enc(derived)
  back=copy.deepcopy(derived);back["source_origin_index"]=None
  need(enc(back)==profile_raw and {k:v for k,v in profile.items() if k!="source_origin_index"}=={k:v for k,v in derived.items() if k!="source_origin_index"},"only complete source-origin field differs; exact whole candidate profile inverse")
  derived_row=put(out/"DERIVED_PRODUCTION_PROFILE.json",derived_raw)
  profile_inverse={"schema":"heptatorch.fresh-production-source-origin.profile-field-inverse.v1","before":{"path":str(a.candidate_package/"PROFILE.json"),**pin(profile_raw),"whole_utf8":profile_raw.decode()},"after":{**derived_row,"whole_utf8":derived_raw.decode()},"only_changed_field":"source_origin_index","before_value":None,"after_value":pin(index_raw),"complete_inverse_equal":True,"candidate_file_modified":False}
  inverse_profile_row=put(out/"COMPLETE_PROFILE_ORIGIN_INVERSE.json",enc(profile_inverse))
  mapping={"schema":"heptatorch.current110.ci-source110-logical-path-map.v1","original_source_index":pin(index_raw),"canonical_profile":pin(derived_raw),"members":[{"group":r["group"],"name":r["name"],"before":dict(r["source"]),"after":dict(r["source"]),"whole_bytes_equal":True} for r in members],"full_SOURCE_admission":None}
  map_row=put(out/"MEMBER_PATH_MAP.json",enc(mapping))
  binding={"schema":"heptatorch.current110.fresh-production-origin-binding.v1","run_id":run_id,"head":a.head,"candidate_package":str(a.candidate_package),"parent_package":str(a.parent_package),"unchanged_candidate_profile":{"path":str(a.candidate_package/"PROFILE.json"),**EXPECTED_PROFILE},"active_stack_inspector":{"path":str(active_inspector_path),**pin(active_inspector_raw)},"derived_production_profile":derived_row,"source_index":source_row,"original_index":origin_row,"member_path_map":map_row,"complete_profile_inverse":inverse_profile_row,"complete_origin_observations":observed_row,"original_complete_scope_process":process_row,"no_old_index_identity_reused":True,"original_candidate_profile_unchanged":True,"full_SOURCE_admission":None,"original32_admission":None,"Core_gate_grant_issued":False}
  binding_row=put(out/"PRODUCTION_ORIGIN_BINDING.json",enc(binding))
  readiness={"schema":"heptatorch.current110.fresh-origin.full-source-readiness.v1","fresh_origin_binding":binding_row,"current_counts":dict(functions=4483,blocks=44388,instructions=210013,external_calls=26550,unit_count=64,unit_function_instances=4513),"complete112_provenance_established":True,"original_SOURCE_resources":{"inner_seconds":180,"outer_seconds":420,"memory_max_bytes":2147483648},"pending_before_any_Core_gate_authorization":["Explicit complete current4483 physical and semantic relation, including current Owner support and every original ABI/effect relation.","Re-execute original full declaration, reachable CFG and native SSA predicates over all64 units and all4513 actual function instances.","Bind complete current Owner union/semantic projection and unchanged original32/Core35/Query163/root12 verifier inputs; retain every original mutation refusal.","Retain the original five Core populations, exact current getter checks, original Query300 and additional276 checks, full result comparisons and complete final ordered readback.","Bind the new endpoint and every current executable/input to actual nine-field readback, same-UID user bus, original permissions and six memory observations.","Run the complete original SOURCE supervisor in the original total180/outer420/2GiB identity. Parent must receive a successful actual physical gate before issuing exactly one invocation-bound Core grant; preserve readiness, cancellation, EOF and reaping."],"SOURCE_executed":False,"original32_admission":None,"full_SOURCE_admission":None,"Core_gate_grant_issued":False}
  readiness_row=put(out/"FULL_SOURCE_READINESS.json",enc(readiness))
  need(read(a.candidate_package/"PROFILE.json",EXPECTED_PROFILE)==profile_raw,"entire original candidate PROFILE remains unchanged")
  closed_members(a.candidate_package,profile)
  for name,raw in raw_members.items():need(read(safe(a.candidate_package,name),pin(raw))==raw,"all112 unchanged after origin outputs")
  need(read(active_inspector_path,profile["stack_inspector"])==active_inspector_raw,"entire active113 stack inspector unchanged at final readback")
  final_cgroup=cgroup();need(final_cgroup["path"]==initial_cgroup["path"],"same actual cgroup at final origin readback")
  own=resource.getrusage(resource.RUSAGE_SELF);children=resource.getrusage(resource.RUSAGE_CHILDREN);cpu=own.ru_utime+own.ru_stime+children.ru_utime+children.ru_stime
  need(cpu<=180 and time.monotonic_ns()-started<420000000000,"fresh origin total CPU and outer elapsed bounds")
  report.update(status="PASS_FRESH_110_SOURCE_ORIGIN_AND_COMPLETE113_ACTIVE_PROVENANCE",origin_index=origin_row,source_index=source_row,derived_profile=derived_row,member_path_map=map_row,profile_inverse=inverse_profile_row,binding=binding_row,observations=observed_row,readiness=readiness_row,original_scope_process=process_row,source_counts=COUNTS,external_calls=26550,unit_function_instances=4513,source_summary=summary,all110_sources_and112_package_inputs_unchanged=True,all113_active_inputs_unchanged=True,active_logical_files=113,active_stack_inspector={"path":str(active_inspector_path),**pin(active_inspector_raw)},all_original14_limits_unchanged=True,original_strict_scope_reexecuted=True,original_twenty_four_scope_refusals_passed=True,old_index_identity_reused=False,total_CPU_seconds=cpu,final_cgroup=final_cgroup)
  code=0
 except BaseException as e:
  report.update(status="FAIL_FRESH_SOURCE_ORIGIN",error={"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()})
 finally:
  report["elapsed_ns"]=time.monotonic_ns()-started;report["complete_observed_files"]=list(WATCH.values())
  raw=enc(report);put(out/"REPORT.json",raw);signal.alarm(0)
  print(json.dumps({"status":report["status"],"report":pin(raw),"SOURCE_executed":False,"original32_admission":None,"full_SOURCE_admission":None},sort_keys=True))
 return code
if __name__=="__main__":raise SystemExit(main())
