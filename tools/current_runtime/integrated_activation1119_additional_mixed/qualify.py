#!/usr/bin/env python3
"""Actual additional Mish/SELU mixed graphs; reuse the complete frozen original gate."""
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
CASES="08b9e4d2aa39b877a669ed0ee5fc0e76ec5ec10c21e8ba7f67bac6e6a38631b1"
ORACLE_CONTRACT="d20c6495f8c603da5f824597caf3bd66d31c85b17008fde4c13118c02b18d414"
FROZEN_CASES="6e137579a62f8ed40f0a8a9f08c0a908f308d2fa0bf9ca085469d07f09f64aed"
FROZEN_GATE="d8a790c9acc21f54a9eb2a9cd77e6e51357a838047b348b5d19284277fed4d7e"
FAMILIES=dict(matrix=540,release=192,rollback=112)
BATCH=8
TOTAL=844
BACKWARDS=1496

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

def oracle_contract(cases_module):
 expected=cases_module.contract()
 need(expected["candidate_source_sha256"]=="c17b578ffcb56e2895efc4e54c88226499d9a4ce3c2fdc5a525b8240696ff214"
  and expected["functions"]==1083,"complete unchanged prior candidate identity in the frozen fixture generator")
 expected["candidate_source_sha256"]="a34c68c178956dab15d130ace1fae98b6465c6548ab255b6a80409e48e3d2a17"
 expected["functions"]=1119
 return json.loads(json.dumps(expected,sort_keys=True,allow_nan=False))

def admit(args):
 need(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12)
  and sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize
  and Path.cwd().resolve()==ROOT and "torch" not in sys.modules,"fresh isolated actual CPython3.12")
 raw=(HERE/"source-contract.json").read_bytes()
 need(sha(raw)==args.expected_additional_contract_sha256,"independent predeclared additional source contract")
 own=json.loads(raw)
 need(own["schema"]=="heptatorch.final1119.additional-mixed.source.v1"
  and own["cases"]==TOTAL and own["families"]==FAMILIES and own["backward_successes"]==BACKWARDS
  and own["inputs"]["cases.py"]==CASES and own["inputs"]["oracle-contract.json"]==ORACLE_CONTRACT
  and own["native_qualification_transferred"] is False,"fixed entire additional contract before measurement")
 for name,pin in own["inputs"].items():need(sha((HERE/name).read_bytes())==pin,"complete sealed additional input")
 cases_module=load(HERE/"cases.py","additional1119_frozen_mish_selu_cases",CASES)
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
 oracle=json.loads(bind(HERE/"oracle-contract.json",ORACLE_CONTRACT))
 need(oracle==oracle_contract(cases_module) and oracle["comparison"]==state["cases_module"].contract()["comparison"],
  "entire additional oracle contract and unmodified original comparison predicates")
 rows=cases_module.cases();raw_cases=data(rows)
 need(sha(raw_cases)==oracle["generated_cases_sha256"]==own["generated_cases_sha256"]
  and len(rows)==TOTAL and dict(Counter(row["family"] for row in rows))==FAMILIES
  and sum(row["backward_rounds"] for row in rows)==BACKWARDS,"all exact ordered additional fixture bytes")
 for path,raw in state["q"].witness.source_inventory([cases_module,producer,*list(sys.modules.values())]).items():
  need(bind(path,sha(raw))==raw,"every executed additional repository helper captured before Torch")
 (args.output/"additional-cases-input.json").write_bytes(raw_cases)
 dump(args.output/"source-input-manifest.json",state["sources"])
 state.update(original_cases_module=state["cases_module"],cases_module=cases_module,
  additional_cases=rows,additional_own=own,mixed_producer=producer,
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
     need(not result["backward_refused"] and len(result["rounds"])==spec["backward_rounds"],
      "every new declared backward succeeds with all frozen predicates")
     actual_stream.write(json.dumps(result,sort_keys=True,allow_nan=False)+"\n");actual_stream.flush()
     completed.append(dict(index=index,family=spec["family"],successes=len(result["rounds"]),
      saved_refusals=int(result["backward_refused"])))
     if (index+1)%BATCH==0 or index+1==TOTAL:
      first=index//BATCH*BATCH
      strict.finish_session(native,ctx,args.output,processes,"additional1119-mixed",first,index-first+1);native=None
      strict.progress(args.output,"actual-additional-mixed-native-progress",completed=index+1,total=TOTAL)
   custody=strict.finish_oracle(state,args.output);oracle_finished=True
   need(len(completed)==TOTAL and len(processes)==math.ceil(TOTAL/BATCH)==106,
    "every complete additional fixture and native child")
   need(dict(Counter(row["family"] for row in completed))==FAMILIES
    and sum(row["successes"] for row in completed)==BACKWARDS
    and sum(row["saved_refusals"] for row in completed)==0,"all additional real backward and family counts")
   own=state["additional_own"]
   report=dict(schema="heptatorch.final1119.additional-mixed.strict.v1",
    status="PASS_ADDITIONAL844_MISH_SELU_MIXED_GRAPHS",
    source_sha256=own["source_sha256"],native_sha256=own["native_sha256"],functions=own["functions"],
    cases=TOTAL,families=FAMILIES,matrix_graphs=90,matrix_geometries=6,release_graphs=32,
    backward_attempts=BACKWARDS,backward_successes=BACKWARDS,saved_version_refusals=0,
    batch=BATCH,native_processes=len(processes),additional_contract_sha256=state["additional_contract_sha256"],
    mixed_contract_sha256=own["mixed_contract_sha256"],numerical_checks=counters,
    reference_custody=custody,owner_files=owners.records,
    source_input_manifest_sha256=sha((args.output/"source-input-manifest.json").read_bytes()),
    generated_cases_sha256=sha((args.output/"additional-cases-input.json").read_bytes()),
    reference_rows_sha256=sha((args.output/"reference.jsonl").read_bytes()),
    actual_rows_sha256=sha((args.output/"actual.jsonl").read_bytes()),
    native_processes_sha256=sha((args.output/"native-processes.json").read_bytes()),
    native_executed=True,Torch_executed=True,two_complete_cold_builds_checked=True,
    original_full_mixed_gate_and_comparison_unchanged=True,additional_to_original1092=True,
    every_first_gradient_alias_value_metadata_and_identity_checked=True,
    all_forward_bits_storage_and_versions_unchanged_across_backward=True,
    all_wire_refusals_preserve_complete_Owner=True,
    original_root_and_seed_bits_and_all_six_layouts_unchanged=True,
    complete_source_inputs_captured_before_Torch=True,
    mutation_cases=0,glu_mixed_cases=0,NaN_payload_identity_claimed=False,higher_order_AD_claimed=False,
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
     "failed-additional1119-mixed",first,max(0,len(completed)-first))
   except BaseException:cleanup.append(traceback.format_exc())
  if state is not None and "wheel" in state and not oracle_finished:
   try:state["strict"].finish_oracle(state,args.output)
   except BaseException:cleanup.append(traceback.format_exc())
  if args.output.is_dir():dump(args.output/"failure.json",dict(status="FAIL",index=current_index,
   completed_cases=len(completed),traceback=original,cleanup_errors=cleanup,native_processes=processes,
   qualification_transferred=False,full_pytorch_rewrite_complete=False))
  raise
if __name__=="__main__":main()
