#!/usr/bin/env python3
"""Sample the entire original resource profile around the weighted paired builder."""
import hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE={"bytes":11372821,"sha256":"5d5d7f951cc5193d2f61d491ceaf4f222b0ab7955591badc6b71b9ef2f7d244d"}
PARENT_CONFIG={"bytes":1744,"sha256":"e9c04a9f3c3375245f975cda5b333cd6b0179627ab1624a3dd5cb778a4563a59"}
RESOURCE={"bytes":7709,"sha256":"20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3"}
SUPERVISOR={"bytes":9586,"sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"}
LIMITS={"schema":"heptatorch.f32-triple3410.paired-resource.v1","startup_disk_bytes":8589934592,"disk_reserve_bytes":2147483648,"startup_memory_bytes":3221225472,"memory_reserve_bytes":2147483648,"group_output_cap_bytes":4294967296,"stop_before_group_bytes":3758096384,"sample_interval_seconds":2,"timeout_seconds":3600}
BAD_PROCESS=("timed_out","error","execution_error","resource_violation","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def read(path):
 path=Path(path);a=path.lstat()
 need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),"ordinary complete input "+str(path))
 raw=path.read_bytes();b=path.lstat()
 need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input "+str(path))
 return raw
def save(path,data):
 with Path(path).open("x") as f:f.write(json.dumps(data,sort_keys=True,indent=2,allow_nan=False)+"\n")
def copy(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb") as f:f.write(raw)
 path.chmod(0o644);need(read(path)==raw,"whole copied input")
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated resource controller")
 C=json.load(sys.stdin);os.umask(0o022);out=Path(C["output"]);out.mkdir(parents=True,exist_ok=False)
 report={"schema":"heptatorch.class-index-weighted.saved-geometry3483.sampled-paired-native.v2","status":"FAIL_RETAINED","native_application_executed":False,"Torch_executed":False,"numerical_qualification_transferred":False,"full_pytorch_rewrite_complete":False}
 try:
  need(out.is_absolute() and C["source"]==SOURCE and C["resource_limits"]==LIMITS,"complete published source and original resource profile")
  save(out/"request-config.json",C);inputs={}
  def admit(path,want=None):
   raw=read(path);actual=pin(raw)
   if want is not None:need(actual==want,"entire fixed input "+str(path))
   inputs[str(Path(path).resolve())]=actual;return raw
  admit(__file__,C["wrapper_pin"]);admit(out/"request-config.json")
  driver=HERE/"build.py";admit(driver,C["builder_driver_pin"])
  source_work=Path(C["source_work"]);admit(source_work/"aggregate.hepta",SOURCE)
  source_proof=json.loads(admit(source_work/"source-admission.json",C["source_proof"]))
  need(source_proof["status"]=="PASS_COMPLETE_CLASS_INDEX_WEIGHTED_SOURCE_ONLY" and source_proof["functions"]==3483 and source_proof["all_inputs_unchanged"],"complete actual source proof")
  need(source_proof["proof"]["whole_parent_inverse"] and source_proof["proof"]["all3483_original_SSA_checks"],"complete weighted source inverse and SSA gates")
  original_proof=source_proof["proof"]["complete_original_parent_source_proof"]
  need(original_proof["whole_candidate_to_joint3466_inverse"] and original_proof["whole_candidate_to_class_index3432_inverse"] and original_proof["complete_rankn_and_I64_implementations_retained"],"both complete corrected source inverses")
  old_proof=original_proof["original_joint_source_proof"]
  need(old_proof["whole_candidate_to_joint3444_inverse"] and old_proof["whole_candidate_to_rankn3449_inverse"],"both complete predecessor source inverses")
  for path,want in original_proof["input_files"].items():admit(path,want)
  for name,want in source_proof["source_inputs"].items():admit(HERE/name,want)
  admit(C["parent"],source_proof["proof"]["parent"])
  admit(HERE/"basis-parent3471-config.json",PARENT_CONFIG)
  fixed=json.loads(admit(HERE/"builder-lock.json"))
  for name in ("compiler","linker"):admit(C[name],fixed["tool_pins"][name])
  for relative,want in fixed["builder_pins"].items():admit(Path(C["builder"])/relative,want)
  supervisor=admit(C["supervisor"],SUPERVISOR);resource=admit(HERE/"basis-resource.py",RESOURCE)
  sampler=out/"sampler-repository"
  resource_path=sampler/"tools/ci/common2699_original_groups_v1/resource.py"
  copy(resource_path,resource);copy(sampler/"tests/current_runtime_process.py",supervisor)
  admit(resource_path,RESOURCE);admit(sampler/"tests/current_runtime_process.py",SUPERVISOR)
  spec=importlib.util.spec_from_file_location("joint3471_whole_original_resource",resource_path);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
  need(P.ROOT==sampler and P.ORIGINAL==sampler/"tests/current_runtime_process.py","exact source-based resource root relocation")
  argv=[sys.executable,"-I","-S","-B",str(driver),"--source-work",str(source_work),"--parent",C["parent"],"--builder",C["builder"],"--compiler",C["compiler"],"--linker",C["linker"],"--supervisor",C["supervisor"],"--output",str(out/"build")]
  save(out/"native-request.json",{"argv":argv,"cwd":str(sampler),"timeout_seconds":3600});admit(out/"native-request.json")
  initial=P.observation(Path(C["repository"]),out);save(out/"resource-start.json",{"profile":LIMITS,"actual":initial})
  need(P.violation(initial,LIMITS,startup=True) is None,"all original startup resource bounds")
  save(out/"complete-inputs.json",inputs)
  logs=out/"control";terminal=P.execute(argv,logs,3600,root=Path(C["repository"]),group_output=out,limits=LIMITS)
  save(logs/"terminal.json",terminal);report["process"]=terminal
  for ch in ("stdout","stderr"):
   need(pin(read(logs/("runner."+ch)))=={"bytes":terminal[ch+"_bytes"],"sha256":terminal[ch+"_sha256"]},"complete sampled child stream")
  need(terminal["started"] is True and type(terminal["exit_code"]) is int and terminal["exit_code"]==0 and terminal["stdout_EOF"] is True and terminal["stderr_EOF"] is True and terminal["stderr_bytes"]==0 and not any(terminal.get(k) for k in BAD_PROCESS),"entire original process completion and cleanup")
  need(type(terminal["pid"]) is int and terminal["pid"]>0,"actual positive child PID")
  paired_raw=read(out/"build/report.json");paired=json.loads(paired_raw)
  need(paired["status"]=="PASS_COMPLETE_PAIRED_NATIVE_BUILD" and paired["functions"]==3483 and paired["source"]==SOURCE and paired["complete_products_identical"] and paired["inputs_unchanged"] and paired["native_limits_unchanged"],"both complete actual paired builds")
  need(paired["units"]==30 and paired["products_per_build"]==97,"full original paired product population")
  for phase in paired["processes"]:need(phase["terminal"]["timeout_seconds"]==1200,"unchanged original builder phase timeout")
  resource_raw=read(logs/"resource-report.json");resources=json.loads(resource_raw);final=P.observation(Path(C["repository"]),out)
  need(resources["profile"]==LIMITS and resources["sample_count"]>0 and resources["final_resource_violation"] is None and resources["actual_process_resource_violation"] is None and P.violation(final,LIMITS) is None,"whole original sampled resource gate")
  need(resources["minima"]["disk_free_bytes"]>=LIMITS["disk_reserve_bytes"] and resources["minima"]["memory_available_bytes"]>=LIMITS["memory_reserve_bytes"] and max(resources["peaks"]["group_logical_bytes"],resources["peaks"]["group_allocated_bytes"])<LIMITS["stop_before_group_bytes"],"all original sampled minima and maxima")
  need(resources["complete_original_process_inverse"]["complete_original_file_inverse"] and resources["complete_original_process_inverse"]["original_PID_incarnation_pidfd_cleanup_and_two_stream_EOF_logic_unchanged"],"whole unchanged process cleanup and stream handling")
  for path,want in inputs.items():need(pin(read(path))==want,"whole source and resource input reread")
  report.update(status="PASS_COMPLETE_RESOURCE_OBSERVED_PAIRED_NATIVE_BUILD",source=SOURCE,native=paired["native"],functions=3483,units=30,products_per_build=97,paired_report=pin(paired_raw),resource_report=pin(resource_raw),all_inputs_unchanged=True,complete_input_count=len(inputs),all_original_resource_limits_preserved=True,whole_original_resource_implementation_unchanged=True,whole_original_supervisor_unchanged=True,sample_count=resources["sample_count"],final_resource=final)
 except BaseException:report["error"]=traceback.format_exc()
 save(out/"report.json",report);print(json.dumps({k:report.get(k) for k in ("status","source","native","functions","sample_count","error")}),flush=True)
 return int(report["status"]!="PASS_COMPLETE_RESOURCE_OBSERVED_PAIRED_NATIVE_BUILD")
if __name__=="__main__":raise SystemExit(main())
