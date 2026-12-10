#!/usr/bin/env python3
"""Refuse complete-file numerical/pure-reader tampering and any unknown qualification contract field."""
import argparse,copy,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
BINDING="e42ea32e9942a0c00c23df9bc04835760fc5679ddd2c97e9bf3e4fa86cbd46a6"
def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--output",type=Path,required=True);args=parser.parse_args()
 import hashlib
 path=HERE/"binding.py";raw=path.read_bytes()
 if hashlib.sha256(raw).hexdigest()!=BINDING:raise ValueError("frozen complete qualification binding")
 spec=importlib.util.spec_from_file_location("mish1154_handle_source_tamper_binding",path);p=importlib.util.module_from_spec(spec)
 sys.modules[spec.name]=p;exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),p.__dict__)
 watched=p.admit();rows=[]
 edits={
 "qualify_mish.py":[
  ("finite-tolerance","limit = 2e-7 + 2e-6 * abs(wanted)","limit = 2e-7 + 2e-4 * abs(wanted)"),
  ("nan-classification","if math.isnan(actual) or math.isnan(wanted):","if math.isnan(actual) and math.isnan(wanted):"),
  ("zero-bits","if a_bits != b_bits:","if False:"),
  ("seeded-backward","native.run([(29,output,seed)])","native.run([(29,output,root)])"),
  ("version-metadata",'"storage_offset","storage_bytes","version","requires_grad"','"storage_offset","storage_bytes","requires_grad"'),
  ("case-order","rows = case_module.cases()","rows = list(reversed(case_module.cases()))"),
  ("binding-skipped","qualification_inputs = binding.admit()","qualification_inputs = {}"),
  ("candidate-count",'profile["functions"] == 1154','profile["functions"] == 1083'),
 ],
 "read_mish_record.py":[
  ("children",'report["native_processes"] == 167','report["native_processes"] == 166'),
  ("wheel-census",'report["reference_custody"]["installed_after_members"] == 12567','report["reference_custody"]["installed_after_members"] == 12566'),
  ("frame-consumption",'need(replay.frames == process["frames"],','need(replay.frames <= process["frames"],'),
  ("whole-counter-object",'need(counters==report["numerical_checks"],','need(counters["words"]==report["numerical_checks"]["words"],'),
  ("actual-result",'need(actual == actual_rows[index],','need(True,'),
  ("reference-case-order",'cases == case_module.cases()','cases == list(reversed(case_module.cases()))'),
  ("resource-refusal",'result["status"]==3','result["status"] in (0,3)'),
  ("candidate-count",'profile["functions"] == 1154','profile["functions"] == 1083'),
 ]}
 for name,entries in edits.items():
  actual=p.read(HERE/name);variants=[("trailing-byte",actual+b"\n")]
  for label,before,after in entries:variants.append((label,p.replace(actual,before.encode(),after.encode())))
  for label,damaged in variants:
   try:p.verify_driver(name,damaged)
   except ValueError:pass
   else:raise ValueError("damaged complete qualification driver admitted: "+name+"/"+label)
   rows.append(dict(name=name+"/"+label,sha256=p.sha(damaged),complete_source_refused=True))
 p.need(len(rows)==18,"all18 complete producer/reader source mutations")
 contract=json.loads(p.read(HERE/"source-contract.json"));contract_rows=[]
 mutations=[
  ("missing-source",lambda x:x.pop("candidate_source_sha256")),
  ("wrong-source",lambda x:x.update(candidate_source_sha256="0"*64)),
  ("wrong-project",lambda x:x.update(candidate_project_sha256="0"*64)),
  ("wrong-contract",lambda x:x.update(candidate_contract_sha256="0"*64)),
  ("wrong-count",lambda x:x.update(candidate_functions=1083)),
  ("unknown-field",lambda x:x.update(allow_partial=True)),
  ("skipped-case",lambda x:x.update(cases=2631)),
  ("lost-lifecycle",lambda x:x.update(lifecycle_cases=25)),
  ("bool-count",lambda x:x.update(native_processes=True)),
 ]
 for label,mutate in mutations:
  damaged=copy.deepcopy(contract);mutate(damaged)
  try:p.validate_contract(damaged)
  except ValueError:pass
  else:raise ValueError("damaged qualification contract admitted: "+label)
  contract_rows.append(dict(name=label,sha256=p.sha(p.canonical(damaged).encode()),entire_contract_refused=True))
 p.need(len(contract_rows)==9 and all(p.read(path)==raw for path,raw in watched.items()),"all27 refusals and unchanged complete original sources")
 args.output.parent.mkdir(parents=True,exist_ok=True)
 result=dict(status="PASS_QUALIFICATION_SOURCE_CONTROLS_ONLY",candidate_source_sha256=p.SOURCE,
  whole_original_driver_inverse=True,original_numeric_predicates_unchanged=True,source_refusals=18,
  contract_refusals=9,total_refusals=27,source_controls=rows,contract_controls=contract_rows,
  native_execution_performed=False,numerical_qualification_transferred=False,all_inputs_unchanged=True)
 with args.output.open("x") as f:json.dump(result,f,sort_keys=True,indent=2);f.write("\n")
 print(json.dumps({key:result[key] for key in ("status","source_refusals","contract_refusals","total_refusals")}),flush=True)
if __name__=="__main__":main()
