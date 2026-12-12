#!/usr/bin/env python3
"""Build combined1313 in a relocated minimal repository using unchanged native tools."""
import hashlib,json,os,stat,subprocess,sys,time,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";C=B/"continuation-inputs"
S=B/"integrated-memory-formats1313-draft-v1/source-v1"
OLD=B/"integrated-memory-formats1313-draft-v1/native-build-v1/cold"
O=B/"integrated-memory-formats1313-relocatable-build-v1";CHECKOUT=O/"relocated-repository"
PROD=Path("tools/current_runtime/integrated_memory_formats1313_v1")
DERIV=C/"memory-formats1313-portable-build-derivation-v1.json"
DERIV_SHA="270553707b445cf45d8274bca4b9d6886731b9156e11a7b6b294a9eb27e71750"
SOURCE="95b74ae1bf719b74bbfd4255ce4801382589382a7d447cf5bac48647d40d9cce"
IMAGE="2e71410806e012f63962b87922811460915d9f10aa18580ee967ff245ed1d877"
WATCH={}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def need(v,m):
 if not v:raise ValueError(m)
def bind(path,pin=None):
 path=Path(path);a=path.lstat();raw=path.read_bytes();z=path.lstat()
 sig=lambda q:(q.st_dev,q.st_ino,q.st_mode,q.st_nlink,q.st_size,q.st_mtime_ns,q.st_ctime_ns)
 need(path.is_absolute()and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode)and a.st_nlink==1 and sig(a)==sig(z)and len(raw)==a.st_size and(pin is None or sha(raw)==pin),"whole stable original input "+str(path))
 row=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(a.st_mode))
 need(str(path)not in WATCH or WATCH[str(path)]==row,"entire unchanged original input");WATCH[str(path)]=row;return raw
def write(path,raw,mode=0o600):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(raw)
 path.chmod(mode)
def save(name,x):write(O/name,enc(x))
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated original Python with all assertions")
 O.mkdir(exist_ok=False);started=time.monotonic();bind(Path(__file__).resolve())
 deriv=json.loads(bind(DERIV,DERIV_SHA));records=[]
 for row in deriv["files"]:
  old=bind(Path(row["original_path"]),row["original_sha256"]);new=bind(Path(row["staged_path"]),row["derived_sha256"])
  text=new.decode()
  for edit in reversed(row["edits"]):
   need(text.count(edit["after"])==edit["count"],"complete portable inverse occurrence");text=text.replace(edit["after"],edit["before"])
  need(text.encode()==old,"entire original native build/partition module restored")
  write(CHECKOUT/row["git_path"],new)
  records.append(dict(kind=row["kind"],source_sha256=sha(new),original_sha256=sha(old),whole_original_module_inverse=True))
 source_files=[
  (S/"aggregate.hepta",PROD/"aggregate.hepta",SOURCE,0o600),
  (OLD/"owners.hepta",PROD/"owners.hepta","eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e",0o600),
  (OLD/"rng03.hepta",Path("tools/current_runtime/source/units/rng03.hepta"),"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865",0o600),
  (R/"tools/stack_budget/inspect_stack.py",Path("tools/stack_budget/inspect_stack.py"),"71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92",0o600),
  (OLD/"toolchain/stack-module-compiler",Path("toolchain/stack-module-compiler"),"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f",0o700),
  (OLD/"toolchain/stack-linker-session",Path("toolchain/stack-linker-session"),"761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e",0o700),
  (OLD/"build.json",Path("known-build.json"),"45935011405a552542984c55d695d05e34ec7d8fc310f9f4eabdcbc63818a843",0o600)]
 for old,relative,pin,mode in source_files:write(CHECKOUT/relative,bind(old,pin),mode)
 need(not(CHECKOUT/".git").exists(),"minimal source checkout does not borrow parent working tree")
 save("module-inverses.json",records);save("copied-inputs.json",WATCH)
 child = r'''import json,os,runpy,sys
from pathlib import Path
blocked,allowed,log,probe,target=sys.argv[1:6]
args=sys.argv[6:];events=[];denied=[];active=True
prefix=os.path.abspath(sys.base_prefix)
def within(path,root):return path==root or path.startswith(root+os.sep)
def audit(event,args):
 if not active:return
 if event=="import"and (str(args[0])=="torch"or str(args[0]).startswith("torch.")):
  raise PermissionError("reference execution forbidden")
 if event=="open"and args and isinstance(args[0],(str,bytes)):
  text=os.fsdecode(args[0]);path=os.path.abspath(text)
  if within(path,blocked)and not within(path,allowed)and not within(path,prefix):
   denied.append(path);raise PermissionError("original task path forbidden: "+path)
  events.append(path)
sys.addaudithook(audit)
try:
 with open(probe,"rb")as stream:stream.read(1)
except PermissionError:pass
else:raise AssertionError("original physical source access was not denied")
sys.argv=[target]+args
try:runpy.run_path(target,run_name="__main__")
finally:
 active=False
 Path(log).write_text(json.dumps(dict(schema="relocated-python-file-open-audit-v1",blocked_task_root=blocked,allowed_build_root=allowed,python_prefix=prefix,denied=denied,allowed_open_events=events,native_system_calls_traced=False),sort_keys=True,indent=2)+"\n")
'''
 write(O/"isolated-cli-audit.py",child.encode())
 partition_args=["--runtime",str(CHECKOUT/PROD/"aggregate.hepta"),"--name","integrated-memory-formats1313-own-cold","--prefix","memoryformats1313","--expected-build",str(CHECKOUT/"known-build.json"),"--output",str(O/"partition")]
 build_args=["--manifest",str(O/"partition/manifest.json"),"--source-root",str(O/"partition"),"--compiler",str(CHECKOUT/"toolchain/stack-module-compiler"),"--linker",str(CHECKOUT/"toolchain/stack-linker-session"),"--output",str(O/"native")]
 runs=[]
 for label,script,args,timeout in (("partition",CHECKOUT/PROD/"partition_portable.py",partition_args,120),("build",CHECKOUT/PROD/"build_portable.py",build_args,3600)):
  argv=[sys.executable,"-I","-S","-B","-c",child,str(B),str(O),str(O/(label+"-python-file-opens.json")),str(S/"aggregate.hepta"),str(script),*args]
  tick=time.monotonic();process=subprocess.run(argv,cwd=CHECKOUT,env={"PATH":"/usr/bin:/bin","LANG":"C.UTF-8"},stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout,check=False)
  write(O/(label+".stdout"),process.stdout);write(O/(label+".stderr"),process.stderr)
  row=dict(phase=label,argv=argv,exit_code=process.returncode,stdout_bytes=len(process.stdout),stdout_sha256=sha(process.stdout),stderr_bytes=len(process.stderr),stderr_sha256=sha(process.stderr),stdout_EOF=True,stderr_EOF=True,timeout_seconds=timeout,seconds=time.monotonic()-tick)
  runs.append(row);save("actual-cli-processes.json",runs)if len(runs)==2 else save("partition-cli-process.json",row)
  need(process.returncode==0 and not process.stderr,"actual relocated CLI completed "+label)
  observation=json.loads((O/(label+"-python-file-opens.json")).read_bytes())
  need(observation["denied"]==[str(S/"aggregate.hepta")],"only intentional original-source refusal")
  need(all(not(x==str(B)or x.startswith(str(B)+"/"))or x.startswith(str(O)+"/")or x.startswith(observation["python_prefix"]+"/")for x in observation["allowed_open_events"]),"no original task source/tool reads through Python")
  print(json.dumps(dict(phase="relocated-"+label+"-complete",exit_code=process.returncode,stdout_bytes=len(process.stdout),all_original_task_reads_refused=True)),flush=True)
 built=json.loads(bind(O/"native/build.json"));known=json.loads(bind(CHECKOUT/"known-build.json"))
 need(built["status"]=="PASS_NATIVE_BUILD_ONLY"and built["source_sha256"]==SOURCE and built["native_sha256"]==IMAGE and built["functions"]==1313 and len(built["units"])==26 and len(built["processes"])==27 and not built["objects_reused"]and not built["runtime_qualified"]and not built["result_executable_executed"],"actual relocated complete build-only result")
 need(built["limits"]==known["limits"]and built["stack"]==known["stack"]and built["compiler_sha256"]==known["compiler_sha256"]and built["linker_sha256"]==known["linker_sha256"],"unchanged complete stack, tool and resource limits")
 need(str(CHECKOUT/"tools/stack_budget/inspect_stack.py")in built["inputs"]and all(path.startswith(str(O)+"/")for path in built["inputs"]),"all declared native build inputs belong to relocated source tree")
 objects=[]
 for new,old in zip(built["units"],known["units"],strict=True):
  need(new==old,"every deterministic complete object record equals known build")
  name=new["name"];a=bind(O/"native"/(name+".o"),new["object_sha256"]);b=bind(OLD/(name+".o"),old["object_sha256"])
  need(a==b,"every entire relocated native object")
  objects.append(dict(name=name,bytes=len(a),sha256=sha(a),complete_bytes_equal=True))
 image=bind(O/"native/heptatorch",IMAGE);need(image==bind(OLD/"heptatorch",IMAGE),"entire relocated image equals actual known image")
 for process in built["processes"]:
  need(process["started"]and process["exit_code"]==0 and process["stdout_EOF"]and process["stderr_EOF"]and process["stderr_bytes"]==0 and not process.get("timed_out"),"complete actual original native-tool process")
 for path,row in list(WATCH.items()):need(len(bind(Path(path),row["sha256"]))==row["bytes"],"all complete source and expected-result inputs unchanged")
 save("complete-inputs.json",WATCH)
 report=dict(schema="heptatorch.combined1313.relocated-source-native-build.v1",status="PASS_COMBINED1313_RELOCATED_SOURCE_PARTITION_AND_NATIVE_BUILD_ONLY",source_sha256=SOURCE,native_sha256=IMAGE,native_bytes=len(image),functions=1313,physical_units=26,actual_cli_commands=2,native_tool_processes=27,complete_object_comparisons=objects,original_module_byte_inverses=records,declared_build_inputs_within_relocated_tree=True,original_task_input_reads_denied_by_python_audit=True,original_source_refusal_controls=2,native_system_call_file_trace_performed=False,expected_all26_objects_and_whole_image_reproduced=True,original_compiler_linker_stack_and_limits_preserved=True,native_runtime_executed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False,seconds=time.monotonic()-started)
 save("report.json",report)
 print(json.dumps({k:report[k]for k in ("status","source_sha256","native_sha256","functions","physical_units","actual_cli_commands","native_tool_processes","seconds")},sort_keys=True),flush=True)
if __name__=="__main__":
 try:main()
 except BaseException:
  if O.exists()and not(O/"failure.json").exists():save("failure.json",dict(status="FAIL_RELOCATED_BUILD_ONLY",traceback=traceback.format_exc(),native_runtime_executed=False))
  raise
