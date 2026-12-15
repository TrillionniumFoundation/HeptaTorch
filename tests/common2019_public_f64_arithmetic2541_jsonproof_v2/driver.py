"""Run complete original2541 with actual2019 admission and unchanged physical predicates."""
import argparse,contextlib,fcntl,hashlib,json,shutil,sys,time,traceback,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument("--build-directory",required=True,type=Path)
 parser.add_argument("--expected-build-sha256",required=True)
 parser.add_argument("--expected-stage-sha256",required=True)
 parser.add_argument("--private-prefix",required=True,type=Path)
 parser.add_argument("--copy-manifest",required=True,type=Path)
 parser.add_argument("--output",required=True,type=Path)
 args=parser.parse_args();out=args.output.resolve();out.mkdir(parents=True,exist_ok=False)
 report=dict(schema="heptatorch.public-f642541.complete-current2019.v1",status="FAIL",
  required_original35_group="public_f64_arithmetic",native_executed=False,Torch_executed=False,
  original_cases=2541,original_protocol_controls=82,original_allocation_recoveries=4,
  numerical_predicates_modified=False,original_Owner_predicates_modified=False,
  extra_f64_noAD1124_counted_as_this_original_group=False,full_project_status="HOLD",
  full_pytorch_rewrite_complete=False)
 started=time.monotonic();S=inputs=runner=qualification=None;before=private_before=manifest_raw=None
 bound_before=proof_before=None;lock=None;locked=False;success=False
 try:
  assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
  raw=(ROOT.parent/"derivation.json").read_bytes()
  assert hashlib.sha256(raw).hexdigest()==args.expected_stage_sha256
  expected_stage=json.loads(raw);support_raw=(HERE/"support.py").read_bytes()
  assert hashlib.sha256(support_raw).hexdigest()==expected_stage["files"]["tests/common2019_public_f64_arithmetic2541_jsonproof_v2/support.py"]["sha256"]
  S=types.ModuleType("public2541_complete_support");S.__file__=str(HERE/"support.py")
  exec(compile(support_raw,S.__file__,"exec",dont_inherit=True,optimize=0),S.__dict__)
  S.need(args.expected_build_sha256==S.BUILD_SHA,"exact current2019 build")
  S.need(shutil.disk_usage(out).free>=8*1024**3,"8GiB complete physical evidence budget on actual output filesystem")
  before=S.producers(ROOT);S.dump(out/"producer-before.json",before)
  path=ROOT/"tests/public_f64_arithmetic/run.py";raw=path.read_bytes();S.need(S.sha(raw)==S.RUNNER_SHA,"whole original runner derivation")
  runner=types.ModuleType("public2541_complete_original_runner");runner.__file__=str(path);sys.modules[runner.__name__]=runner
  exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),runner.__dict__)
  inputs=runner.Inputs();inputs.bind(Path(__file__).resolve());inputs.bind(HERE/"support.py")
  inputs.bind(Path(sys.executable).resolve(strict=True))
  stage,inverse=S.verify_stage(ROOT,inputs.bind,args.expected_stage_sha256)
  S.dump(out/"complete-original-run-inverse.json",inverse)
  context=json.loads(inputs.bind(HERE/"context.json"));build=args.build_directory.resolve(strict=True);prefix=args.private_prefix.resolve(strict=True)
  S.need(context["build_directory"]==str(build)and context["build_sha256"]==args.expected_build_sha256
   and context["reference_prefix"]==str(prefix)and context["reference_manifest"]==str(args.copy_manifest.resolve(strict=True)),
   "exact staged native and private-reference paths")
  qualification=S.module(ROOT/"tools/current_runtime/qualification.py","public2541_complete_build",inputs.bind,S.QUALIFICATION_SHA)
  built=qualification.admit_build(build,inputs.bind,args.expected_build_sha256)
  bound_before=built["common2019_complete_binding"];proof_before=runner.source_inverse(built,inputs)
  S.dump(out/"complete-current2019-before.json",bound_before);S.dump(out/"complete-source-before.json",proof_before)
  manifest_raw=inputs.bind(args.copy_manifest.resolve(strict=True),S.MANIFEST_SHA);manifest=json.loads(manifest_raw)
  lock=(prefix/"strict-oracle.lock").open("r+b");fcntl.flock(lock,fcntl.LOCK_SH);locked=True
  private_before=S.private_inventory(prefix,manifest);S.dump(out/"private-before.json",private_before)
  S.need(shutil.disk_usage(out).free>=8*1024**3,"complete evidence budget after full actual preflight")
  supervisor=S.module(ROOT/"tests/current_runtime_process.py","public2541_original_supervisor",inputs.bind,S.SUPERVISOR_SHA)
  def execute(phase,argv,seconds):
   directory=out/(phase+"-execution");directory.mkdir()
   S.dump(directory/"request.json",dict(argv=argv,cwd=str(ROOT),timeout_seconds=seconds))
   with(directory/"console.stdout").open("x")as console,(directory/"console.stderr").open("x")as errors:
    with contextlib.redirect_stdout(console),contextlib.redirect_stderr(errors):
     receipt=supervisor.execute(argv,directory,seconds,cwd=ROOT,mirror_stderr=False)
   S.dump(directory/"process.json",receipt)
   S.process(receipt,argv,directory,inputs,require_success=False)
   return directory,receipt
  reference_dir=out/"reference"
  reference_argv=[str(prefix/"bin/python3.12"),"-B",str(ROOT/"tests/public_f64_arithmetic/reference.py"),"--output",str(reference_dir)]
  reference_execution,reference_process=execute("reference",reference_argv,600)
  report["reference_exit_code"]=reference_process["exit_code"]
  if(reference_dir/"report.json").is_file():
   observed=json.loads(inputs.bind(reference_dir/"report.json"));report["Torch_executed"]=observed.get("Torch_executed")is True
  S.need(reference_process["exit_code"]==0,"actual original600-second reference completed")
  reference=runner.read_reference(reference_dir,reference_execution,inputs)
  S.need(reference["report"]["cases"]==2541,"all actual original2541 Torch observations")
  private_after_reference=S.private_inventory(prefix,manifest);S.dump(out/"private-after-reference.json",private_after_reference)
  S.need(private_after_reference==private_before,"all17482 physical private entities unchanged through fresh reference")
  native_dir=out/"native";native_argv=[sys.executable,"-I","-S","-B",str(path),
   "--build-directory",str(build),"--expected-build-sha256",args.expected_build_sha256,
   "--torch-python",str(prefix/"bin/python3.12"),"--reference-directory",str(reference_dir),
   "--reference-execution",str(reference_execution),"--output",str(native_dir)]
  report["native_executed"]=None
  native_execution,native_process=execute("native",native_argv,3600)
  report["native_coordinator_exit_code"]=native_process["exit_code"]
  actual=json.loads(inputs.bind(native_dir/"report.json"))
  report.update(native_executed=actual.get("native_executed")is True,native_original_status=actual.get("status"),
   native_actual_result_count=len(actual.get("results",[])),native_original_failures=actual.get("failures"))
  S.need(native_process["exit_code"]==0 and actual["status"]=="PASS","complete actual original2541 coordinator")
  domain=S.module(HERE/"domain.py","public2541_complete_observed_domain",inputs.bind)
  physical,scope=domain.qualified_replay(runner,actual,ROOT,build,args.expected_build_sha256,native_dir,inputs)
  S.need(physical==json.loads(inputs.bind(native_dir/"physical-qualification.json")),
   "original main and independent complete qualifier yield identical full results")
  S.need(physical["cases"]==physical["native_sessions"]==2541 and physical["protocol_controls"]==82
   and physical["actual_allocation_refusals"]==physical["identical_request_recoveries"]==4
   and physical["physical_replay"]is True,"complete original numeric/Owner/transaction/resource populations")
  S.dump(out/"complete-original2541-physical-replay.json",physical);S.dump(out/"complete-observed-source-domain.json",scope)
  S.need(actual["source_inverse"]==proof_before,"actual original coordinator used the entire fixed current source relation")
  report.update(tensor_cases=2541,native_sessions=2541,frames=physical["frames"],assertions=physical["assertions"],
   owner_snapshots=physical["owner_snapshots"],protocol_controls=82,actual_allocation_refusals=4,
   identical_request_recoveries=4,complete_original_physical_replay=True,
   reference_sha256=reference["report_sha256"],source_sha256=S.SOURCE_SHA,native_sha256=S.IMAGE_SHA,
   actual_build_sha256=S.BUILD_SHA,complete_native_artifacts=117,actual_reference_cpu="AVX2",actual_reference_threads=1,
   original_reference600_native3600_second_budgets_unchanged=True,required_same_reference_for_future_f64_48=True,
   f64_48_qualification_transferred=False)
  success=True
 except BaseException as error:
  report.update(error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc())
 finally:
  if S is not None and inputs is not None:
   if qualification is not None and bound_before is not None:
    try:
     after_build=qualification.admit_build(args.build_directory.resolve(strict=True),inputs.bind,args.expected_build_sha256)
     bound_after=after_build["common2019_complete_binding"];proof_after=runner.source_inverse(after_build,inputs)
     S.dump(out/"complete-current2019-after.json",bound_after);S.dump(out/"complete-source-after.json",proof_after)
     S.need(bound_after==bound_before and proof_after==proof_before,"all117 artifacts, full recursive ancestry and complete actual/historical source relations unchanged")
     report["complete_current117_artifacts_and_ancestry_before_after_equal"]=True
    except BaseException as error:success=False;report["after_build_error"]=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
   if private_before is not None:
    try:
     private_after=S.private_inventory(args.private_prefix.resolve(strict=True),json.loads(manifest_raw))
     S.dump(out/"private-after.json",private_after)
     S.need(private_after==private_before and inputs.bind(args.copy_manifest.resolve(strict=True),S.MANIFEST_SHA)==manifest_raw,
      "all17482 private entities unchanged after all actual work")
     report["complete_private17482_before_after_equal"]=True
    except BaseException as error:success=False;report["after_private_error"]=str(error)
   if before is not None:
    try:
     after=S.producers(ROOT);S.dump(out/"producer-after.json",after)
     S.need(after==before,"entire staged source population unchanged")
     report["complete_producer_before_after_equal"]=True
    except BaseException as error:success=False;report["after_producer_error"]=str(error)
   try:inputs.recheck();report.update(inputs=inputs.records,all_inputs_unchanged=True)
   except BaseException as error:success=False;report["input_recheck_error"]=str(error)
  if locked:fcntl.flock(lock,fcntl.LOCK_UN)
  if lock is not None:lock.close()
  report["elapsed_seconds"]=time.monotonic()-started
  if success:report["status"]="PASS_COMPLETE_CURRENT2019_ORIGINAL_PUBLIC_F64_ARITHMETIC2541"
  with(out/"report.json").open("x")as f:f.write(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n")
 print(json.dumps({k:report.get(k)for k in("status","tensor_cases","native_sessions","frames","assertions","error","elapsed_seconds")},sort_keys=True),flush=True)
 return 0 if success else 1
if __name__=="__main__":raise SystemExit(main())
