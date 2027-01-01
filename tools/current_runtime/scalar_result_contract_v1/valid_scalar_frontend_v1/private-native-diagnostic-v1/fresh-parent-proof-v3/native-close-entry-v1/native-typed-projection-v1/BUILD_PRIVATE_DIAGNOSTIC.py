#!/usr/bin/env python3
"""Prepare or build one closed private diagnostic under original tool and size caps.
No runtime application, Torch, C++, production registry or Owner operation is run.
"""
import argparse,hashlib,importlib.util,json,os,resource,signal,struct,subprocess,sys,time,traceback
from pathlib import Path
COMMON_PIN={"bytes":17951,"sha256":"28aef3bba3cccb07ffc7d2159a5e7a943c2ba5819a19f9d714487176e96e28e4"}
MODEL_PIN={"bytes":16633,"sha256":"ae65ec4626036808633cbae2a8c707d0e2d93a90abd6440519a581afc877bc0f"}
FRESH_PROOF_PIN={"bytes":10878,"sha256":"ebdb7d60bf701172fde797eb45a46a551b5586c016226a4a02ca6750318873fa"}
NATIVE_ENTRY_PIN={"bytes":13784,"sha256":"ebb31ae5ba891615919e9d6e97fcab979657f449eb592e0f04eb3cc07688dab1"}
NATIVE_ENTRY_FILE="ADMIT_NATIVE_TYPED_PROJECTION.py"
LIVE_PARENT_PIN={"bytes":9358,"sha256":"37e197eccd1c37b1a0a61a9df0615d31aa81a0c3808af5e4681c4641b126dcfe"}
COMPILER={"bytes":729088,"sha256":"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"}
LINKER={"bytes":450560,"sha256":"9bfa0583f822697d54669542fbf3dd0f31893bee145384947a538114b4534322"}
def load_common(root):
 p=root/"COMMON.py";b=p.read_bytes()
 if len(b)!=COMMON_PIN["bytes"]or hashlib.sha256(b).hexdigest()!=COMMON_PIN["sha256"]:raise AssertionError("whole fixed common")
 spec=importlib.util.spec_from_file_location("private_build_common",p);m=importlib.util.module_from_spec(spec);exec(compile(b,str(p),"exec"),m.__dict__);return m
def load_fresh_proof(C,root):
 path=root/"ADMIT_FRESH_PAIR_PROOF.py";raw=C.read(path,FRESH_PROOF_PIN)
 return C.module(raw,path,"fixed_new_pair_proof_custody")
def load_native_entry(C,root):
 path=root/NATIVE_ENTRY_FILE;raw=C.read(path,NATIVE_ENTRY_PIN)
 return C.module(raw,path,"fixed_original_close_native_entry")
def load_live_parent(C,root):
 path=root/"ADMIT_LIVE_CI_PARENT_PROOF.py";raw=C.read(path,LIVE_PARENT_PIN)
 return C.module(raw,path,"fixed_distinct_live_parent_proof")
def admit_parent(C,root,actual,profile):
 if profile=="original-v2":return C.parent_proof(actual)
 if profile=="fresh-pair-proof-v3":return load_fresh_proof(C,root).admit(C,actual)
 C.need(profile=="live-ci-pair-v1","explicit complete parent proof profile")
 return load_live_parent(C,root).admit(C,root,actual)
def admit_model(C,root,result,process):
 C.read(root/"CHECK_PRIVATE_DIAGNOSTIC_SOURCE.py",MODEL_PIN)
 raw=C.read(result/"REPORT.json");report=C.parse(raw);stdout=C.read(process/"stdout.bin");terminal=C.parse(C.read(process/"TERMINAL.json"));request=C.parse(C.read(process/"REQUEST.json"))
 C.need(report==C.parse(stdout)and report["status"]=="PASS_PRIVATE_DIAGNOSTIC_SOURCE_MODELS_ONLY","whole actual private source result")
 C.need(report["actual_executed_controller"]==MODEL_PIN and report["all_inputs_unchanged"]and report["whole_original23_bodies_unchanged"],"actual fixed diagnostic model source")
 C.need(report["source"]=={k:C.PINS["DIAGNOSTIC_AGGREGATE.hepta"][k]for k in("bytes","sha256")}and report["unit"]=={k:C.PINS["DIAGNOSTIC_UNIT.hepta"][k]for k in("bytes","sha256")},"same exact private source/unit")
 for k,v in {"private_entry_cases":3353,"mutable_read_boundary_cases":77,"actual_semantic_mutants_rejected":10,"CPU_seconds":90,"alarm_seconds":120,"outer_seconds":150,"address_space_bytes":268435456,"nice":19}.items():C.need(report[k]==v,"complete diagnostic source obligations "+k)
 C.need(report["native_executed"]is False and report["Cpp_executed"]is False and report["prior_parent_model_reexecuted"]is False,"diagnostic source-only scope")
 C.need(C.read(process/"stderr.bin")==b"" and terminal["stdout"]==C.pin(stdout)and terminal["stderr"]==C.pin(b""),"actual complete source streams")
 C.need(terminal["exit_code"]==0 and terminal["stdout_EOF"]and terminal["stderr_EOF"]and terminal["process_reaped"]and terminal["process_group_gone"]and not terminal["timed_out"],"actual source child terminal and EOF")
 C.need(terminal["executable_before"]==terminal["executable_after"]==request["executable"]and terminal["aggregate_resource_admission"]is False,"actual source interpreter identity and scope")
 C.need(request["cpu_seconds"]==90 and request["outer_seconds"]==150 and request["address_space_bytes"]==268435456 and request["environment"]=={"PATH":"/usr/bin:/bin","LC_ALL":"C"},"original exact source supervision")
 C.need(request["argv"][1:4]==["-I","-S","-B"]and Path(request["argv"][4]).name=="CHECK_PRIVATE_DIAGNOSTIC_SOURCE.py"and request["argv"][5::2]==["--root","--output"]and len(request["argv"])==9,"complete source child argv")
 C.need(request["launcher"]==dict(bytes=2335,sha256="3258c3f5b50cfe208066e6fc4160816445c833758c3098214310870d890f8c59"),"original actual isolated launcher")
 for name,key in [("ORIGINAL_SOURCE_ADMISSION.json","source_admission"),("COMPLETE_DIRECT_SOURCE_RELATIONS.json","direct_source_semantics"),("COMPLETE_ACTUAL_MUTANTS.json","complete_mutants")]:C.read(result/name,report[key])
 proof=C.complete_gzip(result/"COMPLETE_PROOF.jsonl.gz",report["complete_proof"])
 C.need(proof["kinds"].get("complete_private_case")==3353 and proof["kinds"].get("complete_mutable_read_boundary")==77 and proof["kinds"].get("complete_actual_private_semantic_mutant")==10,"whole private proof row populations")
 C.need(proof["first"]["kind"]=="private_input_and_scope"and proof["first"]["all_inputs"]==C.PINS and proof["last"]["kind"]=="private_scope_and_counts","whole private proof boundaries and input bindings")
 return dict(status="PASS_COMPLETE_PRIVATE_MODEL_CUSTODY",report=C.pin(raw),stdout=C.pin(stdout),terminal=terminal,complete_proof=proof,source_only=True)
def cgroup(C):
 membership=Path("/proc/self/cgroup").read_text();rows=[x.split(":",2)for x in membership.splitlines()if x.startswith("0::")];C.need(len(rows)==1,"actual unified cgroup")
 member=rows[0][2];mounts=[]
 def unescape(s):
  for code,text in (("\\040"," "),("\\011","\t"),("\\012","\n"),("\\134","\\")):s=s.replace(code,text)
  return s
 for line in Path("/proc/self/mountinfo").read_text().splitlines():
  if " - cgroup2 "not in line:continue
  fields=line.split(" - ",1)[0].split();base=unescape(fields[3]);mount=Path(unescape(fields[4]))
  if member==base:relative=""
  elif base=="/":relative=member.lstrip("/")
  elif member.startswith(base.rstrip("/")+"/"):relative=member[len(base):].lstrip("/")
  else:continue
  candidate=mount/relative
  if(candidate/"memory.max").exists():mounts.append(candidate)
 C.need(len(mounts)==1,"unambiguous actual cgroup memory controller")
 path=mounts[0];maximum=(path/"memory.max").read_text();C.need(maximum.strip()=="4294967296","actual aggregate4GiB MemoryMax")
 C.need(os.getpriority(os.PRIO_PROCESS,0)==19,"actual nice19")
 values={}
 for name in("memory.current","memory.peak","memory.events","memory.events.local"):
  p=path/name
  if p.exists():values[name]=p.read_text()
 C.need("memory.events"in values,"complete actual memory events")
 return dict(path=str(path),proc_self_cgroup=membership,memory_max_raw=maximum,values=values,nice=19)
def group_gone(pid):
 try:os.killpg(pid,0);return False
 except ProcessLookupError:return True
def kill_group(pid):
 try:os.killpg(pid,signal.SIGKILL)
 except ProcessLookupError:pass
def run_tool(C,out,name,tool,payload,limit,initial_cgroup):
 C.put(out/(name+".request.bin"),payload);start=time.monotonic();usage=resource.getrusage(resource.RUSAGE_CHILDREN)
 p=None;stdout=b"";stderr=b"";timed=False;failure=None;stdout_EOF=False;stderr_EOF=False;child_cgroup=None
 try:
  p=subprocess.Popen([str(tool)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=out,env={"PATH":""},start_new_session=True)
  child_cgroup=Path("/proc/%d/cgroup"%p.pid).read_text();C.need(child_cgroup==initial_cgroup["proc_self_cgroup"],"native child in exact aggregate cgroup")
  C.need(os.getpriority(os.PRIO_PROCESS,p.pid)==19,"native child nice19")
  try:stdout,stderr=p.communicate(payload,timeout=120);stdout_EOF=stderr_EOF=True
  except subprocess.TimeoutExpired:timed=True;kill_group(p.pid);stdout,stderr=p.communicate(timeout=5);stdout_EOF=stderr_EOF=True
 except BaseException as e:
  failure=dict(type=type(e).__name__,message=str(e))
  if p is not None:
   kill_group(p.pid)
   try:stdout,stderr=p.communicate(timeout=5);stdout_EOF=stderr_EOF=True
   except BaseException as more:
    stdout=getattr(more,"output",None)or stdout;stderr=getattr(more,"stderr",None)or stderr;failure["cleanup_error"]=repr(more)
 finally:
  if p is not None and not group_gone(p.pid):
   kill_group(p.pid);deadline=time.monotonic()+5
   while not group_gone(p.pid)and time.monotonic()<deadline:time.sleep(0.01)
  C.put(out/(name+".stdout"),stdout);C.put(out/(name+".stderr"),stderr)
  after=resource.getrusage(resource.RUSAGE_CHILDREN)
  record=dict(name=name,started=p is not None,pid=None if p is None else p.pid,returncode=None if p is None else p.poll(),elapsed_seconds=time.monotonic()-start,timed_out=timed,original_timeout_seconds=120,stdout=C.pin(stdout),stderr=C.pin(stderr),stdout_EOF=stdout_EOF,stderr_EOF=stderr_EOF,process_reaped=p is not None and p.poll()is not None,process_group_gone=p is not None and group_gone(p.pid),observed_child_cgroup=child_cgroup,input=C.pin(payload),tool=C.pin(C.read(tool)),child_user_cpu_seconds=after.ru_utime-usage.ru_utime,child_system_cpu_seconds=after.ru_stime-usage.ru_stime,failure=failure,output_cap=limit)
  C.emit(out/(name+".PROCESS.json"),record)
 C.need(failure is None and not timed and p is not None and p.returncode==0 and stdout_EOF and stderr_EOF and record["process_reaped"]and record["process_group_gone"]and not stderr,"complete original native tool success and EOF "+name)
 C.need(len(stdout)<=limit,"unchanged native output cap "+name)
 return stdout,record
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--root",type=Path,required=True);ap.add_argument("--parent-actual",type=Path,required=True);ap.add_argument("--diagnostic-model",type=Path,required=True);ap.add_argument("--diagnostic-process",type=Path,required=True);ap.add_argument("--compiler",type=Path,required=True);ap.add_argument("--linker",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);ap.add_argument("--execute-native",action="store_true");ap.add_argument("--parent-proof-profile",choices=("original-v2","fresh-pair-proof-v3","live-ci-pair-v1"),default="original-v2");a=ap.parse_args();C=load_common(a.root)
 C.need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"original inspector assertions enabled")
 C.need(not a.output.exists(),"fresh private build directory");space=os.statvfs(a.root);C.need(space.f_bavail*space.f_frsize>=67108864,"64MiB private diagnostic disk reserve")
 a.output.mkdir(parents=True);started=time.monotonic();self_before=C.read(Path(__file__));report=dict(actual_executed_controller=C.pin(self_before),schema="heptatorch.typemeta-private-one-object-native-diagnostic.v1",status="CHECKING_INPUTS",native_tool_processes=0,objects_compiled_this_stage=0,linker_processes_this_stage=0,source_unit_population=1,complete_source_functions=28,semantic_component_functions=27,application_executed=False,Cpp_executed=False,Torch_executed=False,production_changed=False,runtime_qualified=False,complete64_or_fresh65_qualification=False,aggregate_cgroup_qualified=False,original14_limits=C.LIMITS)
 def save():
  raw=C.enc(report);tmp=a.output/"REPORT.next.json"
  C.put(tmp,raw);os.replace(tmp,a.output/"REPORT.json");C.need(C.read(a.output/"REPORT.json")==raw,"complete build report readback")
 save()
 try:
  if a.execute_native:
   resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_CPU,(1500,1500));signal.signal(signal.SIGALRM,lambda *_:(_ for _ in()).throw(TimeoutError("original1500second private native worker deadline")));signal.alarm(1500)
   initial=cgroup(C);report["cgroup_initial"]=initial;save()
  else:initial=None
  inputs,O,M,T,F,promotion,cpp,source_report=C.sources(a.root)
  report["source_admission"]=C.emit(a.output/"ORIGINAL_SOURCE_ADMISSION.json",source_report)
  native_unit,native_entry_report,native_names=load_native_entry(C,a.root).admit(C,a.root,inputs)
  report["native_entry_source_admission"]=C.emit(a.output/"COMPLETE_NATIVE_ENTRY_SOURCE_ADMISSION.json",native_entry_report)
  parent=admit_parent(C,a.root,a.parent_actual,a.parent_proof_profile)
  report["parent_proof_profile"]=a.parent_proof_profile;report["parent_complete_proof_admission"]=C.emit(a.output/"COMPLETE_PARENT_PROOF_CUSTODY.json",parent)
  model=admit_model(C,a.root,a.diagnostic_model,a.diagnostic_process);report["diagnostic_model_admission"]=C.emit(a.output/"COMPLETE_DIAGNOSTIC_MODEL_CUSTODY.json",model)
  compiler=C.read(a.compiler,COMPILER);linker=C.read(a.linker,LINKER)
  report.update(compiler=COMPILER,linker=LINKER,source=C.pin(inputs["DIAGNOSTIC_AGGREGATE.hepta"]),unit=C.pin(native_unit),original_private_unit=C.pin(inputs["DIAGNOSTIC_UNIT.hepta"]),all_required_prior_complete_proofs_admitted=True)
  if not a.execute_native:
   report.update(status="PASS_PREFLIGHT_NATIVE_NOT_EXECUTED",elapsed_seconds=time.monotonic()-started,all_inputs_unchanged=C.all_inputs(a.root)==inputs)
   C.need(report["all_inputs_unchanged"],"all source bytes unchanged");save();print(json.dumps(report,sort_keys=True),flush=True);return 0
  tools=a.output/"toolchain";tools.mkdir();C.put(tools/"compiler",compiler);C.put(tools/"linker",linker)
  for path in(tools/"compiler",tools/"linker"):path.chmod(0o500)
  unit=native_unit;report["status"]="COMPILING_PRIVATE_UNIT";save()
  obj,cp=run_tool(C,a.output,"compiler",tools/"compiler",unit,C.LIMITS["object_bytes"],initial)
  report["native_tool_processes"]=1;report["objects_compiled_this_stage"]=1;report["compiler_process"]=cp;save()
  C.need(len(obj)>=64 and obj[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<HH",obj,16)==(1,62),"one complete bounded native ELF object")
  I={};exec(compile(inputs["ORIGINAL_INSPECTOR.py"],"<complete-fixed-private-machine-inspector>","exec"),I)
  view=I["inspect"](unit,obj);stack=I["longest"]([view])
  C.need(view["function_count"]==28 and len(view["records"])==28 and not view["imports"]and set(view["exports"])==native_names,"all28 full decoded records/exports and no imports")
  C.need(stack["maximum_path_bytes"]<=C.LIMITS["stack_path_bytes"]and stack["required_stack_bytes"]<=C.LIMITS["stack_bytes"],"unchanged original complete stack limits")
  report["complete_machine"]=C.emit(a.output/"COMPLETE_MACHINE.json",view);report["complete_stack"]=C.emit(a.output/"COMPLETE_STACK.json",stack)
  request=b"HIACGS01"+struct.pack("<3Q",1,4,0)+b"step"+struct.pack("<Q",len(obj))+obj
  C.need(len(request)<=C.LIMITS["link_bytes"],"original complete link request cap")
  report.update(status="LINKING_PRIVATE_IMAGE",object=C.pin(obj),link_request=C.pin(request));save()
  image,lp=run_tool(C,a.output,"link",tools/"linker",request,C.LIMITS["image_bytes"],initial)
  report["native_tool_processes"]=2;report["linker_processes_this_stage"]=1;report["link_process"]=lp;save()
  C.need(len(image)>=64 and image[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<HH",image,16)==(2,62),"complete original linker executable output")
  C.need(C.all_inputs(a.root)==inputs and C.read(a.compiler,COMPILER)==compiler and C.read(a.linker,LINKER)==linker and C.read(tools/"compiler",COMPILER)==compiler and C.read(tools/"linker",LINKER)==linker,"all original source/tool/snapshot bytes unchanged")
  final_unit,final_entry,final_names=load_native_entry(C,a.root).admit(C,a.root,inputs)
  C.need(final_unit==native_unit and final_entry==native_entry_report and final_names==native_names,"entire original-close native source and controls unchanged")
  C.need(C.read(Path(__file__))==self_before,"actual build controller unchanged")
  final=cgroup(C);C.need(final["path"]==initial["path"]and final["proc_self_cgroup"]==initial["proc_self_cgroup"]and final["memory_max_raw"]==initial["memory_max_raw"],"same aggregate cgroup before/after")
  def events(text):return{k:int(v)for k,v in(line.split()for line in text.splitlines())}
  before=events(initial["values"]["memory.events"]);after=events(final["values"]["memory.events"])
  C.need(set(before)==set(after)and all(after[k]>=before[k]for k in before),"complete monotone memory event records")
  C.need(all(after.get(k,0)==before.get(k,0)for k in("oom","oom_kill","oom_group_kill")),"no cgroup OOM event during complete stage")
  if "memory.peak"in final["values"]:C.need(int(final["values"]["memory.peak"])<=4294967296,"complete aggregate peak within original4GiB")
  report.update(status="PASS_PRIVATE_ONE_OBJECT_LINK_AND_ALL28_MACHINE_RECORDS",native=C.pin(image),native_image_path="link.stdout",all_inputs_unchanged=True,cgroup_final=final,cgroup_oom_deltas={k:after.get(k,0)-before.get(k,0)for k in("oom","oom_kill","oom_group_kill")},worker_seconds=1500,outer_seconds_required=1800,aggregate_memory_bytes=4294967296,nice=19,aggregate_cgroup_qualified=True,application_executed=False,runtime_qualified=False,complete64_or_fresh65_qualification=False,elapsed_seconds=time.monotonic()-started)
  save();signal.alarm(0);print(json.dumps(report,sort_keys=True),flush=True);return 0
 except BaseException as e:
  actual_processes=[]
  for name in("compiler","link"):
   p=a.output/(name+".PROCESS.json")
   if p.exists():actual_processes.append(C.parse(C.read(p)))
  report.update(status="BLOCKED_MISSING_REQUIRED_PROOF_OR_INPUT"if isinstance(e,FileNotFoundError)else"FAIL_PRIVATE_NATIVE_DIAGNOSTIC",elapsed_seconds=time.monotonic()-started,error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()),all_actual_native_process_records=actual_processes,native_tool_processes=sum(int(x["started"])for x in actual_processes),aggregate_cgroup_qualified=False)
  save();signal.alarm(0);print(json.dumps(report,sort_keys=True),flush=True);return 1
if __name__=="__main__":raise SystemExit(main())
