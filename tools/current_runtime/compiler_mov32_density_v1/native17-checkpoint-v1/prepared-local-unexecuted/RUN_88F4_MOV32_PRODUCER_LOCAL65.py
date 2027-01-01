#!/usr/bin/env python3
"""New MOV32 producer on the exact original88f4 full65 source; no aggregate cgroup qualification."""
import hashlib,json,os,resource,selectors,signal,stat,struct,subprocess,sys,time,traceback
from pathlib import Path
PACKAGE=Path("/workspace/library-files/heptatorch-execution-cp175/source/materialized-layout-on-control-flow-v1/actual-v1/package")
TOOLS=Path("/workspace/scratch/d5c0a953b5f8/heptatorch-local-cp175/original-artifact-18382311829/native/result/cold/toolchain")
OUT=Path("/workspace/library-files/heptatorch-execution-cp175/source/compact-constant-emitter-v1/native88f4-mov32-producer-v1")
NEW_COMPILER=Path("/workspace/library-files/heptatorch-execution-cp175/source/compact-constant-emitter-v1/native-bootstrap-v1/products/mov32-generation-2-compiler")
NEW_COMPILER_PIN={"bytes":716800,"sha256":"fba16d8bd2f605344ae2f2937fa9af35f7c176ecd0edcd4b7650f98999f9d26d"}
BOOTSTRAP_REPORT=Path("/workspace/library-files/heptatorch-execution-cp175/source/compact-constant-emitter-v1/native-bootstrap-v1/REPORT.json")
BOOTSTRAP_PIN={"bytes":47758,"sha256":"b9f003e9753cf332dcf7c391546864f84c3177106dab73e2d20709a409d33980"}
EXPECTED_PROFILE={"bytes":107174,"sha256":"378cee32b8536f1b519912b9fa0982aa7958dee7a55e96fa2507cfcebc7c97c0"}
SOURCE={"bytes":15863089,"sha256":"88f4da161e3c179e31072d55d199d7c8fec517155cd20f66a85f43c6b8a0ba81"}
LIMITS={"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def fields(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p,w=None):
 p=Path(p);need(not any(x.is_symlink()for x in(p,*p.parents)),"all ordinary input path components")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular unique input")
  b=f.read();z=os.fstat(f.fileno())
 need(fields(a)==fields(z)==fields(p.lstat())and len(b)==a.st_size,"whole unchanged file EOF")
 if w is not None:need(pin(b)=={k:w[k]for k in("bytes","sha256")},"whole fixed identity "+str(p))
 return b,{"path":str(p),**pin(b),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest(),"physical_fields":fields(a)}
def put(p,x):
 b=x if isinstance(x,bytes)else enc(x);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"whole create-only output");f.flush();os.fsync(f.fileno())
 need(read(p)[0]==b,"whole result readback");return read(p)[1]
def limited_child():
 resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_AS,(4294967296,4294967296))
 need(resource.getrlimit(resource.RLIMIT_CPU)==(-1,-1),"original unlimited CPU limit")
 need(os.getpriority(os.PRIO_PROCESS,0)==0,"original native stage nice0")
def inspect_inputs():
 pb,pr=read(PACKAGE/"PROFILE.json",EXPECTED_PROFILE);p=json.loads(pb);watched={pr["path"]:pr}
 need(p["original14_limits"]==LIMITS and p["source_counts"]=={"blocks":44496,"functions":4540,"instructions":210296,"units_planned":64},"fixed full profile and14 caps")
 need(p["original_supervised_gate"]=={"timeout_seconds":600,"memory_max_bytes":4294967296}and p["original_tool_calls"]=={"compiler":64,"linker":1,"per_call_timeout_seconds":120},"unaltered declared original bounds")
 wanted={**p["files"],p["builder"]["path"]:p["builder"],p["stack_inspector"]["path"]:p["stack_inspector"]}
 need(len(wanted)==112 and {x.relative_to(PACKAGE).as_posix()for x in PACKAGE.rglob("*")if x.is_file()}==set(wanted)|{"PROFILE.json"},"all and only113 fixed package members")
 for name,expected in wanted.items():
  need(not Path(name).is_absolute()and ".."not in Path(name).parts,"ordinary package relative path")
  b,row=read(PACKAGE/name,expected);watched[row["path"]]=row
 need(pin(read(PACKAGE/"source82/tools/current_runtime/source/runtime.hepta")[0])==SOURCE,"exact88f4da16 compact source and fixed materialized-layout numerical patch runtime")
 for role,name in(("compiler","stack-module-compiler"),("linker","stack-linker-session")):
  b,row=read(TOOLS/name,p["toolchain"][role]);watched[row["path"]]=row
 nb,nr=read(NEW_COMPILER,NEW_COMPILER_PIN);watched[nr["path"]]=nr
 bb,br=read(BOOTSTRAP_REPORT,BOOTSTRAP_PIN);watched[br["path"]]=br;bootstrap=json.loads(bb)
 need(bootstrap["status"]=="PASS_NATIVE_MOV32_BOOTSTRAP_COMPONENT" and bootstrap["actual_native_processes"]==17 and bootstrap["self_hosted_generation1_equals_generation2"]is True,"new genuine17-process HIA compiler bootstrap")
 need(pin(nb)=={k:bootstrap["new_compiler"][k]for k in("bytes","sha256")} and bootstrap["new_compiler"]["path"]==str(NEW_COMPILER),"exact new compiler role")
 need(all(x["status"]=="PASS" and x["wait_returned"]is True and x["stdout_EOF"]is True and x["stderr_EOF"]is True and x["process_group_observed_absent"]is True and x["actual_resource_pass"]is True for x in bootstrap["processes"]),"all actual original bootstrap process predicates")
 for name,x in bootstrap["inputs_before_after"].items():
  b,row=read(Path(x["path"]),x);f=x["nine_fields"]
  need(row["physical_fields"]==[f[k]for k in("st_dev","st_ino","st_mode","st_uid","st_gid","st_nlink","st_size","st_mtime_ns","st_ctime_ns")],"same complete bootstrap input entity")
  watched[row["path"]]=row
 b,row=read(Path(__file__).resolve());watched[row["path"]]=row
 return p,watched
def audit_products(build):
 need(build["compiler_sha256"]==NEW_COMPILER_PIN["sha256"] and build["linker_sha256"]=="9bfa0583f822697d54669542fbf3dd0f31893bee145384947a538114b4534322","new producer and unchanged original linker roles")
 need(build["status"]=="PASS_NATIVE_BUILD_ONLY"and build["objects_reused"]is False and build["all_inputs_unchanged"]is True,"original fresh complete build result")
 need(build["limits"]==LIMITS and build["source_sha256"]==SOURCE["sha256"]and build["complete_core_bodies_matched"]==4540 and len(build["units"])==64 and len(build["processes"])==65,"all64 original partitions and65 real tool records")
 need(all(build[k]==v for k,v in{"blocks":44496,"functions":4540,"instructions":210296,"units_planned":64}.items()),"exact new profile counts")
 products=[];objects=[]
 for unit,process in zip(build["units"],build["processes"][:64]):
  name=unit["name"];raw,_=read(OUT/"cold"/(name+".hepta"));obj,op=read(OUT/"cold"/(name+".o"));err,ep=read(OUT/"cold"/(name+".stderr"))
  need(process["name"]==name and pin(raw)=={"bytes":process["input_bytes"],"sha256":process["input_sha256"]}and pin(raw)["sha256"]==unit["source_sha256"],"entire actual compiled source")
  need(pin(obj)=={"bytes":process["stdout_bytes"],"sha256":process["stdout_sha256"]}=={"bytes":unit["object_bytes"],"sha256":unit["object_sha256"]}and len(obj)<=LIMITS["object_bytes"],"entire actual object")
  need(obj[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<HH",obj,16)==(1,62)and not err and pin(err)=={"bytes":process["stderr_bytes"],"sha256":process["stderr_sha256"]},"full actual relocatable ELF and stderr")
  objects.append(obj);products.append({"source":pin(raw),"object":op,"stderr":ep,"name":name})
 for p in build["processes"]:
  need(p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and not p.get("timed_out",False)and p["elapsed_seconds"]<=120 and p["stderr_bytes"]==0,"all original65 actual records and120-second bounds")
 req,rp=read(OUT/"cold/link.request.bin")
 need(req==b"HIACGS01"+struct.pack("<3Q",64,4,0)+b"step"+b"".join(struct.pack("<Q",len(x))+x for x in objects)and len(req)<=LIMITS["link_bytes"],"complete original64-object request exact ordered inverse")
 image,ip=read(OUT/"cold/heptatorch");last=build["processes"][-1]
 need(last["name"]=="link"and pin(req)=={"bytes":last["input_bytes"],"sha256":last["input_sha256"]},"actual linker request")
 need(pin(image)=={"bytes":build["native_bytes"],"sha256":build["native_sha256"]}=={"bytes":last["stdout_bytes"],"sha256":last["stdout_sha256"]}and len(image)<=LIMITS["image_bytes"],"entire fresh native image")
 need(image[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<HH",image,16)==(2,62)and not read(OUT/"cold/link.stderr")[0],"actual native ELF target and empty stderr")
 need(build["stack"]["maximum_path_bytes"]<=LIMITS["stack_path_bytes"]and build["stack"]["required_stack_bytes"]<=LIMITS["stack_bytes"],"whole original stack inspector budget")
 for name,w in build["inputs"].items():read(Path(name),w)
 return {"objects":products,"link_request":rp,"image":ip,"actual_tool_processes":build["processes"],"whole_machine_readback":False}
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original isolated assertion-enabled invocation")
 need(not OUT.exists(),"new local execution output identity");OUT.mkdir(parents=True)
 started=time.monotonic();deadline=started+600;child=None;selector=None;streams={};eof={};watched={};cleanup=[]
 report={"schema":"heptatorch.current88f4.mov32-producer.new-local-original65-diagnostic.v1","status":"STARTED","original_wall_seconds":600,"original_per_tool_wall_seconds":120,"requested_memory_bytes":4294967296,"memory_gate":"RLIMIT_AS per-process; actual cgroup unavailable","aggregate_cgroup_enforced":False,"hard_resource_qualification":False,"runtime_qualified":False,"native_application_executed":False,"whole_machine_readback":False,"historical_H_job_completion_claimed":False,"original14_limits":LIMITS,"source":SOURCE}
 def consume(timeout):
  for key,mask in selector.select(timeout):
   raw=os.read(key.fileobj.fileno(),65536)
   if raw:
    need(streams[key.data].tell()+len(raw)<=24*1024*1024,"original bounded stored evidence")
    need(streams[key.data].write(raw)==len(raw),"whole actual builder stream")
   else:eof[key.data]=True;selector.unregister(key.fileobj);key.fileobj.close()
 try:
  profile,watched=inspect_inputs();report["whole_inputs_before"]=watched
  report["new_compiler"]=NEW_COMPILER_PIN;report["new_compiler_bootstrap_report"]=BOOTSTRAP_PIN
  report["unchanged_source_package_legacy_toolchain"]=profile["toolchain"];report["legacy_compiler_qualification_transferred"]=False
  report["local_resources"]={"proc_cgroup":Path("/proc/self/cgroup").read_text(),"cgroup_directory_exists":Path("/sys/fs/cgroup").exists(),"RLIMIT_CPU":list(resource.getrlimit(resource.RLIMIT_CPU)),"nice":os.getpriority(os.PRIO_PROCESS,0),"disk_free_bytes":os.statvfs(OUT).f_bavail*os.statvfs(OUT).f_frsize}
  put(OUT/"PRE_BUILD_INPUT_BINDING.json",report)
  source_root=PACKAGE/"source82/tools/current_runtime/source"
  argv=[sys.executable,"-I","-S","-B",str(PACKAGE/"tools/current_runtime/build.py"),"--manifest",str(source_root/"manifest.json"),"--source-root",str(source_root),"--compiler",str(NEW_COMPILER),"--linker",str(TOOLS/"stack-linker-session"),"--output",str(OUT/"cold")]
  report["argv"]=argv;need(time.monotonic()<deadline,"same aggregate600-second deadline")
  child=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=OUT,env={"PATH":""},start_new_session=True,preexec_fn=limited_child)
  report["pid"]=child.pid;report["proc_stat"]=(Path("/proc")/str(child.pid)/"stat").read_text();report["proc_limits"]=(Path("/proc")/str(child.pid)/"limits").read_text()
  selector=selectors.DefaultSelector()
  for role,pipe in(("stdout",child.stdout),("stderr",child.stderr)):
   os.set_blocking(pipe.fileno(),False);selector.register(pipe,selectors.EVENT_READ,role);streams[role]=(OUT/("builder."+role)).open("xb");eof[role]=False
  while selector.get_map()or child.poll()is None:
   need(time.monotonic()<deadline,"original600-second aggregate deadline")
   consume(min(.05,max(0,deadline-time.monotonic())))
  report["exit_code"]=child.wait();report["stdout_EOF"]=eof.get("stdout",False);report["stderr_EOF"]=eof.get("stderr",False)
  for f in streams.values():f.flush();os.fsync(f.fileno());f.close()
  need(report["exit_code"]==0 and all(eof.values()),"actual builder process and both pipe EOF")
  need(not read(OUT/"builder.stderr")[0],"complete builder stderr empty")
  br,bp=read(OUT/"cold/build.json");build=json.loads(br);report["build"]=bp;report["products"]=audit_products(build)
  for name,w in watched.items():need(read(Path(name),w)[1]==w,"entire input same new physical identity after real build")
  report["whole_inputs_after_equal"]=True
  need(time.monotonic()<=deadline,"same600-second aggregate completion bound")
  report["status"]="PASS_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC_ONLY"
 except BaseException:
  report["status"]="FAIL_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC";report["error"]=traceback.format_exc()
 finally:
  if child is not None and report["status"]!="PASS_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC_ONLY":
   until=min(time.monotonic()+15,deadline+15)
   try:
    try:os.killpg(child.pid,signal.SIGKILL);cleanup.append({"signal":9,"pgid":child.pid})
    except ProcessLookupError:pass
    while selector is not None and selector.get_map()and time.monotonic()<until:consume(min(.02,max(0,until-time.monotonic())))
    report["cleanup_exit_code"]=child.wait(timeout=max(.001,until-time.monotonic()))
   except BaseException:report["cleanup_error"]=traceback.format_exc()
  for f in streams.values():
   if not f.closed:f.flush();os.fsync(f.fileno());f.close()
  if selector is not None:selector.close()
  report["cleanup_actions"]=cleanup;report["stdout_EOF"]=eof.get("stdout",False);report["stderr_EOF"]=eof.get("stderr",False);report["elapsed_seconds"]=time.monotonic()-started
  report["builder_stdout"]=read(OUT/"builder.stdout")[1]if(OUT/"builder.stdout").exists()else None
  report["builder_stderr"]=read(OUT/"builder.stderr")[1]if(OUT/"builder.stderr").exists()else None
  if(OUT/"cold/build.json").exists():report["preserved_build"]=read(OUT/"cold/build.json")[1]
  rp=put(OUT/"REPORT.json",report)
  print(json.dumps({"status":report["status"],"report":rp,"build":report.get("preserved_build"),"image":report.get("products",{}).get("image"),"elapsed_seconds":report["elapsed_seconds"],"error":report.get("error")},sort_keys=True),flush=True)
 return int(report["status"]!="PASS_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC_ONLY")
if __name__=="__main__":raise SystemExit(main())
