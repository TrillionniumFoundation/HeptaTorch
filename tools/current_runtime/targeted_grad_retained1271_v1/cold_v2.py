#!/usr/bin/env python3
"""Cold-build retained bb891271 with exact unchanged owners, tools and original limits."""
import hashlib,importlib.util,json,os,re,stat,sys,time,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
R=B/"HeptaTorch";T=R/"tools/current_runtime"
O=B/"targeted-grad-retained-intermediate-draft-v1/native-build-v2"
C=B/"targeted-grad-retained-intermediate-draft-v1/compiler-v1"
M=B/"targeted-grad-retained-intermediate-draft-v1/model-v1"
S=B/"targeted-grad-retained-intermediate-draft-v1/source-v1"
SOURCE="bb89b53f8ab6352a616a95e233c4c634f4368143cde8c56c736f314e4ba3069c"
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
 original_path=B/"continuation-inputs/run-targeted-saved-exception1270-native-build-v1.py"
 original=read(original_path,"90ebae69d4b47460647ceaed1b3a262e6a0b0039f8c3748c47002f05ea7ebd53")
 current=read(Path(__file__).resolve());d_raw=read(Path(__file__).with_name(Path(__file__).stem+"-derivation.json"));d=json.loads(d_raw)
 need(d["original_sha256"]==sha(original) and d["candidate_sha256"]==sha(current),"exact complete retained cold controller identities")
 inverse=current.decode()
 for edit in reversed(d["edits"]):
  need(inverse.count(edit["after"])==edit["count"],"unique complete retained controller inverse")
  inverse=inverse.replace(edit["after"],edit["before"],edit["count"])
 need(inverse.encode()==original,"entire frozen caff cold controller restored")
 write(O/"complete-parent-cold-controller.py",original);write(O/"complete-controller-derivation.json",d_raw)
 parent,_=load_module(original_path,"90ebae69d4b47460647ceaed1b3a262e6a0b0039f8c3748c47002f05ea7ebd53","retained_cold_complete_parent_source_admission")
 parent.O=O/"parent-source-admission";parent.O.mkdir()
 parent.admit_complete_derivations()
 for path,raw in parent.WATCH.items():need(read(path,sha(raw))==raw,"complete unchanged parent source and support admission")
 authority(S,"81ab96dba6d63f7d192f03b9223474e91aac587b8941dcecdd861b842d08e3e6","f5ff1090482c031f344ce34f54caa1e0e588c9ce7d155346fd98fc3fd9aeb1d8","1a2665a67ed-10ced-a35f")
 proof=json.loads(read(S/"whole-source-derivation.json","2a1d3d0522e8835bd7fa384be7a03c68b9c65437fcf92b5ff743bbe0c7bec0d6"))
 source=read(S/"aggregate.hepta",SOURCE)
 prior=read(S/"complete-parent.hepta","caff4abb69f47397c25aefb282c20825405237261822d2ea79efe329581b474b")
 need(prior==read(parent.S/"aggregate.hepta",parent.SOURCE),"entire actual parent caff source")
 definitions={m[1].decode():m[0] for m in re.finditer(rb"^fn (\w+)\(.*?^end\n",source,re.M|re.S)}
 previous={m[1].decode():m[0] for m in re.finditer(rb"^fn (\w+)\(.*?^end\n",prior,re.M|re.S)}
 changed={r["name"] for r in proof["changed_functions"]};added={r["name"] for r in proof["added_functions"]}
 need(proof["source_sha256"]==SOURCE and proof["parent_sha256"]==parent.SOURCE and len(definitions)==1271 and len(previous)==1270,"exact complete1271 source identity")
 need(changed=={"native_targeted_grad_cone","native_targeted_grad_execute"} and added=={"native_targeted_grad_retained_apply"},"exact retained two changes and one added function")
 need(set(definitions)==set(previous)|added and {n for n in previous if definitions[n]!=previous[n]}==changed,"all original1268 other functions unchanged")
 suffix=b"".join(read(Path(r["path"]),r["sha256"]) for r in sorted(proof["added_functions"],key=lambda r:r["name"]))
 need(source.endswith(suffix) and suffix==definitions["native_targeted_grad_retained_apply"],"complete exact retained wrapper suffix")
 inverse=source[:-len(suffix)]
 for row in reversed(proof["changed_functions"]):
  before=read(Path(row["before"]["path"]),row["before"]["sha256"]);after=read(Path(row["after"]["path"]),row["after"]["sha256"])
  need(before==previous[row["name"]] and after==definitions[row["name"]] and len(before)==row["before"]["bytes"] and len(after)==row["after"]["bytes"],"complete actual changed bodies")
  restored=after.decode()
  for e in reversed(row["edits"]):
   need(restored.count(e["after"])==e["count"],"entire retained body edit inverse");restored=restored.replace(e["after"],e["before"],e["count"])
  need(restored.encode()==before and inverse.count(after)==1,"exact complete before body")
  inverse=inverse.replace(after,before,1)
 need(inverse==prior and len(proof["unchanged"])==1268,"entire frozen caff1270 restored")
 for row in proof["unchanged"]:need(definitions[row["name"]]==previous[row["name"]] and len(definitions[row["name"]])==row["bytes"] and sha(definitions[row["name"]])==row["sha256"],"whole unchanged function census")
 for name,pin in (("owners.hepta","eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"),("build.py",BUILD_SHA),("step_impl.hepta","1dd757c7267dd9e88233a00ab4761592acfef568893175225bffd99682f89171")):
  need(read(S/name,pin)==read(parent.S/name,pin),"whole original support unchanged "+name)
 source_report=json.loads(read(S/"report.json","205a52ef5d622f64436cf8ac418c6b088000ef02b50c76a7d9d87501b44dd914"))
 need(source_report["whole_parent_byte_inverse"]is True and source_report["physical_units"]==25 and source_report["compiler_executed"]is False,"actual source-only report")
 contract=json.loads(read(S/"retained-contract.json","5da61be1f49215b62544e02ef160e2f0e4807fc67d58d5ca64db2a747aff673c"))
 need(contract["source_sha256"]==SOURCE and contract["whole_reference_cases"]==250 and contract["whole_reference_rounds"]==1000 and contract["new_retained_cases"]==50 and contract["new_retained_rounds"]==200 and contract["public_leaf_gradients_unchanged"]is True and contract["original_support_owners_and_step_impl_unchanged"]is True,"exact retained bounded semantic scope")
 inputs=json.loads(read(S/"input-inventory.json","37c2acfc40247afc28f8f081078d1bed6e4de04db763ff7166e98c9fac320595"))
 for path,entry in inputs.items():need(len(read(Path(path),entry["sha256"]))==entry["bytes"],"all complete source generation inputs")
 partition_pin="72dfb4337b84d810e28d5fa664198200001783d860a230e027906890e20685d4"
 need(inputs[str(T/"partition.py")]["sha256"]==partition_pin and read(T/"partition.py",partition_pin)==read(parent.S/"partition.py",partition_pin),"actual recorded original partition input and parent copy; no invented retained source copy")
 read(S/"all-function-ssa.json","418c212f942f247963a3e2a96eadc09959374991dcffbf56bee615042a0825ff")
 read(S/"source-controls.json","4d6c75e0f63da045c719a729921c26f0fc6e0b98dd20e058fcc698a8ab428c26")
 storage=os.statvfs(B);available=storage.f_bavail*storage.f_frsize
 save(O/"complete-source-admission.json",dict(source_sha256=SOURCE,functions=1271,parent_source_sha256=parent.SOURCE,whole_parent_inverse=True,all1268_other_bodies_unchanged=True,whole_support_and_build_inverse=True,whole_controller_inverse=True,parent_source_admission_only=True,parent_native_qualification_transferred=False,old_global_files_unchanged=True,required_available_bytes=16*(1<<30),actual_available_bytes=available,outer_timeout_seconds=3600,per_native_tool_timeout_seconds=120))
 need(available>=16*(1<<30),"original16GiB cold free-space threshold")
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12),"unchanged isolated CPython3.12 execution")
 O.mkdir(parents=True,exist_ok=False);started=time.monotonic();read(Path(__file__).resolve());admit_complete_derivations()
 old=json.loads(read(C/"report.json","646eaddf7324f3fb8453118efe168dac7bf7f73e5589ea93edec5b81e27c5605"))
 old_terminal=json.loads(read(C/"authoritative-terminal.json","ec5b2175bff687a3820bb5f637b5c36270da5d075f60a89d5110ea484567c561"))
 old_output=json.loads(read(C/"authoritative-output.json","06649d880184c49a69bf42727333c3af89765654b19e2b10b4550dc960b6e7d6"))
 for path,entry in old["input_manifest"].items():need(len(read(Path(path),entry["sha256"]))==entry["bytes"],"every whole original compiler source and ancestor")
 need(old["source_sha256"]==SOURCE and old["units"]==25 and len(old["processes"])==25 and all(p["exit_code"]==0 and not p["timed_out"] and p["timeout_seconds"]==120 for p in old["processes"]),"all25 original compiler executions")
 need(old_terminal["job_id"]=="1a26668684b-10ced-a4c5" and old_terminal["state"]=="succeeded" and old_terminal["exit_code"]==0 and old_terminal["output_complete"] and not old_terminal["timed_out"] and old_output["stdout"]["eof"] and old_output["stdout"]["next_offset"]==2783 and old_output["stderr"]["eof"] and old_output["stderr"]["next_offset"]==0,"whole original successful compiler authority")
 model=json.loads(read(M/"report.json","c1414e8023aad72a39438b3a4bd4b7389c6ecc19348941cffe5e47231320b070"))
 authority(C,"ec5b2175bff687a3820bb5f637b5c36270da5d075f60a89d5110ea484567c561","06649d880184c49a69bf42727333c3af89765654b19e2b10b4550dc960b6e7d6","1a26668684b-10ced-a4c5")
 authority(M,"2ad114da4b63c92d720f4c3839defb12fdf0c3d848b9f2b3bb513d0de4f73773","671eaec3b6c2c810d7df4b2ba6b7e642aca97430e484cd573ffd97d131d03b42","1a26665b1b4-10ced-a48c")
 for path,entry in model["complete_inputs"].items():need(len(read(Path(path),entry["sha256"]))==entry["bytes"],"every complete same-source fixed model input")
 need(model["functions"]==1271 and model["independent_owners_sha256"]=="eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e" and model["semantic_error_commits"]==24,"exact model support and 24 recorded retained or Saved-error prefixes")
 classification=model["round_classification"]
 need(model["source_sha256"]==SOURCE and not model["failures"] and len(model["cases"])==250 and classification["actual_recorded_rounds"]==1000 and classification["successful_results_compared_with_original_reference"]==765 and classification["matching_original_failure_phase"]==235 and classification["explicit_unsupported_rejections_not_reference_equivalence"]==0,"independent unchanged full250 model for exact source")
 build,build_raw=load_module(S/"build.py",BUILD_SHA,"saved_error_independent_cold_builder")
 need(build.ROOT==R and build.COMPILER=="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f" and build.LINKER=="761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e" and build.INSPECTOR=="71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92" and build.LIMITS==old["original_limits"],"entire original builder, stack inspector, tools and limits")
 read(COMPILER,build.COMPILER);read(LINKER,build.LINKER);read(R/"tools/stack_budget/inspect_stack.py",build.INSPECTOR)
 manifest_raw=read(C/"source/manifest.json","9318426736a6e79b8b6f64815d754b587584c65a63b5c32dd38d5e41021ea8af")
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
 report=dict(status="PASS_RETAINED1271_INDEPENDENT_OWNERS_COLD_BUILD_AND_STACK_ONLY",source_sha256=SOURCE,functions=1271,model_cases=250,model_rounds=1000,independent_build_sha256=BUILD_SHA,original_build_sha256="9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d",compiler_sha256=build.COMPILER,linker_sha256=build.LINKER,stack_inspector_sha256=build.INSPECTOR,original_limits=build.LIMITS,actual_build_report_sha256=sha((O/"cold/build.json").read_bytes()),all25_complete_cold_objects_match_prior= True,complete_object_comparisons=comparisons,native_sha256=sha(image),native_bytes=len(image),stack=actual["stack"],all_inputs_unchanged=True,inputs={str(p):dict(bytes=len(raw),sha256=sha(raw))for p,raw in WATCH.items()},runtime_executed=False,native_numerical_qualification=False,whole800_source_seal=False,full_pytorch_rewrite_complete=False,seconds=time.monotonic()-started)
 save(O/"report.json",report);print(json.dumps({k:report[k]for k in ("status","source_sha256","native_sha256","native_bytes","runtime_executed","seconds")}),flush=True)
if __name__=="__main__":
 try:main()
 except BaseException:
  if O.exists() and not (O/"failure.json").exists():save(O/"failure.json",dict(status="FAIL",source_sha256=SOURCE,traceback=traceback.format_exc(),runtime_executed=False))
  raise
