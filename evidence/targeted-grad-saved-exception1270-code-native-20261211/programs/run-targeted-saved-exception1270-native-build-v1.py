#!/usr/bin/env python3
"""Cold-build caff1270 with its exact independent owners and unchanged native limits."""
import hashlib,importlib.util,json,os,stat,sys,time,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
R=B/"HeptaTorch";T=R/"tools/current_runtime"
O=B/"targeted-grad-execution-errors-draft-v1/native-build-v1"
C=B/"targeted-grad-execution-errors-draft-v1/compiler-v1"
M=B/"targeted-grad-execution-errors-draft-v1/model-v1"
S=B/"targeted-grad-execution-errors-draft-v1/source-v2"
SOURCE="caff4abb69f47397c25aefb282c20825405237261822d2ea79efe329581b474b"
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
 original=read(B/"continuation-inputs/run-single-owner1251-native-build-v1.py","a289331edca928daf839ffbf0793b4e2a26b3348f289837db42e52d23e2a6c66")
 current=read(Path(__file__).resolve());d=json.loads(read(Path(__file__).with_name(Path(__file__).stem+"-derivation.json")))
 need(d["original_sha256"]==sha(original) and d["candidate_sha256"]==sha(current),"exact whole cold controller identities")
 inverse=current.decode()
 for edit in reversed(d["edits"]):
  need(inverse.count(edit["after"])==edit["count"],"unique complete cold controller inverse")
  inverse=inverse.replace(edit["after"],edit["before"],edit["count"])
 need(inverse.encode()==original,"whole original cold controller restored")
 prior_launch=json.loads(read(B/"targeted-grad-subset-leaves-draft-v1/native-build-single-owner-v1/root-actual-terminal-and-output-v1.json","431c3401570ace8415ce0aed2041b146a3fec5d61b5906fc7a3963db5930123b"))
 need(prior_launch["original_launch_arguments"]["timeout_seconds"]==3600,"actual original outer cold budget")
 authority(S,"00f854ad2f67443fd7cfadd9a3f3ac0d33ff597262ebe1bd24ce0e932638565a","12cc53550829b9747c83482ae2c4e74a9984cdd23833498970987922850db67c","1a2663ef27e-10ced-a0f3")
 proof=json.loads(read(S/"whole-source-derivation.json","443cbe6484bc74da58739c63fed1e8831d34236b7294060ec0331f4ab61d51c2"))
 source=read(S/"aggregate.hepta",SOURCE);inverse=source
 need(proof["source_sha256"]==SOURCE and proof["functions"]==1270 and len(proof["changed_functions"])==4 and len(proof["added_functions"])==5,"exact independent 4+5 source scope")
 for row in proof["changed_functions"]:
  before=read(Path(row["before"]["path"]),row["before"]["sha256"]);after=read(Path(row["after"]["path"]),row["after"]["sha256"])
  need(len(before)==row["before"]["bytes"] and len(after)==row["after"]["bytes"] and inverse.count(after)==1,"complete function inverse")
  inverse=inverse.replace(after,before,1)
 for row in proof["added_functions"]:
  added=read(Path(row["path"]),row["sha256"]);need(len(added)==row["bytes"] and inverse.count(added)==1,"unique whole added function")
  inverse=inverse.replace(added,b"",1)
 need(inverse==read(Path(proof["parent_path"]),proof["parent_sha256"]),"exact whole parent7de restored")
 support=json.loads(read(S/"complete-support-and-build-derivation.json","cccd3bccc3f22f4cd6f1ad2df3083cf591cc0daf3a162f1d98720ae4b3eac08e"))
 need(len(support["files"])==2 and support["changed_owners_functions"]==["step_impl"] and support["all_other_owner_functions_byte_identical"]is True,"only independent owners step and builder binding")
 for row in support["files"]:
  before=read(Path(row["before"]["path"]),row["before"]["sha256"]);after=read(Path(row["after"]["path"]),row["after"]["sha256"]);restored=after.decode()
  for edit in reversed(row["edits"]):
   need(restored.count(edit["after"])==edit["count"],"whole support inverse occurrence")
   restored=restored.replace(edit["after"],edit["before"],edit["count"])
  need(restored.encode()==before,"entire original support/build restored")
 read(T/"build.py","9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d")
 read(T/"source/units/owners.hepta","867a27b3a86634ea6a873909eb8bc16d5d8027c98c7cb9340376fba51312ec86")
 read(S/"partition.py","72dfb4337b84d810e28d5fa664198200001783d860a230e027906890e20685d4")
 storage=os.statvfs(B);available=storage.f_bavail*storage.f_frsize
 save(O/"complete-source-admission.json",dict(source_sha256=SOURCE,whole_parent_inverse=True,whole_support_and_build_inverse=True,whole_controller_inverse=True,old_global_files_unchanged=True,required_available_bytes=16*(1<<30),actual_available_bytes=available,outer_timeout_seconds=3600,per_native_tool_timeout_seconds=120))
 need(available>=16*(1<<30),"original16GiB cold free-space threshold")
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12),"unchanged isolated CPython3.12 execution")
 O.mkdir(parents=True,exist_ok=False);started=time.monotonic();read(Path(__file__).resolve());admit_complete_derivations()
 old=json.loads(read(C/"report.json","00e630663f42463d55001513b73e3b2bc02c781b28db93e6ca591d6638ed87fd"))
 old_terminal=json.loads(read(C/"authoritative-terminal.json","37ca1e186ca66296940de517695786b7bcfbed207d5f66e70bc811a83f51dac7"))
 old_output=json.loads(read(C/"authoritative-output.json","cec468c6fc04fcc7784c3f95752b145f101d58ee80276f1c51d832de3c99d575"))
 for path,entry in old["input_manifest"].items():need(len(read(Path(path),entry["sha256"]))==entry["bytes"],"every whole original compiler source and ancestor")
 need(old["source_sha256"]==SOURCE and old["units"]==25 and len(old["processes"])==25 and all(p["exit_code"]==0 and not p["timed_out"] and p["timeout_seconds"]==120 for p in old["processes"]),"all25 original compiler executions")
 need(old_terminal["job_id"]=="1a266417e99-10ced-a134" and old_terminal["state"]=="succeeded" and old_terminal["exit_code"]==0 and old_terminal["output_complete"] and not old_terminal["timed_out"] and old_output["stdout"]["eof"] and old_output["stdout"]["next_offset"]==2868 and old_output["stderr"]["eof"] and old_output["stderr"]["next_offset"]==0,"whole original successful compiler authority")
 model=json.loads(read(M/"report.json","94a5b8a2fd58a9d29f9be7bd4dd461a60422c0fbd8178660fd5874a2443be79c"))
 authority(C,"37ca1e186ca66296940de517695786b7bcfbed207d5f66e70bc811a83f51dac7","cec468c6fc04fcc7784c3f95752b145f101d58ee80276f1c51d832de3c99d575","1a266417e99-10ced-a134")
 authority(M,"3cf668aff659fdd9a2176bf3525b943cf260a885edbbd26f96c46299cb66382f","9722d5f2e0c569d9bf092f9d04bbcc10bffe9b680105d2b23eb2720a129f2cbc","1a2664a4dc1-10ced-a1b5")
 for path,entry in model["complete_inputs"].items():need(len(read(Path(path),entry["sha256"]))==entry["bytes"],"every complete same-source fixed model input")
 need(model["functions"]==1270 and model["independent_owners_sha256"]=="eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e" and model["semantic_error_commits"]==4,"exact model support and four original saved-error prefixes")
 classification=model["round_classification"]
 need(model["source_sha256"]==SOURCE and not model["failures"] and len(model["cases"])==250 and classification["actual_recorded_rounds"]==1000 and classification["successful_results_compared_with_original_reference"]==600 and classification["matching_original_failure_phase"]==200 and classification["explicit_unsupported_rejections_not_reference_equivalence"]==200,"independent unchanged full250 model for exact source")
 build,build_raw=load_module(S/"build.py",BUILD_SHA,"saved_error_independent_cold_builder")
 need(build.ROOT==R and build.COMPILER=="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f" and build.LINKER=="761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e" and build.INSPECTOR=="71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92" and build.LIMITS==old["original_limits"],"entire original builder, stack inspector, tools and limits")
 read(COMPILER,build.COMPILER);read(LINKER,build.LINKER);read(R/"tools/stack_budget/inspect_stack.py",build.INSPECTOR)
 manifest_raw=read(C/"source/manifest.json","b340b058a17a13d5682246b3dfd6ac6662bd410eeb6984bd2a39586e089ed105")
 manifest=json.loads(manifest_raw);need(manifest["runtime"]["sha256"]==SOURCE and len(manifest["units"])==25,"whole original source manifest")
 read(C/"source/runtime.hepta",SOURCE)
 for entry in manifest["units"]:read(C/"source"/entry["path"],entry["sha256"])
 write(O/"complete-original-build.py",build_raw);write(O/"complete-original-source-manifest.json",manifest_raw)
 argv=["--manifest",str(C/"source/manifest.json"),"--source-root",str(C/"source"),"--compiler",str(COMPILER),"--linker",str(LINKER),"--output",str(O/"cold")]
 save(O/"invocation.json",dict(independent_build_sha256=BUILD_SHA,original_build_sha256="9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d",argv=argv,per_native_tool_timeout_seconds=120,original_limits=build.LIMITS,objects_reused=False,source_sha256=SOURCE,model_result_is_same_source_only=True,runtime_execution_requested=False))
 print(json.dumps(dict(stage="original-cold-builder-and-fixed-stack-inspector",source_sha256=SOURCE,objects_reused=False)),flush=True)
 result=build.main(argv);need(result==0,"unchanged original cold builder accepted exact source")
 actual=json.loads(read(O/"cold/build.json"))
 need(actual["status"]=="PASS_NATIVE_BUILD_ONLY" and actual["source_sha256"]==SOURCE and actual["functions"]==1270 and len(actual["units"])==25 and not actual["objects_reused"] and not actual["runtime_qualified"] and not actual["result_executable_executed"],"actual build-only qualification boundary")
 expected={p["name"]:p for p in old["processes"]};comparisons=[]
 for unit in actual["units"]:
  name=unit["name"];prior=expected[name]
  need(unit["source_sha256"]==prior["input_sha256"] and unit["object_sha256"]==prior["stdout_sha256"] and unit["object_bytes"]==prior["stdout_bytes"],"independent cold object reproduces complete original object "+name)
  obj=read(O/"cold"/(name+".o"),unit["object_sha256"]);previous=read(C/"objects"/(name+".o"),prior["stdout_sha256"])
  need(obj==previous,"whole physical object equality "+name);comparisons.append(dict(name=name,source_sha256=unit["source_sha256"],object_sha256=sha(obj),bytes=len(obj)))
 image=read(O/"cold/heptatorch",actual["native_sha256"])
 need(len(image)==actual["native_bytes"] and actual["link_exit"]==0 and actual["stack_inspector_sha256"]==build.INSPECTOR,"entire new linked image")
 for path,raw in list(WATCH.items()):need(read(path,sha(raw))==raw,"all source and tool inputs unchanged")
 report=dict(status="PASS_SAVED_EXCEPTION1270_INDEPENDENT_OWNERS_COLD_BUILD_AND_STACK_ONLY",source_sha256=SOURCE,functions=1270,model_cases=250,model_rounds=1000,independent_build_sha256=BUILD_SHA,original_build_sha256="9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d",compiler_sha256=build.COMPILER,linker_sha256=build.LINKER,stack_inspector_sha256=build.INSPECTOR,original_limits=build.LIMITS,actual_build_report_sha256=sha((O/"cold/build.json").read_bytes()),all25_complete_cold_objects_match_prior= True,complete_object_comparisons=comparisons,native_sha256=sha(image),native_bytes=len(image),stack=actual["stack"],all_inputs_unchanged=True,inputs={str(p):dict(bytes=len(raw),sha256=sha(raw))for p,raw in WATCH.items()},runtime_executed=False,native_numerical_qualification=False,whole800_source_seal=False,full_pytorch_rewrite_complete=False,seconds=time.monotonic()-started)
 save(O/"report.json",report);print(json.dumps({k:report[k]for k in ("status","source_sha256","native_sha256","native_bytes","runtime_executed","seconds")}),flush=True)
if __name__=="__main__":
 try:main()
 except BaseException:
  if O.exists() and not (O/"failure.json").exists():save(O/"failure.json",dict(status="FAIL",source_sha256=SOURCE,traceback=traceback.format_exc(),runtime_executed=False))
  raise
