#!/usr/bin/env python3
import hashlib
from pathlib import Path
_COMMON=Path(__file__).with_name("COMMON.py")
_RAW=_COMMON.read_bytes()
assert len(_RAW)==9492 and hashlib.sha256(_RAW).hexdigest()=='433a0f7f2bde9abcb799ae375d32212087752f81134e8d091bc540c8d8e3c0d3'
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
def alarm(*_):raise TimeoutError("original complete600wall stage")
def main():
 a=args(("stage","unit","run-id","attempt"))
 need(a.stage in("native","machine")and a.attempt=="1"and re.fullmatch("[0-9]+",a.run_id),"one exact first-push original stage")
 need(a.unit=="heptatorch-integrated240d4341-"+a.stage+"-"+a.run_id+"-"+a.attempt,"fixed stage service name")
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,"original interpreter flags")
 need(resource.getrlimit(resource.RLIMIT_CPU)==(-1,-1),"original stage CPU limit unchanged")
 nice=0 if a.stage=="native"else 19
 need(os.getpriority(os.PRIO_PROCESS,0)==nice,"original stage nice")
 resource.setrlimit(resource.RLIMIT_AS,(4294967296,4294967296));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
 signal.signal(signal.SIGALRM,alarm);signal.alarm(600)
 begin=time.monotonic();c0=resource.getrusage(resource.RUSAGE_SELF);ch0=resource.getrusage(resource.RUSAGE_CHILDREN);deadline=begin+600
 out=a.root/a.stage;out.mkdir(parents=True,exist_ok=False)
 report={"schema":"heptatorch.integrated240d4341.full65-ci.actual-aggregate-stage.v1","status":"FAIL","stage":a.stage,"head":a.head,"run_id":a.run_id,"attempt":1,"unit":a.unit,"native_application_executed":False,"runtime_qualified":False,"full_PyTorch":False,"original14_limits":LIMITS,"actual_resource_authority":"same systemd service cgroup","compiler_or_linker_called":a.stage=="native"}
 context=None;entry=None;original_report=None
 try:
  before=cgroup(a.unit);put(out/"CGROUP_BEFORE.json",before)
  manifest,mh=checkout(a);entry,context,_=package(a)
  prepbase=a.root/(a.stage+"-controls");pb,_=read(prepbase/"PREPARE_REPORT.json");prep=parse(pb)
  need(prep["status"]=="PASS_EXACT_SOURCE_AND_COMPLETE_CONTROLLER_BINDINGS"and prep["mode"]==a.stage and prep["all_original_inputs_unchanged"]is True,"actual complete controller preparation")
  same(prep["source"],SOURCE,"same source preparation");same(prep["profile"],PROFILE,"same complete source profile");same(prep["original14_limits"],LIMITS,"same all14 caps")
  preceding_process(a,"prepare-"+a.stage+"-process",["/usr/bin/python3","-I","-S","-B",str(a.repo/PREFIX/"PREPARE_CONTROLS.py"),"--repo",str(a.repo),"--root",str(a.root),"--manifest-bytes",str(a.manifest_bytes),"--manifest-sha256",a.manifest_sha256,"--head",a.head,"--mode",a.stage],10,15,268435456,"PASS_EXACT_SOURCE_AND_COMPLETE_CONTROLLER_BINDINGS")
  filename="RUN_ORIGINAL65.py"if a.stage=="native"else"RUN_MACHINE64.py"
  controller=prepbase/filename;raw,row=read(controller,prep["controller"]);need(prep["controller"]["path"]==str(controller),"exact generated controller path")
  relation_raw,_=read(prepbase/"COMPLETE_CONTROLLER_RELATION.json");relation=parse(relation_raw)
  need(relation["after"]["text"].encode()==raw and relation["entire_inverse_equal"]is True,"whole derived executable and exact inverse")
  previous=raw.decode()
  for edit in reversed(relation["edits"]):
   need(previous.count(edit["after"])==edit["count"],"complete current reverse edit")
   previous=previous.replace(edit["after"],edit["before"])
  old_name="ORIGINAL_NATIVE65.py"if a.stage=="native"else"ORIGINAL_LOCAL_MACHINE64.py"
  old,_=read(a.repo/PREFIX/"frozen"/old_name,FIXED[old_name]);need(previous.encode()==old,"entire original control reproduced")
  request={"schema":"heptatorch.integrated240d4341.full65-ci.actual-stage-request.v1","stage":a.stage,"head":a.head,"run_id":a.run_id,"unit":a.unit,"controller":row,"controller_relation":pin(relation_raw),"manifest":mh,"prepare_report":pin(pb),"execution":"runpy.run_path same actual process","original_controller_argv":[str(controller)],"source":SOURCE,"profile":PROFILE,"limits":{"wall":600,"per_native_tool_wall":120,"MemoryMax":4294967296,"RLIMIT_AS":4294967296,"RLIMIT_CPU":None,"nice":nice}}
  put(out/"REQUEST.json",request);put(out/"EXECUTION_STARTED.json",{"controller":row,"pid":os.getpid(),"monotonic_ns":time.monotonic_ns()})
  saved=list(sys.argv);sys.argv=[str(controller)];rc=0
  try:runpy.run_path(str(controller),run_name="__main__")
  except SystemExit as ex:
   need(ex.code is None or type(ex.code)is int,"actual original integer exit code");rc=0 if ex.code is None else ex.code
  finally:sys.argv=saved
  report["exit_code"]=rc
  rp=a.root/"native/result/REPORT.json"if a.stage=="native"else prepbase/"result/REPORT.json"
  original_report,_=read(rp);observed=parse(original_report)
  need(rc==0,"actual original controller zero exit")
  status="PASS_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC_ONLY"if a.stage=="native"else"PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY"
  need(observed["status"]==status,"complete actual original observer success")
  if a.stage=="native":
   need(observed["exit_code"]==0 and observed["stdout_EOF"]is True and observed["stderr_EOF"]is True and observed["whole_inputs_after_equal"]is True and not observed["cleanup_actions"],"complete builder exit and true doubleEOF")
  else:
   need(observed["units_decoded"]==64 and observed["all_inputs_unchanged"]is True and observed["all64_machine_frames_decoded"]is True and observed["whole_stack_longest_path_recomputed"]is True and observed["all14_limits_unchanged"]is True,"complete original machine and startup gates")
  remaining=deadline-time.monotonic();need(remaining>0,"same original whole stage deadline");signal.signal(signal.SIGALRM,alarm);signal.alarm(max(1,int(remaining)))
  entry.recheck(context);recheck()
  after=cgroup(a.unit);put(out/"CGROUP_AFTER.json",after)
  need(after["root"]==before["root"],"same actual service through terminal")
  for key in("max","oom","oom_kill","oom_group_kill"):need(after["events"].get(key,0)==before["events"].get(key,0),"no actual memory cap event "+key)
  need(time.monotonic()<=deadline and resource.getrlimit(resource.RLIMIT_CPU)==(-1,-1)and os.getpriority(os.PRIO_PROCESS,0)==nice,"same final original deadline and CPU policy")
  c1=resource.getrusage(resource.RUSAGE_SELF);ch1=resource.getrusage(resource.RUSAGE_CHILDREN)
  report.update(status="PASS_ORIGINAL_STAGE_WITH_ACTUAL_CGROUP",exit_code=0,original_report=pin(original_report),preparation=pin(pb),manifest=mh,controller=row,whole_controller_inverse=pin(relation_raw),actual_cgroup_before=before,actual_cgroup_after=after,aggregate_MemoryMax_verified=True,all_final_inputs_unchanged=True,actual_CPU_seconds=(c1.ru_utime-c0.ru_utime)+(c1.ru_stime-c0.ru_stime)+(ch1.ru_utime-ch0.ru_utime)+(ch1.ru_stime-ch0.ru_stime),elapsed_seconds=time.monotonic()-begin,original_observer_conservative_flags_not_rewritten=True)
 except BaseException as ex:report.update(error_type=type(ex).__name__,error=str(ex),traceback=traceback.format_exc(),elapsed_seconds=time.monotonic()-begin,original_report=pin(original_report)if original_report is not None else None)
 finally:
  signal.alarm(0);put(out/"CI_STAGE_REPORT.json",report);print(json.dumps({"stage":a.stage,"status":report["status"],"report":pin(enc(report))},sort_keys=True),flush=True)
 return 0 if report["status"]=="PASS_ORIGINAL_STAGE_WITH_ACTUAL_CGROUP"else 1
if __name__=="__main__":raise SystemExit(main())
