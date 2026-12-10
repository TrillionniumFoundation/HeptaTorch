#!/usr/bin/env python3
"""Actual final1119 GLU/PReLU/NanToNum mixed graphs with fixed real-reference mutation decisions."""
import argparse
from collections import Counter
import fcntl
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import sys
import traceback

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
CASES="05f0f5d69f0421c9f46941e5e1a941fbac1f824f92982cefc821964826a667fa"
ORACLE_CONTRACT="c5c2d123f609bc89531bed2caf79e89d4e5dab4785857348a52049b725b30086"
CROSS_GATE="2966ab3346766e3dcb8ea01a5077c50532165e021c19fb8a7f96a612b521d49b"
REFERENCE_POLICY="c34c3fc1fb71070d177f5e7db0a1d33125192cd99e068e77bb64dc404ffc02fc"
REFERENCE_REPORT="3eca47a911126d767a639a89d02226b6bf1d4872ebafa1dd8909cc354f7aa2d4"
FROZEN_CASES="6e137579a62f8ed40f0a8a9f08c0a908f308d2fa0bf9ca085469d07f09f64aed"
FROZEN_GATE="d8a790c9acc21f54a9eb2a9cd77e6e51357a838047b348b5d19284277fed4d7e"
FAMILIES=dict(matrix=624,mutation=1392,release=810,rollback=1188)
BATCH=8
TOTAL=4014
BACKWARDS=5826
REFUSALS=1082
ATTEMPTS=6908

def need(value,message):
 if not value:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def data(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def dump(path,value):Path(path).write_bytes(data(value))
def load(path,name,pin):
 raw=Path(path).read_bytes();need(sha(raw)==pin,"complete pinned additional source: "+str(path))
 spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec)
 sys.modules[name]=module;exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
 return module

def admit(args):
 need(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12)
  and sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize
  and Path.cwd().resolve()==ROOT and "torch" not in sys.modules,"fresh isolated actual CPython3.12")
 raw=(HERE/"source-contract.json").read_bytes()
 need(sha(raw)==args.expected_additional_contract_sha256,"independent predeclared additional source contract")
 own=json.loads(raw)
 need(own["schema"]=="heptatorch.cross1119-mixed.source.v1"
  and own["cases"]==TOTAL and own["families"]==FAMILIES and own["backward_successes"]==BACKWARDS
  and own["saved_version_refusals"]==REFUSALS and own["backward_attempts"]==ATTEMPTS
  and own["inputs"]["gate.py"]==CROSS_GATE and own["inputs"]["reference-policy.json"]==REFERENCE_POLICY
  and own["inputs"]["reference-report.json"]==REFERENCE_REPORT
  and own["inputs"]["cases.py"]==CASES and own["inputs"]["oracle-contract.json"]==ORACLE_CONTRACT
  and own["native_qualification_transferred"] is False,"fixed entire additional contract before measurement")
 for name,pin in own["inputs"].items():need(sha((HERE/name).read_bytes())==pin,"complete sealed additional input")
 cases_module=load(HERE/"cases.py","cross1119_frozen_all4014_cases",CASES)
 gate=load(HERE/"gate.py","cross1119_complete_native_and_reference_gate",CROSS_GATE)
 verifier=load(HERE/"verify.py","cross1119_complete_old_gate_inverse",own["inputs"]["verify.py"])
 verification=verifier.verify()
 source_verifier=load(HERE/"qualification_verify.py","cross1119_complete_producer_reader_inverse",own["inputs"]["qualification_verify.py"])
 source_verifier.verify()
 need(verification["derived_gate_sha256"]==CROSS_GATE and verification["original_gate_sha256"]==FROZEN_GATE,
  "entire frozen original gate inverse before any native or Torch execution")
 mixed=ROOT/own["mixed_directory"]
 need(mixed.resolve(strict=True)==mixed and mixed.parent==HERE.parent
  and mixed.name=="integrated_activation1052_mixed_ownership1119","one exact final1119 mixed admission")
 need(sha((mixed/"source-contract.json").read_bytes())==own["mixed_contract_sha256"]
  ==args.expected_source_contract_sha256,"complete original mixed candidate contract")
 producer=load(mixed/"qualify.py","additional1119_frozen_original_mixed_admission",own["mixed_qualifier_sha256"])
 need(args.expected_qualifier_sha256==own["mixed_qualifier_sha256"],"original mixed producer unchanged")
 state=producer.admit(args)
 need(state["profile"]["source_sha256"]==own["source_sha256"]
  and state["profile"]["native_sha256"]==own["native_sha256"]
  and state["profile"]["functions"]==own["functions"]==1119,"actual candidate matches additional gate")
 need(state["own"]["inputs"]["gate.py"]==FROZEN_GATE and state["own"]["inputs"]["cases.py"]==FROZEN_CASES,
  "all original graph fixture and gate bytes unchanged")
 def bind(path,pin=None):
  path=Path(path).resolve(strict=True);raw=state["strict"].read(path,pin);digest=sha(raw)
  row=dict(bytes=len(raw),sha256=digest,mode=path.stat().st_mode&0o777,snapshot="source-inputs/"+digest+".bin")
  need(str(path) not in state["sources"] or state["sources"][str(path)]==row,"one exact source snapshot identity")
  dest=args.output/row["snapshot"]
  if dest.exists():need(dest.read_bytes()==raw,"identical complete duplicate source")
  else:
   with dest.open("xb") as stream:stream.write(raw)
   dest.chmod(0o400)
  state["sources"][str(path)]=row;return raw
 bind(HERE/"source-contract.json",args.expected_additional_contract_sha256)
 for name,pin in own["inputs"].items():bind(HERE/name,pin)
 for path,raw in cases_module.verify_inputs().items():
  need(bind(path,sha(raw))==raw,"complete inherited geometry and new operation identities captured")
 for path,raw in verifier.verify_inputs().items():
  need(bind(path,sha(raw))==raw,"all frozen reference-observer and prior native release source inputs captured")
 oracle=json.loads(bind(HERE/"oracle-contract.json",ORACLE_CONTRACT))
 need(oracle==cases_module.contract() and oracle["comparison"]==state["cases_module"].contract()["comparison"],
  "entire additional oracle contract and unmodified original comparison predicates")
 rows=cases_module.cases();raw_cases=data(rows)
 need(sha(raw_cases)==oracle["generated_cases_sha256"]==own["generated_cases_sha256"]
  and len(rows)==TOTAL and dict(Counter(row["family"] for row in rows))==FAMILIES
  and sum(row["backward_rounds"] for row in rows)==BACKWARDS
  and sum(row.get("expected_backward_refusal",False) for row in rows)==REFUSALS,
  "all exact ordered additional fixture bytes and actual premeasured mutation decisions")
 for path,raw in state["q"].witness.source_inventory([cases_module,gate,verifier,producer,*list(sys.modules.values())]).items():
  need(bind(path,sha(raw))==raw,"every executed additional repository helper captured before Torch")
 (args.output/"additional-cases-input.json").write_bytes(raw_cases)
 dump(args.output/"source-input-manifest.json",state["sources"])
 state.update(original_cases_module=state["cases_module"],cases_module=cases_module,
  additional_cases=rows,additional_own=own,mixed_producer=producer,gate=gate,
  complete_original_gate_inverse=verification,
  additional_contract_sha256=args.expected_additional_contract_sha256)
 state["strict"].progress(args.output,"complete-source-two-cold-and-additional-mixed-admission",cases=TOTAL)
 return state

def main():
 parser=argparse.ArgumentParser(description=__doc__)
 for name in ("build","second-build","output","oracle-lock"):
  parser.add_argument("--"+name,type=lambda value:Path(value).resolve(),required=True)
 for name in ("expected-first-build-sha256","expected-second-build-sha256",
  "expected-qualifier-sha256","expected-source-contract-sha256","expected-additional-contract-sha256"):
  parser.add_argument("--"+name,required=True)
 args=parser.parse_args();state=native=None;processes=[];completed=[];oracle_finished=False;current_index=None
 try:
  state=admit(args);strict,q,ctx=(state[k] for k in ("strict","q","ctx"))
  counters=state["mixed_producer"].new_counters()
  with args.oracle_lock.open("a+b") as lock:
   fcntl.flock(lock.fileno(),fcntl.LOCK_EX)
   torch=strict.start_oracle(state,args.output)
   owners=q.Owners(args.output);Capture=q.capture_session_class(ctx["wire"])
   with (args.output/"reference.jsonl").open("x") as reference_stream, (args.output/"actual.jsonl").open("x") as actual_stream:
    for index,spec in enumerate(state["additional_cases"]):
     current_index=index
     need(spec["index"]==index,"complete ordered additional fixture index")
     if native is None:
      native=Capture(args.build/"heptatorch",args.output/("native-%03d"%(index//BATCH)),owners)
      ctx["count"].initialize(ctx["prod"],ctx["wire"],native,ctx["Memory"],ctx["life"])
     expected=state["gate"].observe(torch,state,spec)
     reference_stream.write(json.dumps(dict(spec=spec,expected=expected),sort_keys=True,allow_nan=False)+"\n")
     reference_stream.flush()
     result=state["gate"].execute(state,native,spec,expected,counters)
     successful=len(result["rounds"])+len(result.get("recovery",{}).get("rounds",[]))
     need(result["backward_refused"]==spec.get("expected_backward_refusal",False)
      and successful==spec["backward_rounds"],"all declared real Saved decisions and successful same-process recoveries")
     actual_stream.write(json.dumps(result,sort_keys=True,allow_nan=False)+"\n");actual_stream.flush()
     completed.append(dict(index=index,family=spec["family"],successes=successful,
      saved_refusals=int(result["backward_refused"])))
     if (index+1)%BATCH==0 or index+1==TOTAL:
      first=index//BATCH*BATCH
      strict.finish_session(native,ctx,args.output,processes,"cross1119-mixed",first,index-first+1);native=None
      strict.progress(args.output,"actual-additional-mixed-native-progress",completed=index+1,total=TOTAL)
   custody=strict.finish_oracle(state,args.output);oracle_finished=True
   need(len(completed)==TOTAL and len(processes)==math.ceil(TOTAL/BATCH)==502,
    "every complete additional fixture and native child")
   need(dict(Counter(row["family"] for row in completed))==FAMILIES
    and sum(row["successes"] for row in completed)==BACKWARDS
    and sum(row["saved_refusals"] for row in completed)==REFUSALS,"all additional real backward and family counts")
   own=state["additional_own"]
   report=dict(schema="heptatorch.cross1119-mixed.strict.v1",
    status="PASS_CROSS4014_GLU_PRELU_NAN_MIXED_GRAPHS",
    source_sha256=own["source_sha256"],native_sha256=own["native_sha256"],functions=own["functions"],
    cases=TOTAL,families=FAMILIES,matrix_graphs=78,matrix_geometries=8,release_graphs=78,
    backward_attempts=ATTEMPTS,backward_successes=BACKWARDS,saved_version_refusals=REFUSALS,
    batch=BATCH,native_processes=len(processes),additional_contract_sha256=state["additional_contract_sha256"],
    mixed_contract_sha256=own["mixed_contract_sha256"],numerical_checks=counters,
    reference_custody=custody,owner_files=owners.records,
    source_input_manifest_sha256=sha((args.output/"source-input-manifest.json").read_bytes()),
    generated_cases_sha256=sha((args.output/"additional-cases-input.json").read_bytes()),
    reference_rows_sha256=sha((args.output/"reference.jsonl").read_bytes()),
    actual_rows_sha256=sha((args.output/"actual.jsonl").read_bytes()),
    native_processes_sha256=sha((args.output/"native-processes.json").read_bytes()),
    native_executed=True,Torch_executed=True,two_complete_cold_builds_checked=True,
    original_comparison_and_unmodified_original_functions_unchanged=True,additional_to_original1092=True,
    complete_original_mixed_gate_inverse_checked=True,complete_original_gate_inverse=state["complete_original_gate_inverse"],
    pre_native_reference_report_sha256=REFERENCE_REPORT,frozen_mutation_policy_sha256=REFERENCE_POLICY,
    every_first_gradient_alias_value_metadata_and_identity_checked=True,
    all_forward_bits_storage_and_versions_unchanged_across_backward=True,
    all_wire_refusals_preserve_complete_Owner=True,
    all_input_weight_seed_and_forward_bits_unchanged_across_backward=True,
    both_PReLU_input_and_weight_gradients_checked=True,shared_input_weight_and_shared_weight_branches_checked=True,
    complete_source_inputs_captured_before_Torch=True,
    mutation_cases=FAMILIES["mutation"],glu_mixed_cases=own["glu_mixed_cases"],
    prelu_mixed_cases=own["prelu_mixed_cases"],nan_to_num_mixed_cases=own["nan_to_num_mixed_cases"],
    NaN_payload_identity_claimed=False,higher_order_AD_claimed=False,
    independent_readback_completed=False,original1092_qualification_transferred=False,
    full_pytorch_rewrite_complete=False)
   dump(args.output/"report.json",report);print(json.dumps({k:report[k] for k in
    ("status","source_sha256","native_sha256","cases","backward_successes","native_processes")},sort_keys=True),flush=True)
 except BaseException:
  original=traceback.format_exc();cleanup=[]
  if native is not None and state is not None:
   try:
    first=(current_index or 0)//BATCH*BATCH
    state["strict"].finish_session(native,state["ctx"],args.output,processes,
     "failed-cross1119-mixed",first,max(0,len(completed)-first))
   except BaseException:cleanup.append(traceback.format_exc())
  if state is not None and "wheel" in state and not oracle_finished:
   try:state["strict"].finish_oracle(state,args.output)
   except BaseException:cleanup.append(traceback.format_exc())
  if args.output.is_dir():dump(args.output/"failure.json",dict(status="FAIL",index=current_index,
   completed_cases=len(completed),traceback=original,cleanup_errors=cleanup,native_processes=processes,
   qualification_transferred=False,full_pytorch_rewrite_complete=False))
  raise
if __name__=="__main__":main()
