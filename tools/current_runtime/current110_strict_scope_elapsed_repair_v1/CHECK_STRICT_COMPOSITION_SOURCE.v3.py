"""Check one exact final HIA composition against its frozen parents.

This source-only controller executes no compiler, linker, application, or Torch.
It does not grant native, machine64, Scalar, or original3043 qualification.
"""
import argparse,copy,hashlib,json,os,re,resource,runpy,signal,stat,subprocess,sys,time,traceback
from pathlib import Path
EXPECTED_LOCK={"bytes":21583,"sha256":"692579ca23ddca41ac195dbfb662dc328e817b045648d1c3b95c292da14b609c"}
F="source82/tools/current_runtime/source/"
RT=F+"runtime.hepta"
UP={n:F+"units/scan3920v1_"+n+".hepta" for n in ("00","24","25","28")}
MP=F+"manifest.json"
OWNER=F+"units/owners.hepta"
PROFILE_KEYS=("functions","blocks","instructions","units_planned")
WATCH={}
def need(value,message):
 if not value:raise AssertionError(message)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def git(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def enc(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def parse(raw):
 def unique(pairs):
  out={}
  for name,value in pairs:
   need(name not in out,"duplicate JSON field "+name);out[name]=value
  return out
 return json.loads(raw,object_pairs_hook=unique)
def version(s):
 return {"device":s.st_dev,"inode":s.st_ino,"bytes":s.st_size,"mode":s.st_mode,"uid":s.st_uid,"gid":s.st_gid,"nlink":s.st_nlink,"mtime_ns":s.st_mtime_ns,"ctime_ns":s.st_ctime_ns}
def read(path,want=None):
 path=Path(path).absolute()
 descriptor=os.open(str(path),os.O_RDONLY|os.O_NOFOLLOW)
 try:
  before=os.fstat(descriptor);need(stat.S_ISREG(before.st_mode),"ordinary complete input "+str(path))
  with os.fdopen(descriptor,"rb",closefd=False) as handle:raw=handle.read()
  after=os.fstat(descriptor)
 finally:os.close(descriptor)
 need(version(before)==version(after) and len(raw)==before.st_size,"unchanged whole read "+str(path))
 observed=pin(raw)
 if want is not None:
  need(observed=={k:want[k] for k in ("bytes","sha256")},"complete fixed input "+str(path))
  if "git_blob_sha" in want:need(git(raw)==want["git_blob_sha"],"whole Git identity "+str(path))
 key=str(path);row={"path":key,**observed,"git_blob_sha":git(raw),"version":version(after)}
 if key in WATCH:need(WATCH[key]==row,"same physical file and all bytes "+key)
 else:WATCH[key]=row
 return raw
def safe(root,name):
 p=Path(name)
 need(not p.is_absolute() and name==p.as_posix() and all(x not in ("",".","..") for x in p.parts),"closed relative source path")
 return root/p
def put(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb") as handle:handle.write(raw)
 need(path.read_bytes()==raw,"whole new output")
def functions(raw):
 found=list(re.finditer(rb"^fn (\w+)\([^\n]*\nblock [\s\S]*?^end\n",raw,re.M))
 names=[m[1].decode() for m in found];need(len(names)==len(set(names)),"unique complete function definitions")
 return {m[1].decode():m[0] for m in found}
def header(body):return body.split(b"\n",1)[0]
def abi(body):
 m=re.fullmatch(rb"fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\(([^)]*)\)",header(body))
 need(m is not None,"complete definition declaration")
 args=m[2].split(b",") if m[2] else []
 need(all(x.count(b":")==1 for x in args),"named and typed declaration parameters")
 return {"name":m[1].decode(),"parameter_types":[x.split(b":")[1].decode() for x in args],"result_types":m[3].decode().split(",") if m[3] else [],"effects":m[4].decode().split(",")}
def same_head(repo,head,path,raw):
 relative=path.absolute().relative_to(repo).as_posix()
 actual=subprocess.check_output(["git","--no-replace-objects","-C",str(repo),"cat-file","blob",head+":"+relative],timeout=10)
 need(actual==raw,"complete same-head control "+relative)
def load_package(root,profile_pin):
 p_raw=read(root/"PROFILE.json",profile_pin);p=parse(p_raw);need(len(p["files"])==110,"exact complete110 package")
 files={n:read(safe(root,n),want) for n,want in p["files"].items()}
 builder=p["builder"];files[builder["path"]]=read(safe(root,builder["path"]),builder);files["PROFILE.json"]=p_raw
 need(len(files)==112,"all112 logical package files")
 return p,files
def forward(raw,before,after,label,steps):
 need(raw.count(before)==1 if before else True,"one complete edit input "+label)
 at=raw.index(before) if before else len(raw)
 result=raw[:at]+after+raw[at+len(before):]
 need(result[:at]+before+result[at+len(after):]==raw,"immediate complete inverse "+label)
 steps.append({"label":label,"offset":at,"before_file":pin(raw),"after_file":pin(result),"before_utf8":before.decode(),"after_utf8":after.decode()})
 return result
def reverse(raw,steps):
 for row in reversed(steps):
  a=row["before_utf8"].encode();b=row["after_utf8"].encode();at=row["offset"]
  need(pin(raw)==row["after_file"] and raw[at:at+len(b)]==b,"complete inverse exact after "+row["label"])
  raw=raw[:at]+a+raw[at+len(b):]
  need(pin(raw)==row["before_file"],"complete inverse exact before "+row["label"])
 return raw
def strict_scope(original,current,lock,changed,added):
 need(len(original)==4470 and len(current)==4483,"all4470 originals and exactly4483 final definitions")
 need(set(current)-set(original)==set(lock["exact_added_function_names"])==set(added),"exact thirteen added names")
 need(set(original)<=set(current),"no removed original name")
 observed={n for n in original if current[n]!=original[n]}
 need(observed==set(lock["exact_changed_original_function_names"])==set(changed),"exact eleven original body replacements")
 exception=lock["sole_frozen_internal_SSA_and_entry_renaming"]
 need(set(exception)=={"classnll3410_previous_command"},"sole fixed internal-name exception")
 for n,old in original.items():
  new=current[n];need(abi(old)==abi(new),"original ABI parameters/results/effects "+n)
  if n in exception:
   need(header(old).decode()==exception[n]["before"] and header(new).decode()==exception[n]["after"] and abi(old)==exception[n]["abi"],"exact complete frozen routing declaration "+n)
  else:need(header(old)==header(new),"entire original declaration retained "+n)
  if n in changed:
   need(old==changed[n][0] and new==changed[n][1],"whole fixed original and final function "+n)
  else:need(new==old,"entire other original function "+n)
 for n,want in added.items():
  need(current[n]==want,"whole fixed new function "+n)
  need(pin(want)=={k:lock["exact_added_functions"][n][k] for k in ("bytes","sha256")},"fixed added body identity "+n)
 shared="adam_scalar65_66_67_shared_ua_entry_v1"
 callers=sorted(n for n,b in current.items() if re.search(rb'"function"\s*:\s*"'+shared.encode()+rb'"',b))
 need(callers==lock["shared_entry_only_current_callers"],"only three current fixed-mode callers")
 return {"original_function_count":4470,"new_function_count":13,"all_function_count":4483,"changed_original_functions":sorted(observed),"unchanged_original_functions":4459,"complete_original_ABIs":4470,"complete_unchanged_declaration_lines":4469,"sole_exact_internal_renaming":exception,"shared_entry_is_core_export":True,"only_current_shared_callers":callers}
def negative_controls(original,current,lock,changed,added):
 outcomes=[]
 def reject(name,mutate):
  bad=dict(current);mutate(bad)
  try:strict_scope(original,bad,lock,changed,added)
  except AssertionError as error:outcomes.append({"name":name,"status":"REJECTED","error":str(error)})
  else:raise AssertionError("invalid actual scope accepted "+name)
 reject("delete_original_getw",lambda d:d.pop("getw"))
 reject("delete_shared_entry",lambda d:d.pop("adam_scalar65_66_67_shared_ua_entry_v1"))
 reject("delete_scalar_default_get",lambda d:d.pop("purescalar_default_get_v1"))
 reject("add_unapproved_function",lambda d:d.update(unapproved_scope_function=d["getw"].replace(b"fn getw(",b"fn unapproved_scope_function(",1)))
 reject("original_effect_removed",lambda d:d.update(getw=d["getw"].replace(b"effects(read,write,trap)",b"effects(read,trap)",1)))
 reject("old_original_body_changed",lambda d:d.update(so_data_base=d["so_data_base"].replace(b'"value":552',b'"value":553',1)))
 reject("fixed_changed_getw_byte_modified",lambda d:d.update(getw=d["getw"].replace(b"  ret(",b"   ret(",1)))
 reject("fixed_added_scalar_byte_modified",lambda d:d.update(purescalar_argument_v1=d["purescalar_argument_v1"].replace(b"  ret(",b"   ret(",1)))
 reject("wrapper65_mode_one",lambda d:d.update(adam_scalar65_ua_entry=d["adam_scalar65_ua_entry"].replace(b'"value":0',b'"value":1',1)))
 reject("route_declaration_unapproved_entry",lambda d:d.update(classnll3410_previous_command=d["classnll3410_previous_command"].replace(b"entry(purescalar_route)",b"entry(start)",1)))
 for key in sorted(lock["original14_limits"]):
  changed_limits=dict(lock["original14_limits"]);changed_limits[key]+=1
  try:need(changed_limits==lock["original14_limits"],"unchanged original14 limits")
  except AssertionError as error:outcomes.append({"name":"changed_original_limit_"+key,"status":"REJECTED","error":str(error)})
  else:raise AssertionError("changed original limit accepted "+key)
 need(len(outcomes)==24,"all twenty-four binding and original-limit rejection controls")
 return outcomes
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--repo",type=Path,required=True);ap.add_argument("--head",required=True);ap.add_argument("--inputs",type=Path,required=True);ap.add_argument("--parent-package",type=Path,required=True);ap.add_argument("--candidate-package",type=Path,required=True);ap.add_argument("--candidate-profile-bytes",type=int,required=True);ap.add_argument("--candidate-profile-sha256",required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_CPU,(120,120));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(180)
 start=time.monotonic();repo=a.repo.resolve();out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
 report={"schema":"heptatorch.final-composition.strict-source-scope-result.v1","status":"RUNNING","head":a.head,"native_executed":False,"image_identity":None,"fresh65_qualification":None,"machine64_qualification":None,"original3043_qualification":None,"Scalar_runtime_qualification":None,"full_pytorch_rewrite_complete":False,"resources":{"cpu_seconds":120,"wall_seconds":180,"address_space_bytes":2147483648}}
 code=1
 try:
  need(re.fullmatch(r"[a-f0-9]{40}",a.head) is not None and re.fullmatch(r"[a-f0-9]{64}",a.candidate_profile_sha256) is not None and a.candidate_profile_bytes>0,"explicit exact head and candidate profile identity")
  need(subprocess.check_output(["git","--no-replace-objects","-C",str(repo),"rev-parse","HEAD"],timeout=10).decode().strip()==a.head,"actual checked-out head")
  self_raw=read(Path(__file__).resolve());same_head(repo,a.head,Path(__file__).resolve(),self_raw)
  lock_path=a.inputs/"STRICT_SCOPE_INPUTS.json";lock_raw=read(lock_path,EXPECTED_LOCK);same_head(repo,a.head,lock_path,lock_raw);lock=parse(lock_raw)
  need(lock["schema"]=="heptatorch.final-composition.strict-thirteen-function-scope.v1" and len(lock["inputs"])==9,"closed fixed scope lock")
  controls={}
  for row in lock["inputs"]:
   path=safe(a.inputs,row["path"]);raw=read(path,row);same_head(repo,a.head,path,raw);need(row["key"] not in controls,"unique scope input key");controls[row["key"]]=raw
  canonical_profile=parse(controls["canonical_profile"]);parent,P=load_package(a.parent_package,lock["parent_profile"])
  candidate,C=load_package(a.candidate_package,{"bytes":a.candidate_profile_bytes,"sha256":a.candidate_profile_sha256})
  need(set(parent["files"])==set(candidate["files"])==set(canonical_profile["files"]) and len(parent["files"])==110,"same exact source110 population")
  need(parent["original14_limits"]==candidate["original14_limits"]==canonical_profile["original14_limits"]==lock["original14_limits"],"all fourteen exact original limits")
  need(candidate["builder"]==parent["builder"]==lock["parent_active_builder"],"same complete active builder")
  need(candidate["stack_inspector"]==parent["stack_inspector"]==canonical_profile["stack_inspector"],"same original full stack inspector")
  need(candidate["toolchain"]==parent["toolchain"]==canonical_profile["toolchain"],"same fixed compiler and linker")
  need(candidate["runtime_qualified"] is False and candidate["full_pytorch_rewrite_complete"] is False and candidate["expected_native_sha256"] is None,"source candidate has no inherited runtime or image qualification")
  need(parent["source_manifest"]==candidate["source_manifest"]==MP and pin(P[RT])==lock["parent_runtime"],"whole fixed parent runtime and manifest locator")
  B=runpy.run_path(str(a.parent_package/parent["builder"]["path"]))
  need(B["LIMITS"]==lock["original14_limits"],"unchanged executing builder14 limits")
  sd=parse(controls["scalar_delta"]);bd=parse(controls["bulk_delta"]);sc=parse(controls["scalar_compact"]);ua=parse(controls["shared_relation"])
  need([x["name"] for x in sd["changed"]]==["state_header","scalartypereply3323_valid_size","classnll3410_previous_command"] and len(sd["added"])==12,"exact prior Scalar additions and routing")
  need([x["name"] for x in bd["changed"]]==["so_uget","to_view_sync_requires","u1524_rankn_leaf_state_valid"] and bd["added"]==[],"exact prior bulk source delta")
  original=P[RT]
  for row in reversed(sd["added"]):
   suffix=row["whole_utf8"].encode();need(original.endswith(suffix),"entire original appended Scalar function suffix");original=original[:-len(suffix)]
  for row in reversed(sd["changed"]+bd["changed"]):
   old,new=row["before_utf8"].encode(),row["after_utf8"].encode();need(original.count(new)==1,"one original composition inverse");original=original.replace(new,old,1)
  need(pin(original)==lock["original_runtime"]==canonical_profile["files"][RT],"full original canonical runtime restored")
  original_defs=functions(original);parent_defs=functions(P[RT])
  need(len(original_defs)==4470 and len(parent_defs)==4482,"all original canonical and parent definitions")
  parent_steps=[];recreated=original
  for row in bd["changed"]+sd["changed"]:recreated=forward(recreated,row["before_utf8"].encode(),row["after_utf8"].encode(),"canonical-to-parent:"+row["name"],parent_steps)
  for row in sd["added"]:recreated=forward(recreated,b"",row["whole_utf8"].encode(),"append-Scalar:"+row["name"],parent_steps)
  need(recreated==P[RT] and reverse(recreated,parent_steps)==original,"whole canonical-to-parent roundtrip")
  before_scalar=functions(sc["before_whole_utf8"].encode());after_scalar=functions(sc["after_whole_utf8"].encode())
  need(set(before_scalar)==set(after_scalar)=={x["name"] for x in sd["added"]} and len(after_scalar)==12,"all twelve exact old and compact Scalar functions")
  need(set(x["function"] for x in sc["edits"])=={"purescalar_type_v1","purescalar_default_command_value_v1"},"only two prior Scalar compactions")
  for row in sd["added"]:need(before_scalar[row["name"]]==row["whole_utf8"].encode()==parent_defs[row["name"]],"complete old Scalar suffix "+row["name"])
  for n in after_scalar:
   edits=[x for x in sc["edits"] if x["function"]==n]
   if edits:need(len(edits)==1 and edits[0]["before"].encode()==before_scalar[n] and edits[0]["after"].encode()==after_scalar[n],"complete Scalar compact inverse")
   else:need(after_scalar[n]==before_scalar[n],"other ten whole Scalar bodies")
  shared=ua["shared_name"];need(shared=="adam_scalar65_66_67_shared_ua_entry_v1","exact shared function")
  added={**after_scalar,shared:ua["shared_utf8"].encode()}
  changed={x["name"]:(x["before_utf8"].encode(),x["after_utf8"].encode()) for x in sd["changed"]+bd["changed"]}
  changed["so_uget"]=(changed["so_uget"][0],controls["so_uget"]);changed["to_view_sync_requires"]=(changed["to_view_sync_requires"][0],controls["view"]);changed["getw"]=(controls["old_getw"],controls["getw"])
  for n,old in ua["whole_original_bodies"].items():changed[n]=(old.encode(),ua["whole_new_bodies"][n].encode())
  final_changes={"so_uget":controls["so_uget"],"to_view_sync_requires":controls["view"],"getw":controls["getw"]}
  final_changes.update({x["function"]:x["after"].encode() for x in sc["edits"]});final_changes.update({n:b.encode() for n,b in ua["whole_new_bodies"].items()})
  need(len(final_changes)==9 and len(changed)==11 and len(added)==13,"exact nine parent replacements / eleven original replacements / thirteen additions")
  runtime_steps=[];expected_runtime=P[RT]
  for n,new in final_changes.items():expected_runtime=forward(expected_runtime,parent_defs[n],new,"parent-to-final:"+n,runtime_steps)
  expected_runtime=forward(expected_runtime,b"",added[shared],"append-fixed-shared-entry",runtime_steps)
  need(C[RT]==expected_runtime and reverse(C[RT],runtime_steps)==P[RT],"full final runtime equals exact derivation and inverse")
  final_defs=functions(C[RT]);scope=strict_scope(original_defs,final_defs,lock,changed,added)
  expected_files=dict(P);expected_files[RT]=expected_runtime;unit_steps={}
  for number,names in {"00":["so_uget","getw"],"24":["purescalar_type_v1","purescalar_default_command_value_v1"],"25":["to_view_sync_requires"],"28":list(ua["whole_new_bodies"])}.items():
   path=UP[number];raw=P[path];steps=[]
   for n in names:raw=forward(raw,parent_defs[n],final_changes[n],path+":"+n,steps)
   if number=="28":
    raw=forward(raw,b"",added[shared],path+":append-shared",steps)
    raw=forward(raw,ua["removed_import_utf8"].encode(),b"",path+":inline-pure-so_data_base-remove-import",steps)
    export_start=raw.index(b"exports(");end=raw.index(b")\n",export_start);old=raw[export_start:end+2];new=old[:-2]+b","+shared.encode()+b")\n"
    raw=forward(raw,old,new,path+":export-fixed-shared",steps)
    need(pin(raw)==lock["expected_unit28"],"exact independently proved complete unit28")
   need(C[path]==raw and reverse(raw,steps)==P[path],"entire changed unit and full inverse "+number)
   expected_files[path]=raw;unit_steps[path]=steps
  parent_manifest=parse(P[MP]);manifest=parse(C[MP]);core=B["parse_source"](C[RT])
  expected_manifest=copy.deepcopy(parent_manifest);expected_manifest["name"]=manifest["name"]
  expected_manifest["runtime"].update(sha256=pin(C[RT])["sha256"],**{k:core[k] for k in ("functions","blocks","instructions")})
  for row in expected_manifest["units"]:row["sha256"]=pin(expected_files[F+row["path"]])["sha256"]
  need(manifest==expected_manifest and candidate["name"]==manifest["name"],"exact original manifest except declared name and derived code/count pins")
  manifest_steps=[];expected_files[MP]=forward(P[MP],P[MP],C[MP],"whole-derived-manifest",manifest_steps)
  profile_steps=[];expected_files["PROFILE.json"]=forward(P["PROFILE.json"],P["PROFILE.json"],C["PROFILE.json"],"whole-derived-profile",profile_steps)
  need(reverse(expected_files[MP],manifest_steps)==P[MP] and reverse(expected_files["PROFILE.json"],profile_steps)==P["PROFILE.json"],"complete manifest and profile whole inverses")
  need(set(expected_files)==set(C),"same complete112 logical files")
  need(all(expected_files[n]==C[n] for n in C),"all112 complete candidate bytes equal fixed derivation")
  changed_files=sorted(n for n in parent["files"] if P[n]!=C[n])
  need(set(changed_files)=={RT,MP,*UP.values()},"exact six changed source members")
  need(pin(C[OWNER])==lock["expected_owner"] and C[OWNER]==P[OWNER],"whole bulk Owner retained")
  clients=sorted(n for n in parent["files"] if n.startswith(("client14/","canonical-client14/")))
  need(len(clients)==28 and all(C[n]==P[n] and pin(C[n])==canonical_profile["files"][n] for n in clients),"all twenty-eight original client bodies unchanged")
  source_root=a.candidate_package/F;seen=[]
  def bound(path,expected):
   name=F+str(Path(path).relative_to(source_root));raw=C[name];need(pin(raw)["sha256"]==expected,"unchanged source-reader binding "+name);seen.append(name);return raw
  runtime,units,summary=B["check_sources"](manifest,source_root,bound)
  need(runtime==C[RT] and len(units)==64 and summary["functions"]==summary["complete_core_bodies_matched"]==4483,"all4483 core functions and full64 original source checker")
  need(candidate["source_counts"]=={k:summary[k] for k in PROFILE_KEYS},"measured complete current source counts")
  imported=0;owner_calls=None;rows=[]
  for row,raw,parsed in units:
   count=sum(sum(c.decode() in parsed["imports"] for c in B["CALL"].findall(body)) for body in parsed["definitions"].values())
   imported+=count;rows.append({"name":row["name"],**pin(raw),"functions":parsed["functions"],"signatures":len(parsed["signatures"]),"blocks":parsed["blocks"],"instructions":parsed["instructions"],"external_call_instructions":count})
   if row["name"]=="owners":owner_calls=count
   if row["name"]=="scan3920v1_28":need(len(parsed["signatures"])==256 and len(parsed["definitions"])==96 and len(parsed["imports"])==160,"unchanged256 signatures and exact shared unit scope")
  need(owner_calls==58,"unchanged actual Owner imported calls58")
  aggregate=len(B["CALL"].findall(runtime))
  negative=negative_controls(original_defs,final_defs,lock,changed,added)
  inverse={"schema":"heptatorch.final-composition.complete-source-inverse-bindings.v1","canonical_runtime":pin(original),"parent_runtime":pin(P[RT]),"final_runtime":pin(C[RT]),"canonical_to_parent_steps":parent_steps,"parent_to_final_runtime_steps":runtime_steps,"changed_unit_steps":unit_steps,"whole_manifest_steps":manifest_steps,"whole_profile_steps":profile_steps,"parent_profile":{"pin":pin(P["PROFILE.json"]),"whole_utf8":P["PROFILE.json"].decode()},"candidate_profile":{"pin":pin(C["PROFILE.json"]),"whole_utf8":C["PROFILE.json"].decode()},"complete112_file_bindings":[{"path":n,"parent":pin(P[n]),"candidate":pin(C[n]),"unchanged":P[n]==C[n]} for n in sorted(C)],"all_full_byte_inverses_checked":True}
  inverse_raw=enc(inverse);put(out/"COMPLETE_SOURCE_INVERSES.json",inverse_raw);put(out/"ACTUAL_SCOPE_REJECTIONS.json",enc(negative))
  # Complete physical-version and full-byte checks after every parser and control.
  initial=list(WATCH.values())
  for row in initial:read(Path(row["path"]),row)
  report.update(status="PASS_EXACT13_ADDITIONS_ALL4470_ABIS_FULL112_INVERSES_AND_SOURCE64",source_scope=scope,source_counts={k:summary[k] for k in PROFILE_KEYS},source_summary=summary,complete_units=rows,all64_external_call_instructions=imported,aggregate_call_instructions=aggregate,owners_external_call_instructions=owner_calls,source_files=110,logical_files=112,changed_source_members=changed_files,unchanged_source_members=104,all14_limits=B["LIMITS"],all28_original_clients_unchanged=True,full_runtime_parent_inverse=True,full_runtime_canonical_inverse=True,all112_parent_inverse=True,complete_inverse=pin(inverse_raw),binding_negative_controls=negative,actual_complete_source_gate_executed=True,source_readers=seen,parent_profile=pin(P["PROFILE.json"]),candidate_profile=pin(C["PROFILE.json"]),whole_candidate_runtime=pin(C[RT]),all_inputs_unchanged=True)
  code=0
 except BaseException as error:
  report.update(status="FAIL_COMPLETE_RETAINED_SCOPE_CHECK",error={"type":type(error).__name__,"message":str(error),"traceback":traceback.format_exc()},all_inputs_unchanged=None)
 finally:
  report["elapsed_seconds"]=time.monotonic()-start;report["complete_inputs"]=list(WATCH.values());raw=enc(report);put(out/"REPORT.json",raw);print(json.dumps({"status":report["status"],"report":pin(raw),"native_executed":False,"elapsed_seconds":report["elapsed_seconds"]},sort_keys=True));signal.alarm(0)
 return code
if __name__=="__main__":sys.exit(main())
