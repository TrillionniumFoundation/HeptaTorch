#!/usr/bin/env python3
import hashlib
from pathlib import Path
_COMMON=Path(__file__).with_name("COMMON.py")
_RAW=_COMMON.read_bytes()
assert len(_RAW)==13318 and hashlib.sha256(_RAW).hexdigest()=="60ea03a476d0d1625006a4470ba1618adaacc91c7dcac2ac75581ec04bf7a827"
exec(compile(_RAW,str(_COMMON),"exec",dont_inherit=True,optimize=0),globals())
import runpy,traceback
def cgroup(unit):
 raw=Path("/proc/self/cgroup").read_text();rows=raw.splitlines()
 need(len(rows)==1 and rows[0].startswith("0::/"),"real unified cgroup")
 rel=PurePosixPath(rows[0][3:]);need(rel.name==unit+".service"and ".."not in rel.parts,"same exact independent service")
 root=Path("/sys/fs/cgroup").joinpath(*rel.parts[1:]);data={n:(root/n).read_text()for n in("memory.max","memory.current","memory.peak","memory.events","cgroup.procs","cpu.max")}
 need(data["memory.max"].strip()=="4294967296","original aggregate4GiB MemoryMax")
 need(int(data["memory.current"])<=4294967296 and int(data["memory.peak"])<=4294967296,"whole cgroup memory observed within original cap")
 need(data["cpu.max"].split()[0]=="max","original CPU quota remains unlimited")
 need([int(x)for x in data["cgroup.procs"].split()]==[os.getpid()],"only actual stage parent before/after execution")
 events={}
 for line in data["memory.events"].splitlines():
  k,v=line.split();need(k not in events,"unique memory event");events[k]=int(v)
 return{"proc_self_cgroup":raw,"root":str(root),"raw_values":data,"events":events,"pid":os.getpid()}

def alarm(*_):raise TimeoutError("original whole600wall stage")
def main():
 a=args(("stage","unit","run-id","attempt"))
 need(a.stage in("bootstrap","native","machine","paired")and a.attempt=="1"and re.fullmatch("[0-9]+",a.run_id),"one exact first-push independent stage")
 need(a.unit=="heptatorch-rel8v2-D7-"+a.stage+"-"+a.run_id+"-"+a.attempt,"fixed owned stage service")
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,"original interpreter flags")
 need(resource.getrlimit(resource.RLIMIT_CPU)==(-1,-1),"original initial unlimited CPU policy")
 nice=0 if a.stage=="native"else 19;need(os.getpriority(os.PRIO_PROCESS,0)==nice,"original stage nice")
 resource.setrlimit(resource.RLIMIT_AS,(4294967296,4294967296));resource.setrlimit(resource.RLIMIT_CORE,(0,0));signal.signal(signal.SIGALRM,alarm);signal.alarm(600)
 begin=time.monotonic();c0=resource.getrusage(resource.RUSAGE_SELF);ch0=resource.getrusage(resource.RUSAGE_CHILDREN);deadline=begin+600
 out=a.root/a.stage;out.mkdir(parents=True,exist_ok=False)
 r={"schema":"heptatorch.rel8-exact-D7.formal-ci.actual-aggregate-stage.v1","status":"FAIL","stage":a.stage,"head":a.head,"run_id":a.run_id,"attempt":1,"unit":a.unit,"native_application_executed":False,"runtime_qualified":False,"full_PyTorch":False,"original14_limits":LIMITS,"actual_resource_authority":"same systemd service cgroup","compiler_or_linker_called":a.stage in("bootstrap","native")}
 entry=None;context=None;original_report=None
 try:
  before=cgroup(a.unit);put(out/"CGROUP_BEFORE.json",before)
  _,mh=checkout(a);entry,context,_=package(a)
  base=a.root/(a.stage+"-controls");pb,_=read(base/"PREPARE_REPORT.json");prep=parse(pb)
  need(prep["status"]=="PASS_EXACT_SOURCE_AND_COMPLETE_CONTROLLER_BINDINGS"and prep["stage"]==a.stage and prep["head"]==a.head and prep["run_id"]==a.run_id and prep["attempt"]==1 and prep["all_original_inputs_unchanged"]is True,"same actual whole controller preparation")
  same(prep["source"],SOURCE,"exact source");same(prep["profile"],PROFILE,"entire profile");same(prep["original14_limits"],LIMITS,"all14 caps")
  argv=["/usr/bin/python3","-I","-S","-B",str(a.repo/PREFIX/"PREPARE_STAGE.py"),"--repo",str(a.repo),"--root",str(a.root),"--manifest-bytes",str(a.manifest_bytes),"--manifest-sha256",a.manifest_sha256,"--head",a.head,"--stage",a.stage,"--run-id",a.run_id,"--attempt",a.attempt]
  preceding_process(a,"prepare-"+a.stage+"-process",argv,10,15,268435456,"PASS_EXACT_SOURCE_AND_COMPLETE_CONTROLLER_BINDINGS")
  names={"bootstrap":("RUN_BOOTSTRAP.py","bootstrap_runner"),"native":("RUN_NATIVE65.py","native_runner"),"machine":("RUN_MACHINE64.py","machine_adapter"),"paired":("READ_COMPLETE_REL8_RELATION.py","paired_reader")}
  filename,basis_role=names[a.stage];controller=base/filename;raw,row=read(controller,prep["controller"])
  need(prep["controller"]["path"]==str(controller)and prep["argv"][0]==str(controller),"exact current generated control role")
  rb,_=read(base/"COMPLETE_CONTROLLER_RELATION.json",prep["complete_controller_relation"]);relation=parse(rb)
  need(relation["after"]["text"].encode()==raw and relation["entire_inverse_equal"]is True and relation["only_named_identity_constants_in_functions_changed"]is True,"entire executable binding inverse")
  previous=raw.decode()
  for edit in reversed(relation["edits"]):
   need(previous.count(edit["after"])==edit["count"],"complete reverse count");previous=previous.replace(edit["after"],edit["before"])
  need(previous.encode()==role(a,basis_role)[1],"entire exact original algorithm control")
  checked_relation=verify_control(filename,previous,raw.decode(),relation["edits"],prep["function_identity_constant_changes"]);same(checked_relation,relation,"entire controller and exact identity-only function delta")
  for prior in({"bootstrap":(),"native":("bootstrap",),"machine":("bootstrap","native"),"paired":("bootstrap","native","machine")}[a.stage]):prior_stage(a,prior,a.run_id,a.attempt)
  execution_argv=list(prep["argv"]);execution_controller=controller;supervisor_pin=None
  if a.stage=="machine":
   execution_controller=base/"RUN_MACHINE_ONCE.py";sw=read(execution_controller,role(a,"machine_supervisor")[2])[0];supervisor_pin=pin(sw)
   execution_argv=[str(execution_controller),"--cpu","-1","--wall","600","--as-bytes","4294967296","--output",str(a.root/"machine-process"),"--","/usr/bin/python3","-I","-S","-B",str(controller)]
  request={"schema":"heptatorch.rel8-exact-D7.formal-ci.actual-stage-request.v1","stage":a.stage,"head":a.head,"run_id":a.run_id,"attempt":1,"unit":a.unit,"controller":row,"controller_relation":pin(rb),"manifest":mh,"prepare_report":pin(pb),"execution":"original MACHINE supervisor in this service, spawning the unchanged observer in the same cgroup"if a.stage=="machine"else"runpy.run_path in this same actual process","execution_argv":execution_argv,"original_supervisor_pin":supervisor_pin,"original_controller_argv":prep["argv"],"source":SOURCE,"profile":PROFILE,"limits":{"wall":600,"per_native_tool_wall":60 if a.stage=="bootstrap"else 120,"MemoryMax":4294967296,"RLIMIT_AS":4294967296,"RLIMIT_CPU":600 if a.stage=="bootstrap"else None,"nice":nice}}
  put(out/"REQUEST.json",request);put(out/"EXECUTION_STARTED.json",{"controller":row,"pid":os.getpid(),"monotonic_ns":time.monotonic_ns()})
  saved=list(sys.argv);sys.argv=list(execution_argv);rc=0
  try:runpy.run_path(str(execution_controller),run_name="__main__")
  except SystemExit as ex:
   need(ex.code is None or type(ex.code)is int,"actual integer exit code");rc=0 if ex.code is None else ex.code
  finally:sys.argv=saved
  r["exit_code"]=rc
  rp=base/"result/REPORT.json"if a.stage=="machine"else out/"result/REPORT.json";original_report,_=read(rp);observed=parse(original_report)
  need(rc==0,"actual whole controller zero exit")
  statuses={"bootstrap":"PASS_NATIVE_REL8_BOOTSTRAP_COMPONENT","native":"PASS_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC_ONLY","machine":"PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY","paired":"PASS_COMPLETE_PAIRED_REL8_OBJECT_AND_IMAGE_RELATION_ONLY"}
  need(observed["status"]==statuses[a.stage],"entire original stage success")
  if a.stage=="bootstrap":
   need(observed["actual_native_processes"]==observed["native_process_attempts"]==17 and len(observed["processes"])==17 and observed["self_hosted_generation1_equals_generation2"]is True and observed["all_fixed_inputs_physically_unchanged"]is True,"all17 actual original stages and physical sources")
   need(observed["whole_CPU_and_wall_seconds"]==600 and observed["per_process_CPU_and_wall_seconds"]==60 and observed["RLIMIT_AS_bytes"]==4294967296 and observed["elapsed_seconds"]<=600 and observed["all_actual_CPU_seconds_including_parent"]<=600,"original bootstrap budgets")
   for p in observed["processes"]:
    need(p["status"]=="PASS"and p["exit_code"]==0 and p["wait_returned"]is True and p["stdout_EOF"]is True and p["stderr_EOF"]is True and p["actual_resource_pass"]is True and p["process_group_observed_absent"]is True and not p["timed_out"]and p["elapsed_seconds"]<=60 and p["total_CPU_seconds"]<=60,"all17 actual complete terminals and original limits")
   same(short(observed["new_compiler"]),COMPILER,"new actual compiler output");read(out/"result/products/rel8-generation-2-compiler",COMPILER)
  elif a.stage=="native":
   need(observed["exit_code"]==0 and observed["stdout_EOF"]is True and observed["stderr_EOF"]is True and observed["whole_inputs_after_equal"]is True and not observed["cleanup_actions"],"all original65 builder terminal and full inputs")
   need(len(observed["products"]["actual_tool_processes"])==65,"exact fresh65");read(out/"result/cold/heptatorch",IMAGE)
  elif a.stage=="machine":
   need(observed["units_decoded"]==64 and observed["all_inputs_unchanged"]is True and observed["all64_machine_frames_decoded"]is True and observed["whole_stack_longest_path_recomputed"]is True and observed["all14_limits_unchanged"]is True,"complete original64 stack/header/call gates")
  else:
   need(observed["completed_units"]==64 and observed["all128_objects_whole_read"]is True and observed["all_function_symbols_relocations_compared"]is True and observed["all_instructions_compared"]is True and observed["full_two_image_bytes_reconstructed"]is True and observed["all14_limits_unchanged"]is True and observed["all_current_input_physical_versions_unchanged"]is True,"entire paired instructions CFG symbols relocation targets and both images")
   need(observed["counts"]["rel8_replacements"]>0 and observed["counts"]["rel8_replacements"]==observed["counts"]["short_jmp_replacements"]+observed["counts"]["short_je_replacements"]and observed["counts"]["branch_bytes_saved"]==3*observed["counts"]["short_jmp_replacements"]+4*observed["counts"]["short_je_replacements"]and observed["all64_source_imported_call_occurrences"]==27476 and observed["image_saved_bytes"]==131072 and observed["new_image_headroom"]==524288,"entire exact branch-width accounting and fixed source/import/image populations")
  remaining=deadline-time.monotonic();need(remaining>0,"same whole600wall deadline");signal.signal(signal.SIGALRM,alarm);signal.alarm(max(1,int(remaining)))
  entry.recheck(context);recheck();after=cgroup(a.unit);put(out/"CGROUP_AFTER.json",after)
  need(after["root"]==before["root"],"same actual service before and after")
  for key in("max","oom","oom_kill","oom_group_kill"):need(after["events"].get(key,0)==before["events"].get(key,0),"no actual memory cap event "+key)
  expected_cpu=(600,600)if a.stage=="bootstrap"else(-1,-1)
  need(time.monotonic()<=deadline and resource.getrlimit(resource.RLIMIT_CPU)==expected_cpu and os.getpriority(os.PRIO_PROCESS,0)==nice,"same final original resource policy")
  c1=resource.getrusage(resource.RUSAGE_SELF);ch1=resource.getrusage(resource.RUSAGE_CHILDREN)
  r.update(status="PASS_ORIGINAL_STAGE_WITH_ACTUAL_CGROUP",exit_code=0,original_report=pin(original_report),original_report_path=str(rp),preparation=pin(pb),manifest=mh,controller=row,whole_controller_inverse=pin(rb),actual_cgroup_before=before,actual_cgroup_after=after,aggregate_MemoryMax_verified=True,all_final_inputs_unchanged=True,actual_CPU_seconds=(c1.ru_utime-c0.ru_utime)+(c1.ru_stime-c0.ru_stime)+(ch1.ru_utime-ch0.ru_utime)+(ch1.ru_stime-ch0.ru_stime),elapsed_seconds=time.monotonic()-begin,original_observer_conservative_flags_not_rewritten=True,observed_final_RLIMIT_CPU=list(expected_cpu))
 except BaseException as ex:r.update(error_type=type(ex).__name__,error=str(ex),traceback=traceback.format_exc(),elapsed_seconds=time.monotonic()-begin,original_report=pin(original_report)if original_report is not None else None)
 finally:
  signal.alarm(0);put(out/"CI_STAGE_REPORT.json",r);print(json.dumps({"stage":a.stage,"status":r["status"],"report":pin(enc(r))},sort_keys=True),flush=True)
 return 0 if r["status"]=="PASS_ORIGINAL_STAGE_WITH_ACTUAL_CGROUP"else 1
if __name__=="__main__":raise SystemExit(main())
