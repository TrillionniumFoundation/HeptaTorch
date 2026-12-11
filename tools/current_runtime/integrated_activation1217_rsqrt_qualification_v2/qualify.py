#!/usr/bin/env python3
"""All13276 original Rsqrt inputs and42 lifecycle roles on one independently admitted image."""
import argparse,fcntl,gc,importlib.util,json,math,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
BATCH=16
spec=importlib.util.spec_from_file_location("rsqrt_native_common",HERE/"common.py")
common=importlib.util.module_from_spec(spec)
exec(compile((HERE/"common.py").read_bytes(),str(HERE/"common.py"),"exec",dont_inherit=True,optimize=0),common.__dict__)
def admit(args):
 common.runtime_guard()
 common.need(common.sha((HERE/"qualify.py").read_bytes())==args.expected_qualifier_sha256,"whole externally pinned producer")
 common.need(common.sha((HERE/"source-contract.json").read_bytes())==args.expected_source_contract_sha256,"whole source admission")
 contract=json.loads((HERE/"source-contract.json").read_bytes());frozen=common.input_contract()
 common.need(contract["local_inputs"]["qualify.py"]==args.expected_qualifier_sha256,"actual sealed producer")
 args.output.mkdir(parents=True,exist_ok=False);cache=args.output/"NO_BYTECODE_CACHE";sys.pycache_prefix=str(cache)
 project=common.load(HERE/"project.py","rsqrt_native_source_bridge",contract["local_inputs"]["project.py"])
 strict=common.load(ROOT/"tools/current_runtime/parameterized_elu_layout_f32/qualify.py","rsqrt_strict_reference",common.STRICT)
 q=common.load(ROOT/"tools/current_runtime/empty_saved_view_lifetime/qualify.py","rsqrt_complete_capture",common.HELPERS)
 ctx=q.helpers();custody=common.load(ROOT/"tests/pinned_reference_custody.py","rsqrt_wheel_custody",common.CUSTODY)
 cases=common.load(HERE/"cases.py","rsqrt_original_cases",contract["local_inputs"]["cases.py"])
 gate=common.load(HERE/"gate.py","rsqrt_complete_native_predicates",contract["local_inputs"]["gate.py"])
 reference=common.load(HERE/"reference.py","rsqrt_original_reference_observer",contract["local_inputs"]["reference.py"])
 frozen_reader=common.load(HERE/"frozen_reference.py","rsqrt_complete_frozen_reference",contract["local_inputs"]["frozen_reference.py"])
 rows=cases.cases();lifecycle=cases.lifecycle_cases()
 project.need(cases.summary(rows)==frozen["matrix"] and cases.digest(rows)==frozen["cases_sha256"] and len(rows)==13276
  and sum(c["requires_grad"] for c in rows)==13203 and len(lifecycle)==42 and cases.digest(lifecycle)==frozen["lifecycle_sha256"],"entire original premeasurement corpus and order")
 bind,sources=common.source_capture(args.output)
 for path,raw in project.verify_inputs().items():project.need(bind(path,project.sha(raw))==raw,"complete producer and recursive native source closure")
 profile_module=common.load(ROOT/"tools/current_runtime/successor_admission/profile.py","rsqrt_independent_two_cold",common.PROFILE)
 profile,physical=profile_module.admit_pair(args.build,args.second_build,project.verify_source,
  expected_build_sha256=(args.expected_first_build_sha256,args.expected_second_build_sha256),bind=bind)
 project.need(profile["functions"]==contract["candidate_functions"] and profile["source_sha256"]==contract["candidate_source_sha256"]
  and physical["source_inverse"]["whole_actual_to_original800_source_chain_verified"],"one actual image and complete800 inverse")
 fixed=frozen_reader.read(bind,args.reference_directory,cases,frozen)
 for path,raw in q.witness.source_inventory([common,project,strict,q,custody,cases,gate,reference,frozen_reader,profile_module,*ctx["modules"],*list(sys.modules.values())]).items():
  project.need(bind(path,project.sha(raw))==raw,"all actually executed source modules")
 bind(HERE/"qualify.py",args.expected_qualifier_sha256);bind(HERE/"source-contract.json",args.expected_source_contract_sha256)
 bind(ROOT/"tests/pytorch_oracle.py",strict.ORACLE);bind(ROOT/"compatibility/pytorch-oracle-lock.json",strict.LOCK)
 for name,value in (("profile.json",profile),("two-cold-admission.json",physical),("source-input-manifest.json",sources),("cases-input.json",rows),("lifecycle-input.json",lifecycle)):
  strict.dump(args.output/name,value)
 state=dict(project=project,strict=strict,q=q,ctx=ctx,custody=custody,cache=cache,sources=sources,profile=profile,physical=physical,
  cases=rows,lifecycle=lifecycle,cases_module=cases,gate=gate,reference=reference,compare=gate.compare,check_result=gate.check_result,
  contract=contract,input_contract=frozen,fixed_reference=fixed)
 gc.collect();strict.progress(args.output,"complete-source-and-two-cold-admission",cases=13276,lifecycle_cases=42,functions=profile["functions"])
 return state
def run(args):
 state=native=None;completed=[];lifecycle_completed=False;processes=[]
 try:
  state=admit(args);strict,q,ctx,gate=(state[k] for k in ("strict","q","ctx","gate"))
  strict.progress(args.output,"waiting-oracle-lock")
  with args.oracle_lock.open("a+b") as lock:
   fcntl.flock(lock,fcntl.LOCK_EX);torch=strict.start_oracle(state,args.output)
   owners=q.Owners(args.output);Capture=q.capture_session_class(ctx["wire"]);counters=gate.counter()
   expected_dir=args.output/"expected";expected_dir.mkdir()
   with (args.output/"actual-cases.jsonl").open("x") as stream:
    for position,case in enumerate(state["cases"]):
     if position%BATCH==0:
      native=Capture(args.build/"heptatorch",args.output/("native-%03d"%(position//BATCH)),owners)
      ctx["count"].initialize(ctx["prod"],ctx["wire"],native,ctx["Memory"],ctx["life"])
     strict.dump(args.output/"current-case.json",case)
     expected=gate.observe(torch,strict,case,state["reference"],state["fixed_reference"]["matrix"][position])
     strict.dump(expected_dir/("case-%04d.json"%position),expected)
     actual=gate.execute(state,native,case,expected,counters)
     stream.write(json.dumps(actual,sort_keys=True,allow_nan=False)+"\n");stream.flush();completed.append(position)
     if (position+1)%BATCH==0 or position+1==len(state["cases"]):
      first=position-position%BATCH
      strict.finish_session(native,ctx,args.output,processes,"rsqrt-main",first,position-first+1);native=None
      gc.collect();strict.progress(args.output,"actual-rsqrt-matrix",completed=len(completed),total=13276)
   state["project"].need(completed==list(range(13276)),"all13276 cases without filtering")
   expected_lifecycle=gate.observe_lifecycle(torch,strict,state["cases_module"],state["reference"],state["fixed_reference"]["lifecycle"])
   strict.dump(args.output/"lifecycle-reference.json",expected_lifecycle)
   native=Capture(args.build/"heptatorch",args.output/"lifecycle-native",owners)
   ctx["count"].initialize(ctx["prod"],ctx["wire"],native,ctx["Memory"],ctx["life"])
   actual_lifecycle=gate.execute_lifecycle(state,native,expected_lifecycle,state["cases_module"],counters)
   strict.dump(args.output/"actual-lifecycle.json",actual_lifecycle)
   strict.finish_session(native,ctx,args.output,processes,"rsqrt-lifecycle",0,42);native=None;lifecycle_completed=True
   receipt=strict.finish_oracle(state,args.output)
   state["project"].need(len(processes)==831,"all830 main and one lifecycle native child terminated")
   state["project"].need(common.input_contract()==state["input_contract"],"entire input contract unchanged after actual execution")
   statuses=[s["reference_status"] for r in actual_lifecycle for s in r["steps"]]
   state["project"].need(statuses.count("SUCCESS")==35 and statuses.count("REJECTED")==21,"exact original lifecycle outcomes")
   report=dict(schema="heptatorch.rsqrt-f32.strict-qualification.v1",status="PASS_ALL13276_EXACT_RSQRT_ROWS_AND42_LIFECYCLE_ROLES",
    source_sha256=state["profile"]["source_sha256"],native_sha256=state["profile"]["native_sha256"],functions=state["profile"]["functions"],
    source_contract_sha256=args.expected_source_contract_sha256,input_contract_sha256=common.sha((HERE/"input-contract.json").read_bytes()),
    matrix=state["input_contract"]["matrix"],cases=13276,gradient_cases=13203,no_gradient_cases=73,first_backwards=13203,repeat_backwards=13203,
    lifecycle_cases=42,lifecycle_successful_backwards=35,lifecycle_backward_refusals=21,extra_freed_saved_engine_diagnostics=7,stale_handle_refusals=42,
    matrix_and_lifecycle_backward_commands=26469,native_processes=831,numerical_checks=counters,
    native_processes_sha256=common.sha((args.output/"native-processes.json").read_bytes()),
    source_input_manifest_sha256=common.sha((args.output/"source-input-manifest.json").read_bytes()),
    raw_F32_words_exact=True,finite_relative_tolerance=0,finite_absolute_tolerance=0,NaN_payload_bitwise_identity_claimed=True,
    NaN_sign_and_quiet_bit_exact=True,zero_classification_and_sign_exact=True,original_full_reference_observations_unchanged=True,
    frozen_reference_directory=state["fixed_reference"]["directory"],native_direct_gradient_metadata_or_object_alias_observed=False,
    first_leaf_words_compared_to_independent_direct_reference=True,input_seed_output_leaf_aliases_observed=True,
    actual_first_and_repeated_leaf_metadata_observed=True,two_cold_builds_checked=True,frozen_input_matrix_unchanged=True,all_inputs_unchanged=True,
    reference_custody=receipt,owner_files=owners.records,native_executed=True,Torch_executed=True,
    whole_Owner_audits_at_all_matrix_phases=True,all_failed_outer_packets_preserve_entire_Owner=True,
    lifecycle_refusals_preserve_all_public_physical_storage_and_version=True,extra_engine_diagnostics_preserve_all_public_physical_state=True,
    independent_physical_readback_completed=False,qualification_of_other_candidates_transferred=False,full_pytorch_rewrite_complete=False)
   strict.dump(args.output/"report.json",report)
   print(json.dumps({k:report[k] for k in ("status","source_sha256","native_sha256","cases","gradient_cases","lifecycle_cases","native_processes")},sort_keys=True),flush=True)
 except BaseException:
  original=traceback.format_exc();cleanup={}
  if native is not None:
   try:native.finish();cleanup["native_finish"]="COMPLETE_NORMAL_EXIT_AND_EOF"
   except BaseException:cleanup["native_finish_error"]=traceback.format_exc()
  if state is not None and "wheel" in state:
   try:cleanup["strict_reference_finalization"]=state["strict"].finish_oracle(state,args.output)
   except BaseException:cleanup["strict_reference_finalization_error"]=traceback.format_exc()
  if args.output.is_dir():common.dump(args.output/"failure.json",dict(status="FAIL",traceback=original,completed_cases=len(completed),lifecycle_completed=lifecycle_completed,cleanup=cleanup,partial_run_qualified=False))
  raise
if __name__=="__main__":
 p=argparse.ArgumentParser()
 for n in ("build","second-build","output","oracle-lock","reference-directory"):p.add_argument("--"+n,type=lambda s:Path(s).resolve(),required=True)
 for n in ("expected-first-build-sha256","expected-second-build-sha256","expected-qualifier-sha256","expected-source-contract-sha256"):p.add_argument("--"+n,required=True)
 run(p.parse_args())
