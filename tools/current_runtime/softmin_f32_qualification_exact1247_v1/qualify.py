#!/usr/bin/env python3
"""Fixed Softmin1576, Saved40 and lifecycle110 on one complete admitted cold pair."""
import argparse,fcntl,gc,importlib.util,json,math,os,re,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];BATCH=16
spec=importlib.util.spec_from_file_location("softmin1247_common",HERE/"common.py")
common=importlib.util.module_from_spec(spec)
exec(compile((HERE/"common.py").read_bytes(),str(HERE/"common.py"),"exec",dont_inherit=True,optimize=0),common.__dict__)
def admit(args):
 common.runtime_guard()
 common.need(common.sha(Path(__file__).read_bytes())==args.expected_qualifier_sha256,"entire external producer identity")
 raw=(HERE/"source-contract.json").read_bytes()
 common.need(common.sha(raw)==args.expected_source_contract_sha256,"entire external qualification contract")
 contract=json.loads(raw)
 common.need(contract["schema"]=="heptatorch.softmin1247.native-and-pure-inputs.v1" and
  contract["candidate_functions"]==1247 and contract["candidate_source_sha256"]==
  "241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6" and
  contract["native_sha256"]is None and contract["external_native_sha256_required"]is True and
  re.fullmatch("[0-9a-f]{64}",args.expected_native_sha256),"one fixed source, required actual image")
 common.need(contract["local_inputs"]["qualify.py"]==args.expected_qualifier_sha256,"producer in entire frozen input contract")
 args.output.mkdir(parents=True,exist_ok=False);cache=args.output/"NO_BYTECODE_CACHE";sys.pycache_prefix=str(cache)
 bind,sources=common.source_capture(args.output)
 for name,pin in contract["local_inputs"].items():bind(HERE/name,pin)
 bind(HERE/"source-contract.json",args.expected_source_contract_sha256)
 def local(name):return common.load(HERE/(name+".py"),"softmin1247_"+name,contract["local_inputs"][name+".py"])
 strict=common.load(ROOT/"tools/current_runtime/parameterized_elu_layout_f32/qualify.py","softmin1247_original_strict",common.STRICT)
 q=common.load(ROOT/"tools/current_runtime/empty_saved_view_lifetime/qualify.py","softmin1247_capture",common.HELPERS)
 custody=common.load(ROOT/"tests/pinned_reference_custody.py","softmin1247_custody",common.CUSTODY)
 ctx=q.helpers()
 input_protocol=local("source_protocol");input_protocol.verify(contract,lambda name:bind(HERE/name),common.FIXED)
 gate=local("gate");native_session=local("native_session");controls=local("native_lifecycle")
 frozen=local("frozen_reference");reference_alias=local("reference_alias")
 original=ROOT/"tools/current_runtime/softmin_f32"
 original_contract=json.loads(bind(original/"reference-input-contract.json","a1b46ebc06482ccf874422cc8463f0b4aeb05e08a9c09234cd3196ba70a82f18"))
 for name,pin in original_contract["local_inputs"].items():bind(original/name,pin)
 def original_module(name):return common.load(original/(name+".py"),"softmin1247_original_"+name,original_contract["local_inputs"][name+".py"])
 cases=original_module("reference_cases");observer=original_module("observe_reference");helper=original_module("tensor_reference_helpers")
 protocol=original_module("reference_protocol")
 protocol.verify(original_contract,lambda name:bind(original/name),common.FIXED,cases.summary(),
  cases.digest(cases.specifications()),cases.digest(cases.lifecycle_specifications()))
 fixed=frozen.read(bind,cases)
 input_protocol.verify_cases(contract,cases,fixed["aliases"])
 bridge_path=ROOT/"tools/current_runtime"/contract["bridge_directory"]
 bind(bridge_path/"source-contract.json",contract["bridge_contract_sha256"])
 project=common.load(bridge_path/"project.py","softmin1247_actual_source_bridge",contract["bridge_project_sha256"])
 for path,body in project.verify_inputs().items():
  common.need(bind(path,common.sha(body))==body,"entire executed source closure")
 profile_module=common.load(ROOT/"tools/current_runtime/successor_admission/profile.py","softmin1247_physical_pair",common.PROFILE)
 profile,physical=profile_module.admit_pair(args.build,args.second_build,project.verify_source,
  expected_build_sha256=(args.expected_first_build_sha256,args.expected_second_build_sha256),bind=bind)
 common.need(profile["functions"]==1247 and profile["source_sha256"]==contract["candidate_source_sha256"] and
  profile["native_sha256"]==args.expected_native_sha256 and
  physical["source_inverse"]["whole_actual_to_original800_source_chain_verified"]is True,
  "complete actual pair and original800 inverse, no qualification transfer")
 for path,body in q.witness.source_inventory([common,strict,q,custody,gate,native_session,controls,frozen,reference_alias,
  cases,observer,helper,protocol,input_protocol,project,profile_module,*ctx["modules"],*list(sys.modules.values())]).items():
  common.need(bind(path,common.sha(body))==body,"all actual executed helper inputs")
 bind(ROOT/"tests/pytorch_oracle.py",strict.ORACLE);bind(ROOT/"compatibility/pytorch-oracle-lock.json",strict.LOCK)
 for name,value in(("profile.json",profile),("two-cold-admission.json",physical),("source-input-manifest.json",sources),
  ("cases-input.json",cases.specifications()),("lifecycle-input.json",cases.lifecycle_specifications()),
  ("alias-input.json",[r["specification"]for r in fixed["aliases"]])):
  common.dump(args.output/name,value)
 state=dict(common=common,project=project,strict=strict,q=q,ctx=ctx,custody=custody,cache=cache,sources=sources,
  profile=profile,physical=physical,contract=contract,cases=cases.specifications(),case_module=cases,gate=gate,
  native_session=native_session,controls=controls,reference_alias=reference_alias,observer=observer,helper=helper,
  fixed_reference=fixed)
 strict.progress(args.output,"complete-source-and-two-cold-admission",cases=1576,functions=1247)
 return state
def run(args):
 state=native=owners=None;completed=[];processes=[];alias_actual=life_actual=None
 try:
  state=admit(args);strict,q,ctx,gate=(state[k]for k in("strict","q","ctx","gate"))
  with args.oracle_lock.open("a+b")as lock:
   fcntl.flock(lock,fcntl.LOCK_EX);torch=strict.start_oracle(state,args.output)
   common.need(torch.backends.mkldnn.enabled is False,"unchanged strict fixed ATen backend")
   owners=q.Owners(args.output);Capture=q.capture_session_class(ctx["wire"]);counters=state["native_session"].counter()
   expected_dir=args.output/"expected";expected_dir.mkdir()
   with(args.output/"actual-cases.jsonl").open("x")as actual_file:
    for position,case in enumerate(state["cases"]):
     if position%BATCH==0:
      native=Capture(args.build/"heptatorch",args.output/("native-%03d"%(position//BATCH)),owners)
      ctx["count"].initialize(ctx["prod"],ctx["wire"],native,ctx["Memory"],ctx["life"])
     common.dump(args.output/"current-case.json",dict(family="main",case=case))
     expected=state["observer"].observe_matrix(torch,case,state["helper"])
     common.need(expected==state["fixed_reference"]["main"][position],"every complete original reference field and word")
     common.dump(expected_dir/("case-%04d.json"%position),expected)
     result=gate.execute_main(state,native,case,expected,counters)
     actual_file.write(json.dumps(result,sort_keys=True,allow_nan=False)+"\n");actual_file.flush();completed.append(position)
     if(position+1)%BATCH==0 or position+1==1576:
      first=position-position%BATCH
      strict.finish_session(native,ctx,args.output,processes,"softmin-main",first,position-first+1);native=None
      gc.collect();strict.progress(args.output,"actual-matrix-progress",completed=len(completed),total=1576)
   common.need(completed==list(range(1576)),"all original1576 in original order")
   alias_expected=[state["reference_alias"].observe_alias(torch,state["observer"],state["helper"],row["specification"])
    for row in state["fixed_reference"]["aliases"]]
   common.need(alias_expected==state["fixed_reference"]["aliases"],"all40 full Saved/reference-return observations")
   common.dump(args.output/"alias-reference.json",alias_expected)
   native=Capture(args.build/"heptatorch",args.output/"alias-native",owners)
   ctx["count"].initialize(ctx["prod"],ctx["wire"],native,ctx["Memory"],ctx["life"])
   alias_actual=state["controls"].execute_aliases(state,native,alias_expected,counters)
   common.need(len(alias_actual)==40,"all40 real Saved cases");common.dump(args.output/"alias-actual.json",alias_actual)
   strict.finish_session(native,ctx,args.output,processes,"softmin-alias",0,40);native=None
   life_expected=[state["observer"].observe_lifecycle(torch,row["specification"],state["helper"])
    for row in state["fixed_reference"]["lifecycle"]]
   common.need(life_expected==state["fixed_reference"]["lifecycle"],"all110 complete original lifecycle observations")
   common.dump(args.output/"lifecycle-reference.json",life_expected)
   native=Capture(args.build/"heptatorch",args.output/"lifecycle-native",owners)
   ctx["count"].initialize(ctx["prod"],ctx["wire"],native,ctx["Memory"],ctx["life"])
   life_actual=state["controls"].execute_lifecycle(state,native,life_expected,counters)
   common.need(len(life_actual)==110,"all110 real lifecycle cases");common.dump(args.output/"lifecycle-actual.json",life_actual)
   strict.finish_session(native,ctx,args.output,processes,"softmin-lifecycle",0,110);native=None
   custody=strict.finish_oracle(state,args.output)
  common.need(counters["identity_returns"]==35,"all35 owned returned references across the five frozen same-edge cases")
  common.need(len(processes)==math.ceil(1576/BATCH)+2==101 and len({p["pid"]for p in processes})==101,
   "all101 actual independently bounded native children")
  for spelling,row in state["sources"].items():
   path=Path(spelling);raw=path.read_bytes()
   common.need(common.sha(raw)==row["sha256"] and len(raw)==row["bytes"] and
    (path.stat().st_mode&0o777)==row["mode"],"all executed source bytes and modes unchanged")
  common.need(not Path(sys.pycache_prefix).exists(),"no bytecode cache")
  common.dump(args.output/"owner-manifest.json",owners.records)
  result=dict(schema="heptatorch.softmin1247.strict-native.v1",status="PASS_COMPLETE1576_40_110_NATIVE_PREDICATES",
   source_sha256=state["profile"]["source_sha256"],native_sha256=state["profile"]["native_sha256"],functions=1247,
   cases=1576,successful_forwards=1440,forward_dimension_refusals=136,no_autograd_cases=144,
   first_leaf_backwards=1296,repeat_leaf_backwards=1296,main_backward_transactions=2592,
   alias_cases=40,lifecycle_cases=110,targeted_return_lifetime_cases=5,native_processes=len(processes),
   maximum_cases_per_main_process=BATCH,frames=sum(p["frames"]for p in processes),numerical_checks=counters,
   owner_files=owners.records,source_contract_sha256=args.expected_source_contract_sha256,
   source_input_manifest_sha256=common.sha((args.output/"source-input-manifest.json").read_bytes()),
   native_processes_sha256=common.sha((args.output/"native-processes.json").read_bytes()),
   source_inputs=state["sources"],reference_custody=custody,all_original_reference_fields_unchanged=True,
   raw_F32_words_exact=True,physical_metadata_exact=True,whole_Owner_refusal_rollback=True,
   direct_gradient_words_compared=True,direct_gradient_return_metadata_independently_observed=False,
   same_edge_protocol_used_for_cross_edge_gradient=False,all_source_inputs_unchanged=True,
   two_cold_builds_checked=True,native_executed=True,Torch_executed=True,pure_readback_completed=False,
   allocation_resource_qualification=False,qualification_of_other_candidates_transferred=False,
   full_pytorch_rewrite_complete=False)
  common.dump(args.output/"report.json",result)
  print(json.dumps({k:result[k]for k in("status","source_sha256","native_sha256","cases","alias_cases","lifecycle_cases","native_processes","frames")},sort_keys=True),flush=True)
  return result
 except BaseException:
  error=traceback.format_exc();cleanup=[]
  if state is not None:
   if owners is not None:common.dump(args.output/"partial-owner-manifest.json",owners.records)
   if native is not None:
    try:native.finish()
    except BaseException:cleanup.append(dict(phase="native-finish",traceback=traceback.format_exc()))
   if"wheel"in state:
    try:strict.finish_oracle(state,args.output)
    except BaseException:cleanup.append(dict(phase="original-custody-finalization",traceback=traceback.format_exc()))
   common.dump(args.output/"failure.json",dict(status="FAIL",completed_main_cases=completed,
    completed_aliases=len(alias_actual or[]),completed_lifecycle=len(life_actual or[]),
    primary_traceback=error,cleanup=cleanup,phase=getattr(native,"phase",None),original_expectations_unchanged=True))
  if state is None and args.output.is_dir():
   common.dump(args.output/"failure.json",dict(status="FAIL_SOURCE_OR_PAIR_ADMISSION",
    completed_main_cases=[],primary_traceback=error,cleanup=[],native_numerical_execution_started=False,
    original_expectations_unchanged=True))
  raise
if __name__=="__main__":
 p=argparse.ArgumentParser(description=__doc__)
 for name in("build","second-build","output","oracle-lock"):p.add_argument("--"+name,type=lambda x:Path(x).resolve(),required=True)
 for name in("expected-first-build-sha256","expected-second-build-sha256","expected-native-sha256",
  "expected-qualifier-sha256","expected-source-contract-sha256"):p.add_argument("--"+name,required=True)
 os.environ.pop("HEPTA_RUNTIME_JOB_ID",None)
 run(p.parse_args())
