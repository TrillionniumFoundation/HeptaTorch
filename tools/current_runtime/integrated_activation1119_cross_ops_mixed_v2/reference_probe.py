#!/usr/bin/env python3
"""Measure the complete new reference corpus before binding or executing any new native image."""
import argparse
from collections import Counter
import fcntl
import gc
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback
from types import SimpleNamespace
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def data(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def dump(p,v):
 with p.open("xb") as f:f.write(data(v))
def load(p,name,pin):
 raw=p.read_bytes();need(sha(raw)==pin,"complete predeclared reference source")
 spec=importlib.util.spec_from_file_location(name,p);module=importlib.util.module_from_spec(spec);sys.modules[name]=module
 exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),module.__dict__);return module
def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument("--output",required=True,type=lambda s:Path(s).resolve())
 parser.add_argument("--oracle-lock",required=True,type=lambda s:Path(s).resolve())
 parser.add_argument("--expected-reference-contract-sha256",required=True)
 args=parser.parse_args();state=None;oracle_finished=False;current=None;completed=[];decisions=[]
 try:
  need(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12)
   and sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize
   and "torch" not in sys.modules and Path.cwd().resolve()==ROOT,"fresh actual isolated CPython3.12")
  raw=(HERE/"reference-source-contract.json").read_bytes()
  need(sha(raw)==args.expected_reference_contract_sha256,"external premeasurement reference source contract")
  own=json.loads(raw)
  need(own["schema"]=="heptatorch.cross1119-mixed.reference-source.v1"
   and own["cases"]==4014 and own["families"]==dict(matrix=624,mutation=1392,release=810,rollback=1188)
   and own["successful_backward_rounds"]==5826 and own["native_execution_permitted"] is False,
   "exact complete predeclared reference denominator and scope")
  for name,pin in own["inputs"].items():
   need(sha((HERE/name).read_bytes())==pin,"all exact reference producer inputs before admission")
  verifier=load(HERE/"verify.py","cross1119_full_gate_source_verification",own["inputs"]["verify.py"])
  verification=verifier.verify()
  cases=load(HERE/"cases.py","cross1119_fixed_complete_cases",own["inputs"]["cases.py"])
  gate=load(HERE/"gate.py","cross1119_fixed_complete_gate",own["inputs"]["gate.py"])
  probe=(HERE/"observe_without_policy.py").read_bytes()
  need(sha(probe)==own["inputs"]["observe_without_policy.py"],"exact separately derived observer")
  exec(compile(probe,str(HERE/"observe_without_policy.py"),"exec",dont_inherit=True,optimize=0),gate.__dict__)
  rows=cases.raw_cases()
  need(len(rows)==4014 and sha(data(rows))==own["raw_cases_sha256"],"all exact ordered raw reference cases")
  original=own["existing_reference_admission"]
  base=load(ROOT/original["directory"]/"qualify.py","cross1119_existing_strict_reference_admission",
   original["qualifier_sha256"])
  base_args=SimpleNamespace(output=args.output,build=Path(original["first_build"]),second_build=Path(original["second_build"]),
   expected_first_build_sha256=original["first_build_sha256"],expected_second_build_sha256=original["second_build_sha256"],
   expected_qualifier_sha256=original["qualifier_sha256"],expected_source_contract_sha256=original["contract_sha256"])
  state=base.admit(base_args)
  need(state["profile"]["source_sha256"]==original["source_sha256"] and
   state["profile"]["native_sha256"]==original["native_sha256"],"existing pair is only read-only provenance admission")
  def bind(path,pin=None):
   path=Path(path).resolve(strict=True);raw=state["strict"].read(path,pin);digest=sha(raw)
   row=dict(bytes=len(raw),sha256=digest,mode=path.stat().st_mode&0o777,snapshot="source-inputs/"+digest+".bin")
   need(str(path) not in state["sources"] or state["sources"][str(path)]==row,"complete single source byte/mode identity")
   target=args.output/row["snapshot"]
   if target.exists():need(target.read_bytes()==raw,"complete duplicate snapshot")
   else:
    with target.open("xb") as f:f.write(raw)
    target.chmod(0o400)
   state["sources"][str(path)]=row;return raw
  bind(HERE/"reference-source-contract.json",args.expected_reference_contract_sha256)
  for name,pin in own["inputs"].items():bind(HERE/name,pin)
  for path,raw in cases.verify_inputs(False).items():need(bind(path,sha(raw))==raw,"all fixed operator source ABI inputs")
  for path,raw in state["q"].witness.source_inventory([base,verifier,cases,gate,*list(sys.modules.values())]).items():
   need(bind(path,sha(raw))==raw,"all actually executed repository reference helpers captured")
  (args.output/"cross-raw-cases-input.json").write_bytes(data(rows))
  base.dump(args.output/"source-input-manifest.json",state["sources"])
  dump(args.output/"complete-gate-source-inverse.json",verification)
  state.update(original_cases_module=state["cases_module"],cases_module=cases,gate=gate)
  strict=state["strict"]
  with args.oracle_lock.open("a+b") as lock:
   fcntl.flock(lock.fileno(),fcntl.LOCK_EX)
   torch=strict.start_oracle(state,args.output)
   with (args.output/"reference.jsonl").open("x") as stream:
    for index,spec in enumerate(rows):
     current=index;need(spec["index"]==index,"complete ordered reference corpus")
     if spec["family"]=="mutation":
      expected=gate._observe_unclassified(torch,state,spec)
      decisions.append(dict(index=index,mutation_target=spec["mutation_target"],
       expected_backward_refusal=bool(expected["backward_refused"])))
      if expected["backward_refused"]:
       gc.collect();recovery=dict(spec,family="recovery",backward_rounds=1)
       expected["recovery"]=gate._observe_primary(torch,state,recovery)
       need(not expected["recovery"]["backward_refused"],"same real reference permits fresh recovery")
     else:
      expected=gate.observe(torch,state,spec)
      need(not expected["backward_refused"],"all non-mutation real reference calls succeed")
     successes=len(expected["rounds"])+len(expected.get("recovery",{}).get("rounds",[]))
     need(successes==spec["backward_rounds"],"all exact successful actual reference backward rounds")
     stream.write(json.dumps(dict(spec=spec,expected=expected),sort_keys=True,allow_nan=False)+"\n");stream.flush()
     completed.append(dict(index=index,family=spec["family"],successes=successes,
      saved_refusals=int(expected["backward_refused"])))
     if (index+1)%64==0 or index+1==len(rows):
      strict.progress(args.output,"actual-cross4014-reference-progress",completed=index+1,total=len(rows))
   custody=strict.finish_oracle(state,args.output);oracle_finished=True
  need(len(completed)==4014 and dict(Counter(r["family"] for r in completed))==own["families"]
   and sum(r["successes"] for r in completed)==5826 and len(decisions)==1392,"all original fixed reference denominators")
  report=dict(schema="heptatorch.cross1119-mixed.actual-reference.v1",
   status="PASS_ALL4014_ACTUAL_REFERENCE_FIXTURES_ONLY",cases=4014,families=own["families"],
   successful_backward_rounds=5826,saved_version_refusals=sum(r["saved_refusals"] for r in completed),
   backward_attempts=5826+sum(r["saved_refusals"] for r in completed),
   reference_source_contract_sha256=args.expected_reference_contract_sha256,
   cases_source_sha256=own["inputs"]["cases.py"],gate_source_sha256=own["inputs"]["gate.py"],
   raw_cases_sha256=own["raw_cases_sha256"],decisions_sha256=sha(data(decisions)),
   reference_rows_sha256=sha((args.output/"reference.jsonl").read_bytes()),
   source_input_manifest_sha256=sha((args.output/"source-input-manifest.json").read_bytes()),
   complete_original_gate_inverse=verification,reference_custody=custody,
   target_candidate=own["target_candidate"],existing_pair_used_for_read_only_reference_admission=original,
   native_executed=False,compiler_executed=False,Torch_executed=True,
   numerical_native_qualification_transferred=False,full_pytorch_rewrite_complete=False)
  dump(args.output/"report.json",report)
  policy=dict(schema="heptatorch.cross1119-mixed.actual-saved-policy.v1",raw_cases_sha256=own["raw_cases_sha256"],
   mutation_cases=1392,decisions=decisions,reference_report_sha256=sha((args.output/"report.json").read_bytes()),
   reference_source_contract_sha256=args.expected_reference_contract_sha256)
  dump(args.output/"reference-policy.json",policy)
  print(json.dumps(dict(status=report["status"],cases=4014,successful_backward_rounds=5826,
   saved_version_refusals=report["saved_version_refusals"],report_sha256=sha((args.output/"report.json").read_bytes()),
   policy_sha256=sha((args.output/"reference-policy.json").read_bytes()),native_executed=False),sort_keys=True),flush=True)
 except BaseException:
  error=traceback.format_exc();cleanup=[]
  if state is not None and "wheel" in state and not oracle_finished:
   try:state["strict"].finish_oracle(state,args.output)
   except BaseException:cleanup.append(traceback.format_exc())
  if args.output.is_dir() and not (args.output/"failure.json").exists():
   dump(args.output/"failure.json",dict(status="FAIL_REFERENCE_ONLY",index=current,completed_cases=len(completed),
    traceback=error,cleanup_errors=cleanup,native_executed=False,compiler_executed=False))
  raise
if __name__=="__main__":main()
