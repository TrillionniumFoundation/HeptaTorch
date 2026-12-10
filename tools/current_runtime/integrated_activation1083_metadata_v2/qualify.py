#!/usr/bin/env python3
"""Actual fixed case804 and metadata-only history/Owner/require-grad controls on one final candidate."""
import argparse,fcntl,hashlib,importlib.util,json,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
GATE="88cefa285e56e20aae594888e6eba33ab0543939a3394e20e8f4f00bd6b000ac"
FROZEN_CASES="6e137579a62f8ed40f0a8a9f08c0a908f308d2fa0bf9ca085469d07f09f64aed"
FROZEN_GATE="d8a790c9acc21f54a9eb2a9cd77e6e51357a838047b348b5d19284277fed4d7e"
def need(value,message):
 if not value:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def data(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def dump(path,value):Path(path).write_bytes(data(value))
def load(path,name,pin):
 raw=Path(path).read_bytes();need(sha(raw)==pin,"complete pinned metadata source: "+str(path))
 spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec)
 sys.modules[name]=module;exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
 return module
def admit(args):
 need(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12)
  and sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize
  and Path.cwd().resolve()==ROOT and "torch" not in sys.modules,"fresh isolated actual CPython3.12")
 raw=(HERE/"source-contract.json").read_bytes()
 need(sha(raw)==args.expected_metadata_contract_sha256,"independent predeclared metadata source contract")
 own=json.loads(raw)
 need(own["schema"]=="heptatorch.metadata804.source.v2" and own["cases"]==1 and own["original_case"]==804
  and own["inputs"]["metadata_gate.py"]==GATE and own["native_qualification_transferred"] is False,
  "fixed additional metadata contract before measurement")
 for name,pin in own["inputs"].items():need(sha((HERE/name).read_bytes())==pin,"complete sealed metadata input")
 module=load(HERE/"metadata_gate.py","metadata804_original_fixed_predicates",GATE)
 mixed=ROOT/own["mixed_directory"]
 need(mixed.resolve(strict=True)==mixed and mixed.parent==HERE.parent
  and mixed.name=="integrated_activation1052_mixed_ownership1083","one exact final1083 mixed admission")
 need(sha((mixed/"source-contract.json").read_bytes())==own["mixed_contract_sha256"]
  ==args.expected_source_contract_sha256,"complete original mixed candidate contract")
 producer=load(mixed/"qualify.py","metadata804_frozen_mixed_admission",own["mixed_qualifier_sha256"])
 need(args.expected_qualifier_sha256==own["mixed_qualifier_sha256"],"original mixed producer unchanged")
 state=producer.admit(args)
 need(state["profile"]["source_sha256"]==own["source_sha256"]
  and state["profile"]["native_sha256"]==own["native_sha256"]
  and state["profile"]["functions"]==own["functions"]==1083,"actual candidate matches metadata gate")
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
 bind(HERE/"source-contract.json",args.expected_metadata_contract_sha256)
 for name,pin in own["inputs"].items():bind(HERE/name,pin)
 spec=state["cases"][804];raw=data(spec)
 need(sha(raw)==own["fixed_case_sha256"] and spec["index"]==804 and module.FROZEN_INDEX==804,
  "exact original case804 with no fixture edits")
 (args.output/"metadata-case-input.json").write_bytes(raw)
 dump(args.output/"source-input-manifest.json",state["sources"])
 state.update(metadata_gate=module,metadata_own=own,metadata_spec=spec,mixed_producer=producer,
  metadata_contract_sha256=args.expected_metadata_contract_sha256)
 state["strict"].progress(args.output,"complete-source-two-cold-and-metadata-admission",cases=1)
 return state
def main():
 parser=argparse.ArgumentParser(description=__doc__)
 for name in ("build","second-build","output","oracle-lock"):
  parser.add_argument("--"+name,type=lambda value:Path(value).resolve(),required=True)
 for name in ("expected-first-build-sha256","expected-second-build-sha256",
  "expected-qualifier-sha256","expected-source-contract-sha256","expected-metadata-contract-sha256"):
  parser.add_argument("--"+name,required=True)
 args=parser.parse_args();state=native=None;processes=[];completed=[];oracle_finished=False
 try:
  state=admit(args);strict,q,ctx=(state[k] for k in ("strict","q","ctx"))
  module=state["metadata_gate"];spec=state["metadata_spec"];counters=state["mixed_producer"].new_counters()
  with args.oracle_lock.open("a+b") as lock:
   fcntl.flock(lock.fileno(),fcntl.LOCK_EX)
   torch=strict.start_oracle(state,args.output)
   owners=q.Owners(args.output);Capture=q.capture_session_class(ctx["wire"])
   expected=module.observe(torch,state,spec)
   dump(args.output/"metadata-reference.json",dict(spec=spec,expected=expected))
   native=Capture(args.build/"heptatorch",args.output/"native-metadata-804",owners)
   ctx["count"].initialize(ctx["prod"],ctx["wire"],native,ctx["Memory"],ctx["life"])
   result=module.execute(state,native,spec,expected,counters)
   need(result["original_case804"]["index"]==804 and result["all_successful_metadata_reads_preserve_complete_Owner"] is True
    and result["requires_grad_toggles_match_actual_reference"] is True and result["invalid_metadata_packets"]==6
    and result["all_invalid_metadata_packets_preserve_complete_Owner"] is True,
    "all unchanged case804 and dedicated metadata predicates")
   actual=dict(index=804,result=result);dump(args.output/"metadata-actual.json",actual);completed.append(actual)
   strict.finish_session(native,ctx,args.output,processes,"metadata-case804",804,1);native=None
   custody=strict.finish_oracle(state,args.output);oracle_finished=True
   need(len(completed)==len(processes)==1,"one full actual native metadata child")
   own=state["metadata_own"]
   report=dict(schema="heptatorch.metadata804.strict.v2",status="PASS_ACTUAL_CASE804_AND_METADATA_HISTORY_ATOMICITY",
    source_sha256=own["source_sha256"],native_sha256=own["native_sha256"],functions=own["functions"],
    cases=1,original_case=804,metadata_control_groups=2,invalid_metadata_packets=6,native_processes=1,
    metadata_contract_sha256=state["metadata_contract_sha256"],mixed_contract_sha256=own["mixed_contract_sha256"],
    numerical_checks=counters,reference_custody=custody,owner_files=owners.records,
    source_input_manifest_sha256=sha((args.output/"source-input-manifest.json").read_bytes()),
    fixed_case_sha256=sha((args.output/"metadata-case-input.json").read_bytes()),
    reference_sha256=sha((args.output/"metadata-reference.json").read_bytes()),
    actual_sha256=sha((args.output/"metadata-actual.json").read_bytes()),
    native_processes_sha256=sha((args.output/"native-processes.json").read_bytes()),
    native_executed=True,Torch_executed=True,two_complete_cold_builds_checked=True,
    original_case_and_full_mixed_gate_unchanged=True,additional_to_original1092=True,
    every_metadata_read_preserves_complete_Owner=True,all_invalid_packets_preserve_complete_Owner=True,
    successful_owner_transport_pointer_identity_required=False,successful_owner_length_and_live_checked=True,
    actual_requires_grad_toggle_reference_checked=True,complete_source_inputs_captured_before_Torch=True,
    independent_readback_completed=False,original1092_qualification_transferred=False,full_pytorch_rewrite_complete=False)
   dump(args.output/"report.json",report);print(json.dumps({k:report[k] for k in
    ("status","source_sha256","native_sha256","cases","invalid_metadata_packets","native_processes")},sort_keys=True),flush=True)
 except BaseException:
  original=traceback.format_exc();cleanup=[]
  if native is not None and state is not None:
   try:state["strict"].finish_session(native,state["ctx"],args.output,processes,"failed-metadata-case804",804,0)
   except BaseException:cleanup.append(traceback.format_exc())
  if state is not None and "wheel" in state and not oracle_finished:
   try:state["strict"].finish_oracle(state,args.output)
   except BaseException:cleanup.append(traceback.format_exc())
  if args.output.is_dir():dump(args.output/"failure.json",dict(status="FAIL",completed_cases=len(completed),
   traceback=original,cleanup_errors=cleanup,native_processes=processes,
   qualification_transferred=False,full_pytorch_rewrite_complete=False))
  raise
if __name__=="__main__":main()
