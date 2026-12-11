#!/usr/bin/env python3
"""Use the unchanged cold builder for the exact single-Owner targeted candidate."""
import hashlib,importlib.util,json,stat,sys,time,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
R=B/"HeptaTorch";T=R/"tools/current_runtime"
O=B/"targeted-grad-subset-leaves-draft-v1/native-build-single-owner-v1"
C=B/"targeted-grad-subset-leaves-draft-v1/compiler-single-owner-v1"
M=B/"targeted-grad-subset-leaves-draft-v1/model-v8-single-owner"
SOURCE="5bc91c0cf280169c5207b4012ee1cc6bc24f0b6b891b9f76d978e8c4e4a2a05b"
BUILD_SHA="9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d"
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
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12),"unchanged isolated CPython3.12 execution")
 O.mkdir(parents=True,exist_ok=False);started=time.monotonic();read(Path(__file__).resolve())
 old=json.loads(read(C/"report.json","d0933684bae41de3f896f41995a0dc3a50a402f947212ff26dc1f0e8557262d4"))
 old_terminal=json.loads(read(C/"authoritative-terminal.json","2ad2fa22a0bfacb032bacb53dd38a64c50040582e411788075374c865027201d"))
 old_output=json.loads(read(C/"authoritative-output.json","f2fb5b89c36c8fbb9ebd4dcee3638c1e869b56baa0d9a776f542f3c5e90e429b"))
 need(old["source_sha256"]==SOURCE and old["units"]==25 and len(old["processes"])==25 and all(p["exit_code"]==0 and not p["timed_out"] and p["timeout_seconds"]==120 for p in old["processes"]),"all25 original compiler executions")
 need(old_terminal["job_id"]=="1a265f61e85-10ced-9bda" and old_terminal["state"]=="succeeded" and old_terminal["exit_code"]==0 and old_terminal["output_complete"] and not old_terminal["timed_out"] and old_output["stdout"]["eof"] and old_output["stdout"]["next_offset"]==2748 and old_output["stderr"]["eof"] and old_output["stderr"]["next_offset"]==0,"whole original successful compiler authority")
 model=json.loads(read(M/"report.json","7222a2eb9d9f06d0d33a7ca05290f51f2dc1bd29b7cea1eae02ec6da05819e1e"))
 read(M/"root-actual-terminal-and-output-v1.json","f98d633841cbb19d15f31465463765a761b0c8f2aff65d5da66cf948ebd16950")
 classification=model["round_classification"]
 need(model["source_sha256"]==SOURCE and not model["failures"] and len(model["cases"])==250 and classification["actual_recorded_rounds"]==1000 and classification["successful_results_compared_with_original_reference"]==507 and classification["matching_original_failure_phase"]==153 and classification["explicit_unsupported_rejections_not_reference_equivalence"]==340,"independent unchanged full250 model for exact source")
 build,build_raw=load_module(T/"build.py",BUILD_SHA,"single_owner_original_cold_builder")
 need(build.ROOT==R and build.COMPILER=="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f" and build.LINKER=="761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e" and build.INSPECTOR=="71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92" and build.LIMITS==old["original_limits"],"entire original builder, stack inspector, tools and limits")
 read(COMPILER,build.COMPILER);read(LINKER,build.LINKER);read(R/"tools/stack_budget/inspect_stack.py",build.INSPECTOR)
 manifest_raw=read(C/"source/manifest.json","dab40d38b857561f28e63b4907548ebcd314e98e6963f9aa96d7e8ac43416f30")
 manifest=json.loads(manifest_raw);need(manifest["runtime"]["sha256"]==SOURCE and len(manifest["units"])==25,"whole original source manifest")
 read(C/"source/runtime.hepta",SOURCE)
 for entry in manifest["units"]:read(C/"source"/entry["path"],entry["sha256"])
 write(O/"complete-original-build.py",build_raw);write(O/"complete-original-source-manifest.json",manifest_raw)
 argv=["--manifest",str(C/"source/manifest.json"),"--source-root",str(C/"source"),"--compiler",str(COMPILER),"--linker",str(LINKER),"--output",str(O/"cold")]
 save(O/"invocation.json",dict(original_build_sha256=BUILD_SHA,argv=argv,per_native_tool_timeout_seconds=120,original_limits=build.LIMITS,objects_reused=False,source_sha256=SOURCE,model_result_is_same_source_only=True,runtime_execution_requested=False))
 print(json.dumps(dict(stage="original-cold-builder-and-fixed-stack-inspector",source_sha256=SOURCE,objects_reused=False)),flush=True)
 result=build.main(argv);need(result==0,"unchanged original cold builder accepted exact source")
 actual=json.loads(read(O/"cold/build.json"))
 need(actual["status"]=="PASS_NATIVE_BUILD_ONLY" and actual["source_sha256"]==SOURCE and actual["functions"]==1251 and len(actual["units"])==25 and not actual["objects_reused"] and not actual["runtime_qualified"] and not actual["result_executable_executed"],"actual build-only qualification boundary")
 expected={p["name"]:p for p in old["processes"]};comparisons=[]
 for unit in actual["units"]:
  name=unit["name"];prior=expected[name]
  need(unit["source_sha256"]==prior["input_sha256"] and unit["object_sha256"]==prior["stdout_sha256"] and unit["object_bytes"]==prior["stdout_bytes"],"independent cold object reproduces complete original object "+name)
  obj=read(O/"cold"/(name+".o"),unit["object_sha256"]);previous=read(C/"objects"/(name+".o"),prior["stdout_sha256"])
  need(obj==previous,"whole physical object equality "+name);comparisons.append(dict(name=name,source_sha256=unit["source_sha256"],object_sha256=sha(obj),bytes=len(obj)))
 image=read(O/"cold/heptatorch",actual["native_sha256"])
 need(len(image)==actual["native_bytes"] and actual["link_exit"]==0 and actual["stack_inspector_sha256"]==build.INSPECTOR,"entire new linked image")
 for path,raw in list(WATCH.items()):need(read(path,sha(raw))==raw,"all source and tool inputs unchanged")
 report=dict(status="PASS_EXACT_SINGLE_OWNER1251_ORIGINAL_COLD_BUILD_AND_STACK_ONLY",source_sha256=SOURCE,functions=1251,model_cases=250,model_rounds=1000,original_build_sha256=BUILD_SHA,compiler_sha256=build.COMPILER,linker_sha256=build.LINKER,stack_inspector_sha256=build.INSPECTOR,original_limits=build.LIMITS,actual_build_report_sha256=sha((O/"cold/build.json").read_bytes()),all25_complete_cold_objects_match_prior= True,complete_object_comparisons=comparisons,native_sha256=sha(image),native_bytes=len(image),stack=actual["stack"],all_inputs_unchanged=True,inputs={str(p):dict(bytes=len(raw),sha256=sha(raw))for p,raw in WATCH.items()},runtime_executed=False,native_numerical_qualification=False,whole800_source_seal=False,full_pytorch_rewrite_complete=False,seconds=time.monotonic()-started)
 save(O/"report.json",report);print(json.dumps({k:report[k]for k in ("status","source_sha256","native_sha256","native_bytes","runtime_executed","seconds")}),flush=True)
if __name__=="__main__":
 try:main()
 except BaseException:
  if O.exists() and not (O/"failure.json").exists():save(O/"failure.json",dict(status="FAIL",source_sha256=SOURCE,traceback=traceback.format_exc(),runtime_executed=False))
  raise
