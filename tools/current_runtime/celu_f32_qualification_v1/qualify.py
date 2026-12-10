#!/usr/bin/env python3
"""All1600 CELU inputs and12 real error-priority cases on one independently admitted native image."""
import argparse,fcntl,gc,importlib.util,json,math,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
BATCH=16
spec=importlib.util.spec_from_file_location("celu_qualification_common",HERE/"common.py")
common=importlib.util.module_from_spec(spec)
exec(compile((HERE/"common.py").read_bytes(),str(HERE/"common.py"),"exec",dont_inherit=True,optimize=0),common.__dict__)
def admit(args):
 common.runtime_guard()
 common.need(common.sha((HERE/"qualify.py").read_bytes())==args.expected_qualifier_sha256,"whole externally pinned CELU producer")
 common.need(common.sha((HERE/"source-contract.json").read_bytes())==args.expected_source_contract_sha256,"whole final source admission")
 contract=json.loads((HERE/"source-contract.json").read_bytes());frozen=common.input_contract()
 common.need(contract["local_inputs"]["qualify.py"]==args.expected_qualifier_sha256,"producer belongs to actual sealed candidate")
 args.output.mkdir(parents=True,exist_ok=False);cache=args.output/"NO_BYTECODE_CACHE";sys.pycache_prefix=str(cache)
 project=common.load(HERE/"project.py","celu_final_source_bridge",contract["local_inputs"]["project.py"])
 strict=common.load(ROOT/"tools/current_runtime/parameterized_elu_layout_f32/qualify.py","celu_strict_reference_custody",common.STRICT)
 q=common.load(ROOT/"tools/current_runtime/empty_saved_view_lifetime/qualify.py","celu_complete_capture_and_owner",common.HELPERS)
 ctx=q.helpers()
 custody=common.load(ROOT/"tests/pinned_reference_custody.py","celu_official_wheel_custody",common.CUSTODY)
 cases=common.load(HERE/"cases.py","celu_all1612_unchanged_inputs",contract["local_inputs"]["cases.py"])
 gate=common.load(HERE/"gate.py","celu_exact_reference_and_native_predicates",contract["local_inputs"]["gate.py"])
 reference_module=common.load(HERE/"frozen_reference.py","celu_original_four_reference_studies",contract["local_inputs"]["frozen_reference.py"])
 rows=cases.cases();priority=cases.priority_cases()
 project.need(cases.summary(rows)==frozen["matrix"] and cases.digest(rows)==frozen["cases_sha256"]
  and cases.digest(priority)==frozen["priority_sha256"],"every full premeasurement case in original order")
 bind,sources=common.source_capture(args.output)
 for path,raw in project.verify_inputs().items():project.need(bind(path,project.sha(raw))==raw,"complete actual qualifier/native source closure")
 profile_module=common.load(ROOT/"tools/current_runtime/successor_admission/profile.py","celu_two_complete_actual_cold_builds",common.PROFILE)
 profile,physical=profile_module.admit_pair(args.build,args.second_build,project.verify_source,
  expected_build_sha256=(args.expected_first_build_sha256,args.expected_second_build_sha256),bind=bind)
 project.need(profile["functions"]==contract["candidate_functions"] and profile["source_sha256"]==contract["candidate_source_sha256"]
  and physical["source_inverse"]["whole_actual_to_original800_source_chain_verified"],"one real image and full800 inverse")
 oracle_contract=json.loads(bind(HERE/"oracle-contract.json"))
 project.need(oracle_contract["comparison"]==dict(raw_F32_words_exact=True,NaN_sign_payload_quiet_bit_exact=True,
  infinity_sign_exact=True,zero_sign_exact=True,metadata_exact=True,relative_tolerance=0,absolute_tolerance=0),"every raw word and metadata bit exact")
 fixed=reference_module.read(bind,args.reference_directory,cases,frozen)
 for name in cases.STUDIES:cases.study(name)
 for path,raw in q.witness.source_inventory([common,project,strict,q,custody,cases,gate,reference_module,profile_module,
              *cases._MODULES.values(),*ctx["modules"],*list(sys.modules.values())]).items():
  project.need(bind(path,project.sha(raw))==raw,"every actually executed repository and reference module")
 bind(HERE/"qualify.py",args.expected_qualifier_sha256);bind(HERE/"source-contract.json",args.expected_source_contract_sha256)
 bind(ROOT/"tests/pytorch_oracle.py",strict.ORACLE);bind(ROOT/"compatibility/pytorch-oracle-lock.json",strict.LOCK)
 for name,value in (("profile.json",profile),("two-cold-admission.json",physical),("source-input-manifest.json",sources),
                    ("cases-input.json",rows),("priority-input.json",priority)):
  strict.dump(args.output/name,value)
 state=dict(project=project,strict=strict,q=q,ctx=ctx,custody=custody,cache=cache,sources=sources,profile=profile,
  physical=physical,cases=rows,priority=priority,cases_module=cases,gate=gate,check_result=gate.check_result,
  compare=gate.compare,contract=contract,input_contract=frozen,fixed_reference=fixed)
 gc.collect();strict.progress(args.output,"complete-source-and-two-cold-admission",cases=1600,priority_cases=12,functions=profile["functions"])
 return state
def run(args):
 state=native=None;completed=[];priority_completed=[];processes=[]
 try:
  state=admit(args);strict,q,ctx,gate=(state[k] for k in ("strict","q","ctx","gate"))
  strict.progress(args.output,"waiting-oracle-lock")
  with args.oracle_lock.open("a+b") as lock:
   fcntl.flock(lock,fcntl.LOCK_EX);torch=strict.start_oracle(state,args.output)
   owners=q.Owners(args.output);Capture=q.capture_session_class(ctx["wire"]);counters=gate.counter()
   expected_dir=args.output/"expected";expected_dir.mkdir();actual_counts={}
   with (args.output/"actual-cases.jsonl").open("x") as stream:
    for position,case in enumerate(state["cases"]):
     if position%BATCH==0:
      native=Capture(args.build/"heptatorch",args.output/("native-%03d"%(position//BATCH)),owners)
      ctx["count"].initialize(ctx["prod"],ctx["wire"],native,ctx["Memory"],ctx["life"])
     strict.dump(args.output/"current-case.json",case)
     frozen=state["fixed_reference"]["studies"][case["study"]]["observations"][case["original_index"]]
     expected=gate.observe(torch,strict,case,state["cases_module"].study(case["study"]),frozen)
     strict.dump(expected_dir/("case-%04d.json"%position),expected)
     actual=gate.execute(state,native,case,expected,counters)
     stream.write(json.dumps(actual,sort_keys=True,allow_nan=False)+"\n");stream.flush();completed.append(position)
     key=actual["phase"]+":"+str(actual["status"]);actual_counts[key]=actual_counts.get(key,0)+1
     if (position+1)%BATCH==0 or position+1==len(state["cases"]):
      first=position-position%BATCH
      strict.finish_session(native,ctx,args.output,processes,"celu-main",first,position-first+1);native=None
      gc.collect();strict.progress(args.output,"actual-celu-matrix",completed=len(completed),total=1600)
   state["project"].need(completed==list(range(1600)) and actual_counts=={"complete:0":1224,"forward:1":336,"backward:1":40},
                         "all1600 actual original staged outcomes without filtering")
   native=Capture(args.build/"heptatorch",args.output/"priority-native",owners)
   ctx["count"].initialize(ctx["prod"],ctx["wire"],native,ctx["Memory"],ctx["life"]);priorities={}
   with (args.output/"actual-priority.jsonl").open("x") as stream:
    for case in state["priority"]:
     frozen=state["fixed_reference"]["studies"]["priority"]["observations"][case["original_index"]]
     expected=gate.observe(torch,strict,case,state["cases_module"].study("priority"),frozen)
     strict.dump(expected_dir/("priority-%02d.json"%case["index"]),expected)
     actual=gate.execute(state,native,case,expected,counters)
     stream.write(json.dumps(actual,sort_keys=True,allow_nan=False)+"\n");stream.flush();priority_completed.append(case["index"])
     key=actual["observed_priority"];priorities[key]=priorities.get(key,0)+1
   state["project"].need(priority_completed==list(range(12))
     and priorities=={"saved-input-version":4,"checked-backward-coefficient-conversion":8},"all12 actual SavedVersion/overflow priorities")
   strict.finish_session(native,ctx,args.output,processes,"celu-priority",0,12);native=None
   receipt=strict.finish_oracle(state,args.output)
   state["project"].need(len(processes)==101,"all100 matrix and one priority native child terminated")
   state["project"].need(common.input_contract()==state["input_contract"],"whole input corpus/source contract unchanged after actual execution")
   report=dict(schema="heptatorch.celu-f32.strict-qualification.v1",status="PASS_ALL1600_STAGED_CELU_ROWS_AND12_ERROR_PRIORITIES",
    source_sha256=state["profile"]["source_sha256"],native_sha256=state["profile"]["native_sha256"],functions=state["profile"]["functions"],
    source_contract_sha256=args.expected_source_contract_sha256,input_contract_sha256=common.sha((HERE/"input-contract.json").read_bytes()),
    matrix=state["input_contract"]["matrix"],cases=1600,full_success_cases=1224,forward_parameter_refusals=336,
    backward_parameter_refusals_after_successful_forward=40,first_backwards=1224,repeat_backwards=1224,
    actual_matrix_backward_transactions=2488,priority_cases=12,saved_version_priority_refusals=4,
    priority_backward_parameter_refusals=8,actual_all_backward_transactions=2500,actual_counts=actual_counts,priority_counts=priorities,
    native_processes=len(processes),numerical_checks=counters,
    native_processes_sha256=common.sha((args.output/"native-processes.json").read_bytes()),
    source_input_manifest_sha256=common.sha((args.output/"source-input-manifest.json").read_bytes()),
    raw_F32_words_exact=True,finite_relative_tolerance=0,finite_absolute_tolerance=0,NaN_payload_bitwise_identity_claimed=True,
    NaN_sign_and_quiet_bit_exact=True,zero_classification_and_sign_exact=True,original_frozen_reference_cases=1612,
    original_full_reference_observations_unchanged=True,frozen_reference_directory=state["fixed_reference"]["directory"],
    native_contribution_metadata_directly_observed=False,actual_first_leaf_and_repeated_gradient_metadata_observed=True,
    saved_alpha_raw64_exact=True,two_cold_builds_checked=True,frozen_input_matrix_unchanged=True,all_inputs_unchanged=True,
    reference_custody=receipt,owner_files=owners.records,native_executed=True,Torch_executed=True,
    whole_Owner_audits_at_all_matrix_phases=True,all_failed_packets_preserve_entire_Owner=True,
    independent_physical_readback_completed=False,qualification_of_other_candidates_transferred=False,
    full_pytorch_rewrite_complete=False)
   strict.dump(args.output/"report.json",report)
   print(json.dumps({k:report[k] for k in ("status","source_sha256","native_sha256","cases","priority_cases","actual_counts","priority_counts")},sort_keys=True),flush=True)
 except BaseException:
  original=traceback.format_exc();cleanup={}
  if native is not None:
   try:native.finish();cleanup["native_finish"]="COMPLETE_NORMAL_EXIT_AND_EOF"
   except BaseException:cleanup["native_finish_error"]=traceback.format_exc()
  if state is not None and "wheel" in state:
   try:cleanup["strict_reference_finalization"]=state["strict"].finish_oracle(state,args.output)
   except BaseException:cleanup["strict_reference_finalization_error"]=traceback.format_exc()
  if args.output.is_dir():common.dump(args.output/"failure.json",dict(status="FAIL",traceback=original,completed_cases=len(completed),
   completed_priority_cases=len(priority_completed),cleanup=cleanup,partial_run_qualified=False))
  raise
if __name__=="__main__":
 p=argparse.ArgumentParser()
 for n in ("build","second-build","output","oracle-lock","reference-directory"):p.add_argument("--"+n,type=lambda s:Path(s).resolve(),required=True)
 for n in ("expected-first-build-sha256","expected-second-build-sha256","expected-qualifier-sha256","expected-source-contract-sha256"):
  p.add_argument("--"+n,required=True)
 run(p.parse_args())
