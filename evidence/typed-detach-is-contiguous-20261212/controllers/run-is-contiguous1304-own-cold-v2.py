#!/usr/bin/env python3
"""One independent full cold build for the immutable is_contiguous1304 query."""
from pathlib import Path
import hashlib,importlib.util,json,os,stat,sys,time,traceback
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch"
D=B/"is-contiguous-native-draft-v1";S=D/"source-v1";M=D/"predicate-model-v2";O=D/"native-build-v1"
Q=R/"tools/current_runtime/tensor_is_contiguous_memory_format"
SOURCE="a2138b50cf5c30aaf1277fdbf441fc0f94f813518c9d38313f04d737685e8744"
BUILD="66bc827b9c3450e32f8a7fa6ce3bfbd64d2dd1c4f63ac0c8ef22f5c004f4c07a"
PROJECT="53d5d25a0d2bc5f87545bab71f344f3987efc05ae31ce7b973a52645f5bd0034"
CONTRACT="9f5d78bf677f1bdd1f51e78d4f51dea60a516e912d2c57de560ae28b4af952b7"
COMPILER=Path("/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/stack-module-compiler")
LINKER=Path("/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/generator-session-linker")
WATCH={}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(v,m):
 if not v:raise ValueError(m)
def read(path,pin=None):
 path=Path(path);a=path.lstat();raw=path.read_bytes();z=path.lstat()
 sig=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_nlink,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
 need(path.is_absolute()and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode)and a.st_nlink==1 and sig(a)==sig(z)and len(raw)==a.st_size,"complete stable single-link input "+str(path))
 need(pin is None or sha(raw)==pin,"whole pinned input "+str(path));need(path not in WATCH or WATCH[path]==raw,"unchanged original input")
 WATCH[path]=raw;return raw
def save(name,value):
 p=O/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("x")as f:json.dump(value,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def module(path,pin,name):
 raw=read(path,pin);spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def authority(directory,terminal_sha,output_sha,job):
 st=json.loads(read(directory/"authoritative-terminal.json",terminal_sha));out=json.loads(read(directory/"authoritative-output.json",output_sha))
 need(st["job_id"]==out["job_id"]==job and st["state"]=="succeeded"and st["exit_code"]==0 and st["output_complete"]is True and st["output_durable"]is True and not st["timed_out"]and not st["cancelled"],"same-source complete original authority")
 for k in ("stdout","stderr"):
  v=out[k];raw=bytes.fromhex(v["bytes_hex"])
  need(v["offset"]==0 and v["eof"]is True and v["size"]==v["next_offset"]==len(raw)and raw==v["text"].encode(),"entire original output")
  need(st["log_bytes"][k]["seen"]==st["log_bytes"][k]["stored"]==len(raw)and st["log_synced"][k]is True and st["log_truncated"][k]is False and st["log_errors"][k]is None,"durable uncropped output")
 need(out["stderr"]["size"]==0,"empty actual stderr")
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12),"original isolated CPython3.12")
 O.mkdir(parents=True,exist_ok=False);started=time.monotonic();read(Path(__file__).resolve())
 raw=read(S/"aggregate.hepta",SOURCE);p=module(Q/"project.py",PROJECT,"query_cold_project");read(Q/"source-contract.json",CONTRACT)
 source_proof=p.verify_source(raw,read);parent=p.recover_parent(raw)
 need(sha(parent)=="3b747a4575a14809a43025ceafa3b87330a9b60bd93ea316f493af0901cb9d79","exact full original parent")
 inherited=module(B/"continuation-inputs/derive-retaintrue-math1300-source-v1.py","5def558403a43a50f7dccbf58fc8d961a1788381212089068565a01dcd88b951","query_cold_full_parent_ancestry")
 ancestry=inherited.verify_complete_ancestry(parent,read)
 ancestry_bytes=[]
 def persist_ancestry(value):
  if isinstance(value,bytes):
   name="complete-ancestry-bytes/%04d.hepta"%len(ancestry_bytes);pout=O/name;pout.parent.mkdir(parents=True,exist_ok=True)
   with pout.open("xb")as stream:stream.write(value)
   row=dict(path=name,bytes=len(value),sha256=sha(value));ancestry_bytes.append(row);return row
  if isinstance(value,dict):return {k:persist_ancestry(v)for k,v in value.items()}
  if isinstance(value,list):return [persist_ancestry(v)for v in value]
  return value
 save("complete-parent-ancestry.json",persist_ancestry(ancestry));save("complete-source-admission.json",source_proof)
 sr=json.loads(read(S/"report.json","d422573999b2ec20654a77c715f515cc26ef63154789ec7f916e56d236a2dbf3"))
 need(sr["source_sha256"]==SOURCE and sr["functions"]==1304 and sr["physical_units"]==26 and sr["source_variants"]==11 and sr["source_refusals"]==22 and sr["all_inputs_unchanged"]is True,"complete own source qualification")
 authority(S,"ae72fe0fe1badb05e314ce69c8274ff89626f6b50272e385802dd33d617c6647","1086a1f7eadfe646321ae7e105850dc293d4eae0c7b44e85eb0e25a7dfb5137c","1a2677b0047-10ced-b0ef")
 for directory in (S,M):
  inv=json.loads(read(directory/"input-inventory.json"))
  for path,item in inv.items():need(len(read(Path(path),item["sha256"]))==item["bytes"],"all full original source/model inputs")
 mr=json.loads(read(M/"report.json","6a7eb9778102b643484bab062c4e656a6883c4392456a357763ddd72f9274fa4"))
 need(mr["source_sha256"]==SOURCE and mr["cases"]==2730 and mr["query_calls"]==5460 and mr["success_calls"]==4550 and mr["refusal_calls"]==910 and mr["semantic_refusals"]==5 and mr["successful_predicates_zero_memory_writes"]is True and mr["original_run_AST_unchanged"]is True and not mr["native_executed"],"same source full fixed predicate model")
 need(len(read(M/"results.jsonl",mr["whole_result_sha256"]))==mr["whole_result_bytes"],"all5460 actual modeled comparisons retained")
 authority(M,"116c0adb21ba87c6ad73fb22d6ad3d0858db1cd4b0be57cd0236a50b16d58360","8e9769d37230317d47ed151fe423d3fd95a6e117bbd211b80e3812d4c8efb975","1a267849a80-10ced-b146")
 build=module(S/"build.py",BUILD,"query_original_cold_builder")
 parent_build=read(B/"integrated-retaintrue-math1300-draft-v1/source-v1/build.py",BUILD)
 need(parent_build==read(S/"build.py",BUILD),"entire original builder preserved")
 expected_limits={"source_bytes":1048576,"object_bytes":1048576,"functions":256,"blocks":2560,"blocks_per_function":256,"instructions":8192,"parameters":16,"results":3,"objects":64,"link_bytes":8388608,"stack_path_bytes":8384512,"stack_bytes":8388608,"stack_reserve_bytes":4096}
 need(build.ROOT==R and build.LIMITS==expected_limits,"all original limits unchanged")
 read(COMPILER,build.COMPILER);read(LINKER,build.LINKER);read(R/"tools/stack_budget/inspect_stack.py",build.INSPECTOR)
 manifest=json.loads(read(S/"partition/manifest.json"));need(manifest["runtime"]["sha256"]==SOURCE and len(manifest["units"])==26,"all26 same-source physical units")
 _,_,part=build.check_sources(manifest,S/"partition",read);need(part["functions"]==1304 and part["units_planned"]==26,"original complete partition checker")
 storage=os.statvfs(B);free=storage.f_bavail*storage.f_frsize;need(free>=16*(1<<30),"original16GiB cold threshold")
 argv=["--manifest",str(S/"partition/manifest.json"),"--source-root",str(S/"partition"),"--compiler",str(COMPILER),"--linker",str(LINKER),"--output",str(O/"cold")]
 save("invocation.json",dict(source_sha256=SOURCE,argv=argv,build_sha256=BUILD,original_limits=expected_limits,original_outer_timeout_seconds=3600,per_native_tool_timeout_seconds=120,required_free_bytes=16*(1<<30),actual_free_bytes=free,objects_reused=False,runtime_execution_requested=False))
 print(json.dumps(dict(stage="own-query1304-cold-build",source_sha256=SOURCE,units=26)),flush=True)
 need(build.main(argv)==0,"actual original cold compiler/linker/stack execution")
 report=json.loads(read(O/"cold/build.json"));image=read(O/"cold/heptatorch",report["native_sha256"])
 need(report["status"]=="PASS_NATIVE_BUILD_ONLY"and report["source_sha256"]==SOURCE and report["functions"]==1304 and len(report["units"])==26 and len(image)==report["native_bytes"]and report["link_exit"]==0 and not report["objects_reused"]and not report["runtime_qualified"]and not report["result_executable_executed"],"own cold build only")
 for item in report["units"]:need(len(read(O/"cold"/(item["name"]+".o"),item["object_sha256"]))==item["object_bytes"],"all complete actual physical objects")
 for path,data in list(WATCH.items()):need(read(path,sha(data))==data,"all inputs after cold unchanged")
 save("input-inventory.json",{str(p):dict(bytes=len(x),sha256=sha(x),mode=stat.S_IMODE(p.stat().st_mode))for p,x in WATCH.items()})
 result=dict(status="PASS_IS_CONTIGUOUS1304_OWN_SINGLE_COLD_ONLY",source_sha256=SOURCE,project_sha256=PROJECT,contract_sha256=CONTRACT,functions=1304,units=26,build_report_sha256=sha((O/"cold/build.json").read_bytes()),native_sha256=sha(image),native_bytes=len(image),compiler_sha256=build.COMPILER,linker_sha256=build.LINKER,inspector_sha256=build.INSPECTOR,original_limits=expected_limits,all_inputs_unchanged=True,objects_reused=False,full_parent_byte_ancestry_verified=True,runtime_executed=False,parent_native_qualification_transferred=False,seconds=time.monotonic()-started)
 save("report.json",result);print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":
 try:main()
 except BaseException:
  if O.exists()and not(O/"failure.json").exists():save("failure.json",dict(status="FAIL_QUERY_COLD_BUILD",traceback=traceback.format_exc(),source_sha256=SOURCE))
  raise
