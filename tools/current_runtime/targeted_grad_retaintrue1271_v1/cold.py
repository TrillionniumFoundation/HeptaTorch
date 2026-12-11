#!/usr/bin/env python3
"""Cold-build independent retainTrue893e1271 after own original250/new60/guard models; exact original tools and limits."""
import hashlib,importlib.util,json,os,re,stat,sys,time,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
R=B/"HeptaTorch";T=R/"tools/current_runtime"
E=B/"targeted-grad-retaintrue-saved-errors-draft-v1"
O=E/"native-build-v1"
C=E/"compiler-v1"
M=E/"original250-model-v1"
S=E/"source-v1"
SOURCE="893e136ca7fefabeb0af08b3ac8f4109f7c68f2b15c583184d2a8bb2ad9b5b20"
BUILD_SHA="66bc827b9c3450e32f8a7fa6ce3bfbd64d2dd1c4f63ac0c8ef22f5c004f4c07a"
COMPILER=Path("/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/stack-module-compiler")
LINKER=Path("/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/generator-session-linker")
WATCH={}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,message):
 if not ok:raise ValueError(message)
def read(path,pin=None):
 path=Path(path);a=path.lstat();raw=path.read_bytes();z=path.lstat()
 sig=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_nlink,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
 need(path.is_absolute() and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode) and a.st_nlink==1 and sig(a)==sig(z) and len(raw)==a.st_size,"complete stable regular input "+str(path))
 need(pin is None or sha(raw)==pin,"whole pinned input "+str(path));need(path not in WATCH or WATCH[path]==raw,"unchanged watched input "+str(path))
 WATCH[path]=raw;return raw
def write(path,raw):
 with path.open("xb")as f:f.write(raw)
def save(path,value):write(path,(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
def load_module(path,pin,name):
 raw=read(path,pin);spec=importlib.util.spec_from_file_location(name,path);mod=importlib.util.module_from_spec(spec);sys.modules[name]=mod
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),mod.__dict__);return mod,raw
def authority(directory,terminal_sha,output_sha,job):
 terminal=json.loads(read(directory/"authoritative-terminal.json",terminal_sha));output=json.loads(read(directory/"authoritative-output.json",output_sha))
 need(terminal["job_id"]==job and terminal["state"]=="succeeded" and terminal["exit_code"]==0 and terminal["output_complete"]is True and terminal["output_durable"]is True and terminal["terminal_publication_confirmed"]is True and terminal["timed_out"]is False and terminal["cancelled"]is False,"actual complete original job authority")
 need(output["job_id"]==job,"same original output identity")
 for stream in ("stdout","stderr"):
  row=output[stream];raw=bytes.fromhex(row["bytes_hex"])
  need(row["offset"]==0 and row["eof"]is True and row["next_offset"]==row["size"]==len(raw) and raw==row["text"].encode(),"entire original output bytes and EOF")
  need(terminal["log_bytes"][stream]["seen"]==terminal["log_bytes"][stream]["stored"]==len(raw) and terminal["log_synced"][stream]is True and terminal["log_truncated"][stream]is False and terminal["log_errors"][stream]is None,"confirmed durable full original output")
 need(output["stderr"]["size"]==0,"empty original stderr")
 return terminal,output
def admit_complete_derivations():
 original_path=B/"continuation-inputs/run-targeted-retained1271-native-build-v2.py"
 original=read(original_path,"7244abbfa6977706e523f3e210d5cf854e862bb22e697aa1ee3f0b550be3570c")
 current=read(Path(__file__).resolve());d_raw=read(Path(__file__).with_name(Path(__file__).stem+"-derivation.json"));d=json.loads(d_raw)
 need(d["original_sha256"]==sha(original)and d["candidate_sha256"]==sha(current),"complete independent retainTrue cold controller identities")
 inverse=current.decode()
 for edit in reversed(d["edits"]):
  need(inverse.count(edit["after"])==edit["count"],"whole retainTrue controller inverse occurrence");inverse=inverse.replace(edit["after"],edit["before"],edit["count"])
 need(inverse.encode()==original,"entire original bb89 compiler/linker/stack/limit/readback controller restored")
 write(O/"complete-parent-cold-controller.py",original);write(O/"complete-controller-derivation.json",d_raw)
 parent,_=load_module(original_path,"7244abbfa6977706e523f3e210d5cf854e862bb22e697aa1ee3f0b550be3570c","retaintrue1271_frozen_bb89_source_admission")
 parent.O=O/"parent-source-admission";parent.O.mkdir();parent.admit_complete_derivations()
 for path,raw in parent.WATCH.items():need(read(path,sha(raw))==raw,"all complete inherited parent source inputs")
 helper,_=load_module(B/"continuation-inputs/model-retained-saved-retaintrue-new60-v1.py","c32aa9706b7cbd2929790b09d613454afe2d198e1051db0a81d83141be4d4deb","retaintrue1271_own_source_admission")
 own=O/"new-source-admission";own.mkdir();raw=helper.admit_source(own);need(sha(raw)==SOURCE,"complete actual new source")
 for path,value in helper.WATCH.items():need(read(path,sha(value))==value,"all complete new source inputs")
 source_report=json.loads(read(S/"report.json","5e46cafca5c3114b055673ff725b332213f084130aa4883ac208402682f07859"))
 need(source_report["changed_functions"]==["native_targeted_grad_error_single_request"]and source_report["unchanged_complete_functions"]==1270 and source_report["whole_parent_byte_inverse"]is True,"only exact retained-error single-request predicate changed")
 storage=os.statvfs(B);available=storage.f_bavail*storage.f_frsize
 save(O/"complete-source-admission.json",dict(source_sha256=SOURCE,functions=1271,parent_source_sha256=parent.SOURCE,whole_parent_inverse=True,all1270_other_bodies_unchanged=True,whole_support_and_build_inverse=True,whole_controller_inverse=True,parent_source_admission_only=True,parent_native_qualification_transferred=False,old_global_files_unchanged=True,required_available_bytes=16*(1<<30),actual_available_bytes=available,outer_timeout_seconds=3600,per_native_tool_timeout_seconds=120))
 need(available>=16*(1<<30),"original16GiB cold free-space threshold")
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12),"unchanged isolated CPython3.12 execution")
 O.mkdir(parents=True,exist_ok=False);started=time.monotonic();read(Path(__file__).resolve());admit_complete_derivations()
 old=json.loads(read(C/"report.json","f2f390767dee1ca3800ea3aefe99c97b8c51ce99c3c2916a493fe6a1e7684c5d"))
 old_terminal=json.loads(read(C/"authoritative-terminal.json","1a48bc55b4cd289f7378eca41999108a53036ab72f722523b5d2ab54ec716f72"))
 old_output=json.loads(read(C/"authoritative-output.json","0c66b691cce596cbf5a82277e2d9ae6a9dbcd7a79ba4a1db280e90844c92f410"))
 for path,entry in old["input_manifest"].items():need(len(read(Path(path),entry["sha256"]))==entry["bytes"],"every whole original compiler source and ancestor")
 need(old["source_sha256"]==SOURCE and old["units"]==25 and len(old["processes"])==25 and all(p["exit_code"]==0 and not p["timed_out"] and p["timeout_seconds"]==120 for p in old["processes"]),"all25 original compiler executions")
 need(old_terminal["job_id"]=="1a266c4d52d-10ced-a92b" and old_terminal["state"]=="succeeded" and old_terminal["exit_code"]==0 and old_terminal["output_complete"] and not old_terminal["timed_out"] and old_output["stdout"]["eof"] and old_output["stdout"]["next_offset"]==2831 and old_output["stderr"]["eof"] and old_output["stderr"]["next_offset"]==0,"whole original successful compiler authority")
 model=json.loads(read(M/"report.json","bfd5eb653b7ffbb9b33f7d404b777ba28154865793bc99b9f40495f640168bd7"))
 authority(C,"1a48bc55b4cd289f7378eca41999108a53036ab72f722523b5d2ab54ec716f72","0c66b691cce596cbf5a82277e2d9ae6a9dbcd7a79ba4a1db280e90844c92f410","1a266c4d52d-10ced-a92b")
 authority(M,"c693fd65eec41f09b9e439c7de8705905c34f582850b84932413e2cfc4518626","4eee329a73acfaf0d9d8ca1d0edbffbff7b4590da368ce543c1dd2ef0a35e40d","1a266c05216-10ced-a8e5")
 for path,entry in model["complete_inputs"].items():need(len(read(Path(path),entry["sha256"]))==entry["bytes"],"every complete same-source fixed model input")
 need(model["functions"]==1271 and model["independent_owners_sha256"]=="eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e" and model["semantic_error_commits"]==24,"exact model support and 24 recorded retained or Saved-error prefixes")
 classification=model["round_classification"]
 need(model["source_sha256"]==SOURCE and not model["failures"] and len(model["cases"])==250 and classification["actual_recorded_rounds"]==1000 and classification["successful_results_compared_with_original_reference"]==765 and classification["matching_original_failure_phase"]==235 and classification["explicit_unsupported_rejections_not_reference_equivalence"]==0,"independent unchanged full250 model for exact source")
 new60=json.loads(read(E/"new60-model-v1/report.json","2817a2c862977953b2cffe9a82c00c840d498a8085e5f058b946d96168779740"))
 authority(E/"new60-model-v1","86d69bb6f5c7f2b4a45cdaf609de988b84b22974ae989c8643c6be4e437c7bfd","d46650da3907184aabd46314bc3672dde8a4501491fc39284920bf090ccbffe5","1a266c7b2fe-10ced-a94d")
 need(new60["source_sha256"]==SOURCE and new60["status"]=="PASS_FULL_NEW60_REAL_HIA_MODEL_ONLY"and new60["cases"]==new60["completed_cases"]==60 and new60["calls"]==new60["actual_recorded_calls"]==160 and not new60["failures"]and new60["difference_count"]==0 and new60["semantic_error_commits"]==58 and new60["all_twelve_reference_cap_fields_compared"]is True,"actual own-source whole new60/160 exact reference model")
 new_inputs=json.loads(read(E/"new60-model-v1/complete-inputs.json","9ebd142700e0e99ce014701ea25c9c04e2820a3ae185455bdabf97586e0f6869"))
 for path,entry in new_inputs.items():need(len(read(Path(path),entry["sha256"]))==entry["bytes"],"all complete new60 reference and model inputs")
 boundary=json.loads(read(E/"boundaries-v3/report.json","d6bef39caaa9d8d95d7072f01546dc7898219aa6774d9dbf19fa8a682a3367e0"))
 authority(E/"boundaries-v3","a0318d0efe2b19179c5e0c06e63615848090f37b79a974e0ab59598ad77d7b26","2edf1a25260173c68a771089bfe61c35f53c435b422d0685c68575b21dbf8fcb","1a266cf71b3-10ced-a9af")
 need(boundary["source_sha256"]==SOURCE and boundary["status"]=="PASS_RETAINTRUE_HIA_BOUNDARIES_AND_FOUR_FROZEN_SEQUENCES_ONLY"and boundary["commit_guard_controls"]==114 and boundary["retaintrue_extra_boundaries"]==dict(eligibility_checks=98,fresh_contexts=3,real_entry_cases=17,report_sha256="907947ec7d679a826452d84a3fbb9fee2f9dc9c2ca71dd7884f4162023a5c478"),"actual invalid retain, fresh effect marker, no-effect and original transaction boundaries")
 for entry in boundary["inputs"]:need(len(read(Path(entry["path"]),entry["sha256"]))==entry["bytes"],"all complete actual boundary inputs")
 build,build_raw=load_module(S/"build.py",BUILD_SHA,"saved_error_independent_cold_builder")
 need(build.ROOT==R and build.COMPILER=="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f" and build.LINKER=="761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e" and build.INSPECTOR=="71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92" and build.LIMITS==old["original_limits"],"entire original builder, stack inspector, tools and limits")
 read(COMPILER,build.COMPILER);read(LINKER,build.LINKER);read(R/"tools/stack_budget/inspect_stack.py",build.INSPECTOR)
 manifest_raw=read(C/"source/manifest.json","71ae9330e1cdf8fa7b3a8b0234a39a4fffa060a37822906d994a2bc27d2e134e")
 manifest=json.loads(manifest_raw);need(manifest["runtime"]["sha256"]==SOURCE and len(manifest["units"])==25,"whole original source manifest")
 read(C/"source/runtime.hepta",SOURCE)
 for entry in manifest["units"]:read(C/"source"/entry["path"],entry["sha256"])
 write(O/"complete-original-build.py",build_raw);write(O/"complete-original-source-manifest.json",manifest_raw)
 argv=["--manifest",str(C/"source/manifest.json"),"--source-root",str(C/"source"),"--compiler",str(COMPILER),"--linker",str(LINKER),"--output",str(O/"cold")]
 save(O/"invocation.json",dict(independent_build_sha256=BUILD_SHA,original_build_sha256="9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d",argv=argv,per_native_tool_timeout_seconds=120,original_limits=build.LIMITS,objects_reused=False,source_sha256=SOURCE,model_result_is_same_source_only=True,runtime_execution_requested=False))
 print(json.dumps(dict(stage="original-cold-builder-and-fixed-stack-inspector",source_sha256=SOURCE,objects_reused=False)),flush=True)
 result=build.main(argv);need(result==0,"unchanged original cold builder accepted exact source")
 actual=json.loads(read(O/"cold/build.json"))
 need(actual["status"]=="PASS_NATIVE_BUILD_ONLY" and actual["source_sha256"]==SOURCE and actual["functions"]==1271 and len(actual["units"])==25 and not actual["objects_reused"] and not actual["runtime_qualified"] and not actual["result_executable_executed"],"actual build-only qualification boundary")
 expected={p["name"]:p for p in old["processes"]};comparisons=[]
 for unit in actual["units"]:
  name=unit["name"];prior=expected[name]
  need(unit["source_sha256"]==prior["input_sha256"] and unit["object_sha256"]==prior["stdout_sha256"] and unit["object_bytes"]==prior["stdout_bytes"],"independent cold object reproduces complete original object "+name)
  obj=read(O/"cold"/(name+".o"),unit["object_sha256"]);previous=read(C/"objects"/(name+".o"),prior["stdout_sha256"])
  need(obj==previous,"whole physical object equality "+name);comparisons.append(dict(name=name,source_sha256=unit["source_sha256"],object_sha256=sha(obj),bytes=len(obj)))
 image=read(O/"cold/heptatorch",actual["native_sha256"])
 need(len(image)==actual["native_bytes"] and actual["link_exit"]==0 and actual["stack_inspector_sha256"]==build.INSPECTOR,"entire new linked image")
 for path,raw in list(WATCH.items()):need(read(path,sha(raw))==raw,"all source and tool inputs unchanged")
 report=dict(status="PASS_RETAINTRUE1271_INDEPENDENT_OWNERS_COLD_BUILD_AND_STACK_ONLY",source_sha256=SOURCE,functions=1271,model_cases=250,model_rounds=1000,new_reference_cases=60,new_reference_calls=160,boundary_guards=114,independent_build_sha256=BUILD_SHA,original_build_sha256="9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d",compiler_sha256=build.COMPILER,linker_sha256=build.LINKER,stack_inspector_sha256=build.INSPECTOR,original_limits=build.LIMITS,actual_build_report_sha256=sha((O/"cold/build.json").read_bytes()),all25_complete_cold_objects_match_prior= True,complete_object_comparisons=comparisons,native_sha256=sha(image),native_bytes=len(image),stack=actual["stack"],all_inputs_unchanged=True,inputs={str(p):dict(bytes=len(raw),sha256=sha(raw))for p,raw in WATCH.items()},runtime_executed=False,native_numerical_qualification=False,whole800_source_seal=False,full_pytorch_rewrite_complete=False,seconds=time.monotonic()-started)
 save(O/"report.json",report);print(json.dumps({k:report[k]for k in ("status","source_sha256","native_sha256","native_bytes","runtime_executed","seconds")}),flush=True)
if __name__=="__main__":
 try:main()
 except BaseException:
  if O.exists() and not (O/"failure.json").exists():save(O/"failure.json",dict(status="FAIL",source_sha256=SOURCE,traceback=traceback.format_exc(),runtime_executed=False))
  raise
