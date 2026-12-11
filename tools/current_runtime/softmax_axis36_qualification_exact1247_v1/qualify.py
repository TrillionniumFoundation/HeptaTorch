#!/usr/bin/env python3
"""All36 frozen axis forwards on the actual1247 pair; no original main/lifecycle rerun."""
import argparse,fcntl,gc,importlib.util,json,math,os,re,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];BATCH=16
spec=importlib.util.spec_from_file_location("softmin1247_common",HERE/"common.py")
common=importlib.util.module_from_spec(spec)
exec(compile((HERE/"common.py").read_bytes(),str(HERE/"common.py"),"exec",dont_inherit=True,optimize=0),common.__dict__)
def admit(args):
 raw=(HERE/"source-contract.json").read_bytes()
 common.need(common.sha(raw)==args.expected_source_contract_sha256,"whole externally pinned axis supplement contract")
 contract=json.loads(raw)
 support=common.load(HERE/"support.py","axis36_complete_parent_admission",contract["local_inputs"]["support.py"])
 return support.admit(args,common)
def run(args):
 state=native=owners=None;completed=[];processes=[]
 try:
  state=admit(args);strict,q,ctx,gate=state["strict"],state["q"],state["ctx"],state["axis_gate"]
  with args.oracle_lock.open("a+b")as lock:
   fcntl.flock(lock,fcntl.LOCK_EX);torch=strict.start_oracle(state,args.output)
   common.need(torch.backends.mkldnn.enabled is False,"unchanged strict fixed ATen backend")
   owners=q.Owners(args.output);Capture=q.capture_session_class(ctx["wire"]);counters=state["native_session"].counter()
   expected_dir=args.output/"expected";expected_dir.mkdir()
   with(args.output/"actual-cases.jsonl").open("x")as actual_file:
    for position,expected in enumerate(state["axis_reference"]):
     case=expected["specification"]
     if position%BATCH==0:
      native=Capture(args.build/"heptatorch",args.output/("native-%03d"%(position//BATCH)),owners)
      ctx["count"].initialize(ctx["prod"],ctx["wire"],native,ctx["Memory"],ctx["life"])
     common.dump(args.output/"current-case.json",dict(family="axis",case=case))
     common.dump(expected_dir/("case-%04d.json"%position),expected)
     result=gate.execute_axis(state,native,case,expected,counters)
     actual_file.write(json.dumps(result,sort_keys=True,allow_nan=False)+"\n");actual_file.flush();completed.append(position)
     if(position+1)%BATCH==0 or position+1==36:
      first=position-position%BATCH
      strict.finish_session(native,ctx,args.output,processes,"softmax-axis",first,position-first+1);native=None
      gc.collect();strict.progress(args.output,"actual-fixed36-axis-progress",completed=len(completed),total=36)
   common.need(completed==list(range(36)),"all original36 in original order")
   custody=strict.finish_oracle(state,args.output)
  common.need(counters["identity_returns"]==counters["backwards"]==counters["refusals"]==0,
   "exact forward-only scope; no targeted return or backward claimed")
  common.need(len(processes)==math.ceil(36/BATCH)==3 and len({p["pid"]for p in processes})==3,
   "all3 actual independently bounded native children")
  for spelling,row in state["sources"].items():
   path=Path(spelling);raw=path.read_bytes()
   common.need(common.sha(raw)==row["sha256"] and len(raw)==row["bytes"] and
    (path.stat().st_mode&0o777)==row["mode"],"all executed source bytes and modes unchanged")
  common.need(not Path(sys.pycache_prefix).exists(),"no bytecode cache")
  common.dump(args.output/"owner-manifest.json",owners.records)
  result=dict(schema="heptatorch.softmax-axis36.strict-native.v1",status="PASS_COMPLETE_FIXED36_AXIS_NATIVE_PREDICATES",
   source_sha256=state["profile"]["source_sha256"],native_sha256=state["profile"]["native_sha256"],functions=1247,
   cases=36,softmax_cases=18,softmin_cases=18,differentiable_forwards=18,no_autograd_cases=18,
   graph_checks=36,native_processes=len(processes),maximum_cases_per_main_process=BATCH,
   frames=sum(p["frames"]for p in processes),numerical_checks=counters,
   owner_files=owners.records,source_contract_sha256=args.expected_source_contract_sha256,
   source_input_manifest_sha256=common.sha((args.output/"source-input-manifest.json").read_bytes()),
   native_processes_sha256=common.sha((args.output/"native-processes.json").read_bytes()),
   axis_input_sha256=common.sha((args.output/"axis-input.json").read_bytes()),
   source_inputs=state["sources"],reference_custody=custody,all_original_reference_fields_unchanged=True,
   original_reference_job_id="1a264f5d2ec-10ced-8db8",
   original_reference_recomputed=False,raw_F32_words_exact=True,physical_metadata_exact=True,
   complete_public_graph_topology_exact=True,whole_input_physical_storage_unchanged=True,
   all_source_inputs_unchanged=True,two_cold_builds_checked=True,native_executed=True,Torch_executed=True,
   pure_readback_completed=False,backward_matrix_qualification=False,allocation_resource_qualification=False,
   qualification_of_other_candidates_transferred=False,full_pytorch_rewrite_complete=False)
  common.dump(args.output/"report.json",result)
  print(json.dumps({k:result[k]for k in("status","source_sha256","native_sha256","cases","native_processes","frames")},sort_keys=True),flush=True)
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
   common.dump(args.output/"failure.json",dict(status="FAIL",completed_axis_cases=completed,
    primary_traceback=error,cleanup=cleanup,phase=getattr(native,"phase",None),original_expectations_unchanged=True))
  if state is None and args.output.is_dir():
   common.dump(args.output/"failure.json",dict(status="FAIL_SOURCE_OR_PAIR_ADMISSION",
    completed_axis_cases=[],primary_traceback=error,cleanup=[],native_numerical_execution_started=False,
    original_expectations_unchanged=True))
  raise
if __name__=="__main__":
 p=argparse.ArgumentParser(description=__doc__)
 for name in("build","second-build","output","oracle-lock"):p.add_argument("--"+name,type=lambda x:Path(x).resolve(),required=True)
 for name in("expected-first-build-sha256","expected-second-build-sha256","expected-native-sha256",
  "expected-qualifier-sha256","expected-source-contract-sha256"):p.add_argument("--"+name,required=True)
 os.environ.pop("HEPTA_RUNTIME_JOB_ID",None)
 run(p.parse_args())
