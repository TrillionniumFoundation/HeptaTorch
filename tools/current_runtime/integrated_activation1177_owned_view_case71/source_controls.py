#!/usr/bin/env python3
"""Actual source/admission rejection controls only; no Torch/native execution."""
import argparse,copy,hashlib,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def main(args):
 assert sys.flags.isolated and sys.flags.dont_write_bytecode and __debug__ and sys.version_info[:2]==(3,12)
 own_raw=(HERE/"source-contract.json").read_bytes()
 assert hashlib.sha256(own_raw).hexdigest()==args.expected_source_contract_sha256
 own=json.loads(own_raw);path=HERE/"binding.py";raw=path.read_bytes()
 assert hashlib.sha256(raw).hexdigest()==own["inputs"]["binding.py"]
 spec=importlib.util.spec_from_file_location("owned1177_target_source_controls",path)
 module=importlib.util.module_from_spec(spec);sys.modules[spec.name]=module
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
 fixed=module.verify(args.expected_source_contract_sha256)
 assert fixed["target"]["indices"]==list(range(64,72)) and fixed["target"]["cases"]==8
 rows=[]
 def refuse(label,operation):
  try:operation()
  except (AssertionError,ValueError,KeyError,IndexError,TypeError) as error:
   rows.append(dict(control=label,rejected=True,exception=type(error).__name__,message=str(error)))
  else:raise AssertionError("control unexpectedly accepted: "+label)
 def changed_file(name,raw,rebalance=True):
  overrides={name:raw}
  if rebalance:
   fresh=copy.deepcopy(own);fresh["inputs"][name]=module.sha(raw)
   overrides["source-contract.json"]=module.data(fresh)
  return overrides
 def check_file(label,name,raw,rebalance=True):
  overrides=changed_file(name,raw,rebalance)
  refuse(label,lambda:module.verify(None,overrides))
 for name in sorted(own["inputs"]):
  original=(HERE/name).read_bytes()
  check_file("complete-source-byte:"+name,name,original+b"\n",False)
 for name in json.loads((module.PARENT/"source-contract.json").read_bytes())["inputs"]:
  if name!="qualify.py":
   check_file("unchanged-original-body:"+name,name,(HERE/name).read_bytes()+b"\n")
 for before,after in module.EDITS:
  current=(HERE/"qualify.py").read_text()
  assert current.count(after)==1
  check_file("only-explicit-identity:"+after[:60],"qualify.py",current.replace(after,before).encode())
 target=fixed["target"]
 mutations={
  "indices":list(range(63,71)),"cases":7,"primary_failure_index":70,"native_processes":2,"batch_first":63,
  "backward_successes":target["backward_successes"]+1,"saved_version_refusals":target["saved_version_refusals"]+1,
  "original_generated_cases_sha256":"0"*64,"selected_cases_sha256":"0"*64,"frozen_reference_sha256":"0"*64,
  "cross_source_contract_sha256":"0"*64,"entire_original_gate_sha256":"0"*64,
  "entire_original_cases_sha256":"0"*64,"main4014_qualification_claimed":True}
 for key,value in mutations.items():
  bad=dict(target,**{key:value});check_file("target-contract:"+key,"target-contract.json",module.data(bad))
 bad=dict(target,unknown=True);check_file("target-contract:unknown-field","target-contract.json",module.data(bad))
 for label,refs in [
  ("order",list(reversed(fixed["refs"]))),("missing",fixed["refs"][:-1])]:
  changed=b"".join((json.dumps(row,sort_keys=True,allow_nan=False)+"\n").encode() for row in refs)
  check_file("reference:"+label,"frozen-reference.jsonl",changed)
 def alter_version(value):
  if isinstance(value,dict):
   if "version" in value and type(value["version"]) is int:value["version"]+=1;return True
   return any(alter_version(v) for v in value.values())
  if isinstance(value,list):return any(alter_version(v) for v in value)
  return False
 refs=copy.deepcopy(fixed["refs"])
 assert alter_version(refs[-1]["expected"]["rounds"][0]["gradients"]["root"])
 check_file("reference:root-gradient-version","frozen-reference.jsonl",b"".join((json.dumps(row,sort_keys=True,allow_nan=False)+"\n").encode() for row in refs))
 # Change one entire complete reference object without assuming its internal snapshot representation.
 refs=copy.deepcopy(fixed["refs"]);refs[-1]["expected"]["unexpected_field"]=1
 check_file("reference:extra-field","frozen-reference.jsonl",b"".join((json.dumps(row,sort_keys=True,allow_nan=False)+"\n").encode() for row in refs))
 for key,value in [("candidate_functions",1173),("candidate_source_sha256","0"*64),
                   ("candidate_project_sha256","0"*64),("candidate_contract_sha256","0"*64)]:
  bad=dict(own,**{key:value});refuse("source-contract:"+key,lambda b=bad:module.verify(None,{"source-contract.json":module.data(b)}))
 # Pure explicit metadata-gate models: these are not physical cold success evidence.
 native="a"*64;pins=["b"*64,"c"*64];pair_sha="d"*64
 stage=dict(name="two-cold-build-pair",exit_code=0,stdout_EOF=True,stderr_EOF=True,timed_out=False)
 chain=dict(status="PASS_COMPLETE_SOURCE_READBACK_AND_TWO_COLD_BUILDS_ONLY",source_sha256=module.SOURCE,
  project_sha256=module.PROJECT,source_contract_sha256=module.CONTRACT,functions=1177,native_sha256=native,
  pair_report_sha256=pair_sha,build_sha256=pins,native_runtime_executed=False,Torch_executed=False,
  automatic_retry=False,numerical_qualification_transferred=False,processes=[stage])
 terminal=dict(job_id="1a262bab16d-10ced-5f2e",state="succeeded",exit_code=0,
  output_complete=True,output_durable=True,terminal_publication_confirmed=True,timed_out=False,cancelled=False,
  automatic_retry=False,log_synced={"stdout":True,"stderr":True},log_truncated={"stdout":False,"stderr":False},
  log_errors={"stdout":None,"stderr":None})
 pair=dict(status="PASS_TWO_COLD_BUILDS_ONLY",source_sha256=module.SOURCE,functions=1177,native_sha256=native,build_sha256=pins)
 assert module.verify_cold_records(chain,terminal,pair,native,pins,pair_sha)
 for role,field,value in [
  ("chain","status","FAIL"),("chain","source_sha256","0"*64),("chain","project_sha256","0"*64),
  ("chain","source_contract_sha256","0"*64),("chain","functions",1173),("chain","native_sha256","0"*64),
  ("chain","pair_report_sha256","0"*64),("chain","build_sha256",list(reversed(pins))),
  ("chain","native_runtime_executed",True),("chain","Torch_executed",True),
  ("chain","automatic_retry",True),("chain","numerical_qualification_transferred",True),
  ("chain","processes",[]),("terminal","job_id","old-cold"),("terminal","state","running"),
  ("terminal","exit_code",1),("terminal","output_complete",False),("terminal","output_durable",False),
  ("terminal","terminal_publication_confirmed",False),("terminal","timed_out",True),
  ("terminal","cancelled",True),("terminal","automatic_retry",True),
  ("terminal","log_synced",{"stdout":True,"stderr":False}),
  ("terminal","log_truncated",{"stdout":False,"stderr":True}),
  ("terminal","log_errors",{"stdout":None,"stderr":"error"}),
  ("pair","status","FAIL"),("pair","source_sha256","0"*64),("pair","functions",1173),
  ("pair","native_sha256","0"*64),("pair","build_sha256",list(reversed(pins)))]:
  objects=dict(chain=copy.deepcopy(chain),terminal=copy.deepcopy(terminal),pair=copy.deepcopy(pair))
  objects[role][field]=value
  refuse("cold-record:"+role+"."+field,lambda o=objects:module.verify_cold_records(o["chain"],o["terminal"],o["pair"],native,pins,pair_sha))
 for key,value in [("name","different-stage"),("exit_code",1),("stdout_EOF",False),("stderr_EOF",False),("timed_out",True)]:
  bad=copy.deepcopy(chain);bad["processes"][0][key]=value
  refuse("cold-stage:"+key,lambda b=bad:module.verify_cold_records(b,terminal,pair,native,pins,pair_sha))
 assert "torch" not in sys.modules
 args.output.mkdir(parents=True,exist_ok=False)
 report=dict(status="PASS_EXACT_SOURCE_BINDING_AND_REJECTION_CONTROLS_ONLY",source_contract_sha256=args.expected_source_contract_sha256,
  primary_failure_index=71,indices=list(range(64,72)),native_cases_pending=8,
  source_whole_old_admission_inverse=True,source_whole_old_reader_inverse=True,
  untouched_original4014_generator_and_gate=True,positive_controls=2,negative_controls=len(rows),controls=rows,
  cold_record_tests_are_explicit_source_models=True,native_executed=False,Torch_executed=False,
  no_broad_family_or_full4014_qualification=True)
 (args.output/"report.json").write_bytes(module.data(report))
 print(json.dumps({k:report[k] for k in ("status","positive_controls","negative_controls","indices")},sort_keys=True),flush=True)
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--expected-source-contract-sha256",required=True);p.add_argument("--output",type=Path,required=True)
 main(p.parse_args())
