#!/usr/bin/env python3
"""Run only original native008 batch64..71 against the exact owned1177 cold pair."""
import argparse,fcntl,hashlib,importlib.util,json,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
ORACLE=ROOT.parent/"oracle-replicas/parallel-v2/oracle/bin/python"
LOCK=ROOT.parent/"oracle-replicas/parallel-v2/strict-oracle.lock"
binding=None
def dump(p,v):Path(p).write_bytes(binding.data(v))
def normalized(v):return json.loads(json.dumps(v,sort_keys=True,allow_nan=False))
def run(args):
 global binding
 own_raw=(HERE/"source-contract.json").read_bytes()
 assert hashlib.sha256(own_raw).hexdigest()==args.expected_source_contract_sha256
 own=json.loads(own_raw);path=HERE/"binding.py";raw=path.read_bytes()
 assert hashlib.sha256(raw).hexdigest()==own["inputs"]["binding.py"]
 spec=importlib.util.spec_from_file_location("owned1177_targeted_binding",path)
 binding=importlib.util.module_from_spec(spec);sys.modules[spec.name]=binding
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),binding.__dict__)
 binding.need(sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.dont_write_bytecode
  and __debug__ and not sys.flags.optimize and Path.cwd().resolve()==ROOT and "torch" not in sys.modules,
  "isolated actual original-reference process")
 binding.need(Path(sys.executable).absolute()==ORACLE and args.oracle_lock==LOCK,"exact existing pool2 Python and its own lock")
 fixed=binding.verify(args.expected_source_contract_sha256)
 binding.need(binding.sha(Path(__file__).read_bytes())==args.expected_runner_sha256
  ==fixed["own"]["inputs"]["run_case71.py"],"externally pinned complete targeted producer")
 cold=binding.cold(args.expected_native_sha256)
 binding.need([str(args.build),str(args.second_build)]==cold["builds"]
  and [args.expected_first_build_sha256,args.expected_second_build_sha256]==cold["build_sha256"],
  "caller uses only the one actual successful owned1177 pair")
 producer=binding.load(HERE/"qualify.py","owned1177_original_admit_five_identity_changes",fixed["own"]["inputs"]["qualify.py"])
 binding.need(args.expected_qualifier_sha256==fixed["own"]["inputs"]["qualify.py"],"original derived admission externally pinned")
 state=native=None;processes=[];completed=[];finished=False
 try:
  state=producer.admit(args)
  binding.need(state["profile"]["source_sha256"]==binding.SOURCE and state["profile"]["functions"]==1177
   and state["profile"]["native_sha256"]==args.expected_native_sha256,"same actual declared owned1177 image")
  strict,q,ctx=(state[k] for k in ("strict","q","ctx"))
  def bind(path,pin=None):
   path=Path(path).resolve(strict=True);raw=binding.read(path,pin);digest=binding.sha(raw)
   row=dict(bytes=len(raw),sha256=digest,mode=path.stat().st_mode&0o777,snapshot="source-inputs/"+digest+".bin")
   binding.need(str(path) not in state["sources"] or state["sources"][str(path)]==row,"one source byte/mode identity")
   dest=args.output/row["snapshot"]
   if dest.exists():binding.need(dest.read_bytes()==raw,"complete duplicate snapshot")
   else:
    with dest.open("xb") as f:f.write(raw)
    dest.chmod(0o400)
   state["sources"][str(path)]=row;return raw
  cold=binding.cold(args.expected_native_sha256,bind)
  cross=fixed["cross"]
  bind(binding.CROSS/"source-contract.json",binding.CROSS_CONTRACT)
  for name,pin in cross["inputs"].items():bind(binding.CROSS/name,pin)
  cases=binding.load(binding.CROSS/"cases.py","owned1177_unmodified_cross_cases",binding.CROSS_CASES)
  gate=binding.load(binding.CROSS/"gate.py","owned1177_unmodified_cross_gate",binding.CROSS_GATE)
  verifier=binding.load(binding.CROSS/"verify.py","owned1177_original_cross_inverse",cross["inputs"]["verify.py"])
  proof=verifier.verify()
  binding.need(proof["derived_gate_sha256"]==binding.CROSS_GATE
   and proof["original_gate_sha256"]=="d8a790c9acc21f54a9eb2a9cd77e6e51357a838047b348b5d19284277fed4d7e",
   "entire unchanged original mixed gate inverse")
  for module in (cases,verifier):
   for path,raw in module.verify_inputs().items():binding.need(bind(path,binding.sha(raw))==raw,"all original cross source inputs")
  for path,row in list(binding.READS.items()):bind(Path(path),row["sha256"])
  for path,raw in q.witness.source_inventory([binding,producer,cases,gate,verifier,*list(sys.modules.values())]).items():
   binding.need(bind(path,binding.sha(raw))==raw,"every executed targeted source captured")
  state.update(original_cases_module=state["cases_module"],cases_module=cases,gate=gate,mixed_producer=producer)
  dump(args.output/"source-input-manifest.json",state["sources"])
  dump(args.output/"cold-binding.json",cold)
  dump(args.output/"target-cases.json",fixed["cases"])
  counters=producer.new_counters()
  with args.oracle_lock.open("a+b") as lock:
   fcntl.flock(lock.fileno(),fcntl.LOCK_EX)
   torch=strict.start_oracle(state,args.output)
   owners=q.Owners(args.output);Capture=q.capture_session_class(ctx["wire"])
   native=Capture(args.build/"heptatorch",args.output/"native-008",owners)
   ctx["count"].initialize(ctx["prod"],ctx["wire"],native,ctx["Memory"],ctx["life"])
   with (args.output/"reference.jsonl").open("x") as reference,(args.output/"actual.jsonl").open("x") as actual:
    for spec,frozen in zip(fixed["cases"],fixed["refs"]):
     binding.need(frozen["spec"]==spec,"entire original spec")
     expected=gate.observe(torch,state,spec)
     binding.need(normalized(expected)==frozen["expected"],"every whole original reference field remains equal")
     reference.write(json.dumps(dict(spec=spec,expected=expected),sort_keys=True,allow_nan=False)+"\n");reference.flush()
     result=gate.execute(state,native,spec,expected,counters)
     successful=len(result["rounds"])+len(result.get("recovery",{}).get("rounds",[]))
     binding.need(result["backward_refused"]==spec.get("expected_backward_refusal",False)
      and successful==spec["backward_rounds"],"all original batch backward outcomes")
     actual.write(json.dumps(result,sort_keys=True,allow_nan=False)+"\n");actual.flush()
     completed.append(spec["index"])
     strict.progress(args.output,"targeted-original-native008-progress",completed=completed,total=8)
   strict.finish_session(native,ctx,args.output,processes,"targeted-original-cross-native008",64,8);native=None
   custody=strict.finish_oracle(state,args.output);finished=True
   binding.need(completed==list(range(64,72)) and len(processes)==1,"one entire original batch with exact preceding cases")
   report=dict(schema="heptatorch.owned1177.cross-native008.actual.v1",
    status="PASS_TARGETED_ORIGINAL_BATCH64_TO71_ONLY",source_sha256=binding.SOURCE,
    native_sha256=args.expected_native_sha256,functions=1177,cases=8,indices=completed,primary_failure_index=71,
    native_processes=1,backward_successes=fixed["target"]["backward_successes"],
    saved_version_refusals=fixed["target"]["saved_version_refusals"],batch_first=64,
    source_contract_sha256=args.expected_source_contract_sha256,runner_sha256=args.expected_runner_sha256,
    entire_original_gate_sha256=binding.CROSS_GATE,entire_original_cases_sha256=binding.CROSS_CASES,
    numerical_checks=counters,reference_custody=custody,owner_files=owners.records,
    source_input_manifest_sha256=binding.sha((args.output/"source-input-manifest.json").read_bytes()),
    reference_rows_sha256=binding.sha((args.output/"reference.jsonl").read_bytes()),
    actual_rows_sha256=binding.sha((args.output/"actual.jsonl").read_bytes()),
    native_processes_sha256=binding.sha((args.output/"native-processes.json").read_bytes()),
    exact_previous_frozen_reference_rows_unchanged=True,all_original_native_predicates_unchanged=True,
    two_complete_cold_builds_checked=True,whole_original800_inverse_checked=True,
    native_executed=True,Torch_executed=True,independent_readback_completed=False,
    full4014_executed=False,other_family_qualification_transferred=False,old_failure_reclassified=False,
    full_pytorch_rewrite_complete=False)
   dump(args.output/"report.json",report)
   print(json.dumps({k:report[k] for k in ("status","source_sha256","native_sha256","cases","indices")},sort_keys=True),flush=True)
   return report
 except BaseException:
  original=traceback.format_exc();cleanup=[]
  if native is not None and state is not None:
   try:state["strict"].finish_session(native,state["ctx"],args.output,processes,"failed-targeted-original-native008",64,len(completed))
   except BaseException:cleanup.append(traceback.format_exc())
  if state is not None and "wheel" in state and not finished:
   try:state["strict"].finish_oracle(state,args.output)
   except BaseException:cleanup.append(traceback.format_exc())
  if args.output.is_dir():dump(args.output/"failure.json",dict(status="FAIL",completed_indices=completed,
   traceback=original,cleanup_errors=cleanup,native_processes=processes,old_failure_reclassified=False))
  raise
if __name__=="__main__":
 p=argparse.ArgumentParser()
 for n in ("build","second-build","output","oracle-lock"):p.add_argument("--"+n,type=lambda v:Path(v).resolve(),required=True)
 for n in ("expected-first-build-sha256","expected-second-build-sha256","expected-native-sha256",
           "expected-qualifier-sha256","expected-source-contract-sha256","expected-runner-sha256"):p.add_argument("--"+n,required=True)
 run(p.parse_args())
