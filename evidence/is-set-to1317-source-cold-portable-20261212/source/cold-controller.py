#!/usr/bin/env python3
"""One independent cold build of the exact is_set_to source over combined memory formats."""
from pathlib import Path
import ast, hashlib, importlib.util, json, os, re, stat, sys, time, traceback
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch"
S=B/"is-set-to1317-draft-v1/source-v1"
O=B/"is-set-to1317-draft-v1/native-build-v1"
PARENT=B/"integrated-retaintrue-math1300-draft-v1/source-v1"
SOURCE="f7a9153ac3b0be12eae8c1b540a4ec02581ed69cbba4e7b66ccca32fd6c39a79"
PROJECT="1eb2a4ba3cf9bd12b00b0b62d81024a056dcf3d732981059b11d7a6f6e733a26"
CONTRACT="69c21c550daea48992031e55479f1cb931b426a302b93ec226a253ea35e0503a"
SOURCE_REPORT="ff0d7e8071a63ea7788ce2c5da7768a3e96754b016da162391701f2207f91528"
SOURCE_AUTHORITY="9e7131c5beabc0a5c726b1f43e77cf5caf8e136303aacaaf61553f07ff079381"
BUILD="66bc827b9c3450e32f8a7fa6ce3bfbd64d2dd1c4f63ac0c8ef22f5c004f4c07a"
PARTITION="72dfb4337b84d810e28d5fa664198200001783d860a230e027906890e20685d4"
COMPILER=Path("/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/stack-module-compiler")
LINKER=Path("/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/generator-session-linker")
LIMITS={"source_bytes":1048576,"object_bytes":1048576,"functions":256,"blocks":2560,"blocks_per_function":256,"instructions":8192,"parameters":16,"results":3,"objects":64,"link_bytes":8388608,"stack_path_bytes":8384512,"stack_bytes":8388608,"stack_reserve_bytes":4096}
WATCH={}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,message):
 if not ok:raise ValueError(message)
def read(path,pin=None):
 path=Path(path);a=path.lstat();raw=path.read_bytes();z=path.lstat()
 sig=lambda v:(v.st_dev,v.st_ino,v.st_mode,v.st_nlink,v.st_size,v.st_mtime_ns,v.st_ctime_ns)
 need(path.is_absolute() and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode) and a.st_nlink==1 and sig(a)==sig(z) and len(raw)==a.st_size,"complete stable single-link input "+str(path))
 need(pin is None or sha(raw)==pin,"whole pinned input "+str(path))
 need(path not in WATCH or WATCH[path]==raw,"unchanged entire bound input")
 WATCH[path]=raw;return raw
def output(name,raw):
 path=O/name;path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb") as stream:stream.write(raw)
 need(path.read_bytes()==raw,"whole output bytes")
 return dict(path=name,bytes=len(raw),sha256=sha(raw))
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def save(name,value):return output(name,encoded(value))
def module(path,pin,name):
 raw=read(path,pin);spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def authority(raw):
 a=json.loads(raw)
 def one(k):
  q=a[k];need(not q.get("isError",False),"successful actual source response")
  if q.get("structuredContent") is not None:return q["structuredContent"]
  rows=[v["text"] for v in q["content"] if v["type"]=="text"]
  need(len(rows)==1,"one exact raw authority record");return json.loads(rows[0])
 st,out=one("status"),one("output")
 need(st["job_id"]==out["job_id"]=="1a267dcd191-10ced-b52b" and st["state"]=="succeeded" and st["exit_code"]==0 and st["output_complete"] is True and st["output_durable"] is True and not st["timed_out"] and not st["cancelled"],"actual source construction completed")
 for k in ("stdout","stderr"):
  row=out[k];data=bytes.fromhex(row["bytes_hex"])
  need(row["offset"]==0 and row["eof"] is True and row["size"]==row["next_offset"]==len(data) and row["text"].encode()==data,"whole exact original output")
  need(st["log_bytes"][k]["seen"]==st["log_bytes"][k]["stored"]==len(data) and st["log_synced"][k] is True and st["log_truncated"][k] is False and st["log_errors"][k] is None,"durable original output")
 need(out["stderr"]["size"]==0,"source stderr empty")
 result=json.loads(out["stdout"]["text"])
 need(result["source_sha256"]==SOURCE and sha(read(S/"report.json",SOURCE_REPORT))==SOURCE_REPORT and result["functions"]==1317 and result["native_executed"] is False,"exact source identities")
 return dict(job_id=st["job_id"],source_sha256=SOURCE,whole_source_report_sha256=SOURCE_REPORT,complete_streams=True)

def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12),"isolated unoptimized CPython3.12")
 O.mkdir(parents=True,exist_ok=False);started=time.monotonic();read(Path(__file__).resolve())
 raw=read(S/"aggregate.hepta",SOURCE)
 p=module(S/"project.py",PROJECT,"is_set_to_source_over_memory_formats")
 read(S/"source-contract.json",CONTRACT)
 proof=p.verify_source(raw,read);parent=p.recover_parent(raw);typed=p.recover_typed_parent(raw)
 need(sha(parent)=="3b747a4575a14809a43025ceafa3b87330a9b60bd93ea316f493af0901cb9d79" and sha(typed)=="506b40fa93366bbceeb1f6eaa060e923fa18443ea1bf10d2d91b7233d7ac6672","whole original and typed source inverses")
 need(proof["functions"]==1317 and proof["changed"]==["command","command_argument"] and proof["native_qualification_transferred"] is False,"exact combined source domain")
 sr=json.loads(read(S/"report.json",SOURCE_REPORT))
 need(sr["source_sha256"]==SOURCE and sr["functions"]==1317 and sr["whole_typed1300_inverse"] is True and sr["whole_original1300_inverse"] is True and sr["whole_previous_parent_inverse"] is True and sr["all1312_other_previous_functions_unchanged"] is True and sr["all_inputs_unchanged"] is True,"whole source construction report")
 need(sr["proof"]==proof and proof["all_kernel_complete_bytes_preserved"] is True and proof["changed_previous_functions"]==["command"],"exact complete construction proof")
 need([x["opcode"] for x in proof["all_three_independent_candidates_reconstructed"]]==[143,144,145] and all(x["exact"] is True for x in proof["all_three_independent_candidates_reconstructed"]),"all three complete candidate reconstructions")
 previous=p.recover_previous(raw)
 need(sha(previous)=="95b74ae1bf719b74bbfd4255ce4801382589382a7d447cf5bac48647d40d9cce" and proof["whole_previous_parent_byte_inverse"] is True,"whole previous1313 source inverse")
 actual_source=authority(read(S/"actual-authority-raw-v1.json",SOURCE_AUTHORITY))
 admit=module(B/"continuation-inputs/admit-retaintrue-math1300-source-v1.py","d441018b5e3179889e8b95945077f8b76c804ad0cc2963e7267bdd602ebc6dcb","complete_original1300_source_admission")
 admitted_parent,parent_proof=admit.admit(read)
 need(admitted_parent==parent,"complete original parent source admission")
 save("complete-source-admission.json",proof);save("complete-parent-admission.json",parent_proof);save("actual-source-authority-check.json",actual_source)
 build=module(PARENT/"build.py",BUILD,"unchanged_original_complete_runtime_builder")
 need(build.ROOT==R and build.LIMITS==LIMITS,"whole original compiler and resource limits")
 partition_path=R/"tools/current_runtime/partition.py"
 partition_raw=read(partition_path,PARTITION);tree=ast.parse(partition_raw,filename=str(partition_path))
 functions=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="partition"]
 need(len(functions)==1,"one entire original partition function")
 partition_text=ast.get_source_segment(partition_raw.decode(),functions[0])
 scope={"build":build,"re":re}
 exec(compile(ast.Module(body=functions,type_ignores=[]),str(partition_path),"exec",dont_inherit=True,optimize=0),scope)
 rng=read(PARENT/"partition/units/rng03.hepta",build.SUPPORT["rng03"])
 owners=read(PARENT/"owners.hepta",build.SUPPORT["owners"])
 units=scope["partition"](raw,rng,owners,"issetto1317")
 parsed=build.parse_source(raw)
 need(parsed["functions"]==1317 and 3<=len(units)<=LIMITS["objects"],"complete exact new source partition")
 manifest={"schema":"heptatorch.complete-runtime-source.v1","name":"is-set-to1317-own-cold","runtime":{"path":"runtime.hepta","sha256":SOURCE,**{k:parsed[k] for k in ("functions","blocks","instructions")}},"units":[{"name":name,"path":"units/"+name+".hepta","sha256":sha(data)} for name,data in units]}
 output("partition/runtime.hepta",raw)
 for name,data in units:output("partition/units/"+name+".hepta",data)
 save("partition/manifest.json",manifest)
 runtime,checked_units,summary=build.check_sources(manifest,O/"partition",read)
 need(runtime==raw and len(checked_units)==len(units) and summary["complete_core_bodies_matched"]==1317,"all physical partitions cover whole source exactly")
 save("partition/report.json",dict(status="PASS_ORIGINAL_PARTITION_FUNCTION_AND_SOURCE_CHECK",whole_function_source=partition_text,whole_function_sha256=sha(partition_text.encode()),original_partition_module_sha256=PARTITION,original_builder_sha256=BUILD,partition_module_top_level_executed=False,whole_partition_function_unmodified=True,summary=summary))
 read(COMPILER,build.COMPILER);read(LINKER,build.LINKER);read(R/"tools/stack_budget/inspect_stack.py",build.INSPECTOR)
 space=os.statvfs(B);free=space.f_bavail*space.f_frsize
 need(free>=16*(1<<30),"original16GiB cold free-space threshold")
 argv=["--manifest",str(O/"partition/manifest.json"),"--source-root",str(O/"partition"),"--compiler",str(COMPILER),"--linker",str(LINKER),"--output",str(O/"cold")]
 save("invocation.json",dict(source_sha256=SOURCE,argv=argv,build_sha256=BUILD,original_limits=LIMITS,original_outer_timeout_seconds=3600,per_native_tool_timeout_seconds=120,required_free_bytes=16*(1<<30),actual_free_bytes=free,objects_reused=False,runtime_execution_requested=False))
 print(json.dumps(dict(stage="is-set-to1317-own-cold",source_sha256=SOURCE,units=len(units))),flush=True)
 need(build.main(argv)==0,"actual complete native compiler linker stack checks")
 br=json.loads(read(O/"cold/build.json"));image=read(O/"cold/heptatorch",br["native_sha256"])
 need(br["status"]=="PASS_NATIVE_BUILD_ONLY" and br["source_sha256"]==SOURCE and br["functions"]==1317 and len(br["units"])==len(units) and len(image)==br["native_bytes"] and br["link_exit"]==0 and not br["objects_reused"] and not br["runtime_qualified"] and not br["result_executable_executed"],"actual independent cold build only")
 need(len(br["processes"])==len(units)+1 and all(x["started"] and x["exit_code"]==0 and x["stdout_EOF"] and x["stderr_EOF"] and x["stderr_bytes"]==0 for x in br["processes"]),"all actual compiler and linker processes completed")
 for item in br["units"]:
  need(len(read(O/"cold"/(item["name"]+".o"),item["object_sha256"]))==item["object_bytes"],"all actual native objects rehashed")
 for path,data in list(WATCH.items()):need(read(path,sha(data))==data,"all original and newly bound inputs unchanged after cold")
 save("input-inventory.json",{str(path):dict(bytes=len(data),sha256=sha(data),mode=stat.S_IMODE(path.stat().st_mode)) for path,data in WATCH.items()})
 result=dict(status="PASS_IS_SET_TO1317_OWN_COLD_ONLY",source_sha256=SOURCE,project_sha256=PROJECT,source_contract_sha256=CONTRACT,functions=1317,units=len(units),build_report_sha256=sha((O/"cold/build.json").read_bytes()),native_sha256=sha(image),native_bytes=len(image),compiler_sha256=build.COMPILER,linker_sha256=build.LINKER,inspector_sha256=build.INSPECTOR,original_limits=LIMITS,whole_original_parent_admission=True,whole_previous1313_byte_inverse=True,all_three_independent_candidate_byte_inverses=True,all_inputs_unchanged=True,objects_reused=False,runtime_executed=False,parent_native_qualification_transferred=False,standalone_python_ssa_check_run=False,all_actual_compiler_linker_processes_passed=True,full_rewrite_complete=False,seconds=time.monotonic()-started)
 save("report.json",result);print(json.dumps(result,sort_keys=True),flush=True)

if __name__=="__main__":
 try:main()
 except BaseException:
  if O.exists() and not (O/"failure.json").exists():
   save("failure.json",dict(status="FAIL_IS_SET_TO_COLD_BUILD",traceback=traceback.format_exc(),source_sha256=SOURCE))
  raise
