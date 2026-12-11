#!/usr/bin/env python3
"""Separate pure readback of the original serialized v4 report; never rerun native or Torch."""
import argparse,json,sys,time,traceback,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
GUARD_SHA="fe57bae4491b1bf50b8e749500c9b66492f82edc3f661ad2996e25a968fb53dd"
def main(a):
 import hashlib
 raw=(HERE/"admission.py").read_bytes()
 if hashlib.sha256(raw).hexdigest()!=GUARD_SHA:raise ValueError("exact complete post-reader admission source")
 guard=types.ModuleType("explicit1257_post_reader_admission");guard.__file__=str(HERE/"admission.py");sys.modules[guard.__name__]=guard
 exec(compile(raw,guard.__file__,"exec",dont_inherit=True,optimize=0),guard.__dict__)
 guard.need(sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
  and not sys.flags.optimize and Path.cwd()==guard.ROOT,"unchanged isolated pure CPython3.12 execution")
 out=a.output.absolute();guard.need(not out.exists(),"fresh separate post-reader output");out.mkdir(parents=True)
 started=time.monotonic();watched=guard.Bound();inputs=None
 def save(name,value):
  with(out/name).open("xb")as f:f.write(guard.encode(value))
 try:
  watched.bind(Path(__file__).resolve(),a.expected_reader_sha256)
  contract,original=guard.framework(watched.bind,a.expected_contract_sha256)
  source=json.loads(watched.bind(a.source_directory/"report.json",a.expected_source_report_sha256))
  evidence=json.loads(watched.bind(a.source_directory/"actual-terminal-and-output.json",a.expected_source_authority_sha256))
  streams=guard.authority(evidence,a.expected_source_job_id,"succeeded",0)
  guard.need(source["status"]=="PASS_FROZEN_QUALIFIER_SERIALIZED_POST_READBACK_SOURCE_ONLY"
   and source["contract_sha256"]==a.expected_contract_sha256 and source["reader_sha256"]==a.expected_reader_sha256
   and source["native_executed"]is False and source["Torch_executed"]is False and source["complete800_reexecuted"]is False
   and source["all_inputs_unchanged"]is True and source["whole_original_qualifier_unchanged"]is True
   and source["negative_controls"]==len(source["refusals"]) and source["negative_controls"]>=60,"actual complete post-reader SOURCE gate")
  summary=json.loads(streams["stdout"])
  guard.need(summary==dict(status=source["status"],negative_controls=source["negative_controls"],report_sha256=a.expected_source_report_sha256),
   "entire actual source summary matches original report")
  report=guard.evidence(watched.bind)
  frozen=guard.original_module(original)
  inputs=frozen.Inputs()
  print(json.dumps(dict(stage="fresh-original-source-and-full-465-session-pure",original_job_id=guard.OLD_JOB,
   original_native_report_sha256=guard.REPORT_SHA,original_qualifier_sha256=guard.RUN_SHA)),flush=True)
  proof=frozen.qualify(report,frozen.ROOT,guard.BUILD,guard.BUILD_SHA,guard.NATIVE,inputs,False)
  inputs.finish()
  guard.need(proof["cases"]==462 and proof["native_sessions"]==465 and proof["actual_autograd_cases"]==243
   and proof["additional_protocol_controls"]==37 and proof["additional_allocation_recoveries"]==3
   and proof["frames"]==12108 and proof["assertions"]==48630 and proof["owner_snapshots"]==3609 and proof["mapping_snapshots"]==30
   and proof["physical_replay"]is True and proof["native_executed_by_qualifier"]is False
   and proof["Torch_executed_by_qualifier"]is False and proof["complete_ci_admission"]is True
   and proof["original_installation_checks"]==proof["original_installation_checks_passed"]==11
   and proof["installed_wheel_members_verified"]==12567,"complete unchanged physical numerical and custody predicates")
  for key in("runtime_fixture_identity","runtime_custody_identity","source_input_sharing"):
   guard.need(proof[key]==report[key],"entire original and pure identity "+key)
  for record in(report["source_input_diagnostics"],proof["source_input_diagnostics"]):
   guard.need(record["closed"]is True and record["input_nodes_executed"]==48
    and record["source_verifications_actually_executed"]==56 and record["source_proof_cache_used"]is False
    and record["cross_profile_cache_used"]is False,"complete source computations have no accepted proof cache")
  watched.finish()
  guard.need(guard.encode(report)==watched.bind(guard.NATIVE/"report.json",guard.REPORT_SHA),
   "entire original serialized report remained unchanged")
  save("physical-qualification.json",proof);save("read-inputs.json",inputs.files);save("admission-inputs.json",watched.files)
  seconds=time.monotonic()-started;guard.need(seconds<1800,"separate pure original1800 budget")
  result=dict(schema="heptatorch.logsoftmax1257.separate-post-native-pure-result.v1",
   status="PASS_ORIGINAL462_AND_THREE_RESOURCE_COMPLETE_POST_NATIVE_PURE_ONLY",
   source_sha256=guard.SOURCE,functions=1257,native_sha256=guard.IMAGE,build_sha256=guard.BUILD_SHA,
   original_runtime_contract_sha256=guard.RUNTIME_CONTRACT,post_reader_contract_sha256=a.expected_contract_sha256,
   original_run_sha256=guard.RUN_SHA,post_reader_sha256=a.expected_reader_sha256,
   original_native_report_sha256=guard.REPORT_SHA,original_failed_integrated_job_id=guard.OLD_JOB,
   original_failed_integrated_job_reclassified=False,original_integrated_1800_gate_pass_claimed=False,
   separate_post_readback_performed=True,separate_post_readback_timeout_seconds=1800,elapsed_seconds=seconds,
   cases=462,native_sessions=465,actual_autograd_cases=243,protocol_controls=37,allocation_recoveries=3,
   frames=12108,owner_snapshots=3609,mapping_snapshots=30,assertions=48630,
   complete_original_qualifier_and_all_comparators_unchanged=True,
   complete_actual_report_JSON_bytes_unchanged=True,all_source_inputs_unchanged=True,
   complete_fresh_original800_source_recomputed=True,source_proof_acceptance_cached=False,
   native_executed=False,Torch_executed=False,compiler_executed=False,new_cold_started=False,
   physical_qualification_sha256=guard.sha((out/"physical-qualification.json").read_bytes()),
   read_inputs_sha256=guard.sha((out/"read-inputs.json").read_bytes()),admission_inputs_sha256=guard.sha((out/"admission-inputs.json").read_bytes()),
   original_source_gate_job_id=a.expected_source_job_id,original_source_report_sha256=a.expected_source_report_sha256)
  save("report.json",result);print(json.dumps(dict(status=result["status"],cases=462,native_sessions=465,
   frames=12108,report_sha256=guard.sha((out/"report.json").read_bytes())),sort_keys=True),flush=True);return 0
 except BaseException as e:
  save("failure.json",dict(status="FAIL_SEPARATE_POST_NATIVE_PURE",type=type(e).__name__,message=str(e),traceback=traceback.format_exc(),
   old_failed_integrated_job_reclassified=False,native_reexecuted=False,Torch_executed=False,elapsed_seconds=time.monotonic()-started))
  raise
if __name__=="__main__":
 ap=argparse.ArgumentParser(description=__doc__)
 for name in("output","source-directory"):ap.add_argument("--"+name,type=Path,required=True)
 for name in("expected-reader-sha256","expected-contract-sha256","expected-source-report-sha256","expected-source-authority-sha256","expected-source-job-id"):
  ap.add_argument("--"+name,required=True)
 raise SystemExit(main(ap.parse_args()))
