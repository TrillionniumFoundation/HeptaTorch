#!/usr/bin/env python3
"""Seal all exact negative1221 component sources and restore canonical800."""
import argparse,importlib.util,json,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
def save(path,value):
 with path.open("x") as f:json.dump(value,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def main():
 a=argparse.ArgumentParser(description=__doc__)
 for name in ("parent-source","output"):a.add_argument("--"+name,type=Path,required=True)
 args=a.parse_args()
 if not(sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize and sys.version_info[:2]==(3,12)):
  raise ValueError("fixed isolated unoptimized CPython3.12")
 args.output.mkdir(parents=True,exist_ok=False)
 try:
  spec=importlib.util.spec_from_file_location("negative1221_complete_source_seal_project",HERE/"project.py")
  p=importlib.util.module_from_spec(spec);sys.modules[spec.name]=p
  exec(compile((HERE/"project.py").read_bytes(),str(HERE/"project.py"),"exec"),p.__dict__)
  parent=p.read(args.parent_source.resolve(strict=True),p.PARENT);candidate=p.construct(parent)
  parsed=p.generic_parse(candidate);p.need(p.recover_parent(candidate)==parent,"complete common1217 parent inverse")
  p.verify_framework({HERE/name:p.read(HERE/name) for name in p.LOCAL})
  value=p.expected_contract();raw=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
  contract_path=HERE/"source-contract.json"
  if contract_path.exists():p.need(p.read(contract_path)==raw,"complete precomputed contract must match all current source bytes")
  else:
   with contract_path.open("xb") as f:f.write(raw)
  (args.output/"aggregate.hepta").write_bytes(candidate);watched={}
  def bind(path,pin=None):
   value=p.read(path,pin);p.need(path not in watched or watched[path]==value,"one complete physical input")
   watched[path]=value;return value
  original,proof=p.verify_source(candidate,bind)
  p.need(proof["whole_actual_to_original800_source_chain_verified"] and
   all(p.read(path)==value for path,value in watched.items()),"whole canonical800 inverse and unchanged source bytes")
  save(args.output/"aggregate.source-proof.json",proof)
  save(args.output/"source-inputs.json",{str(path):dict(bytes=len(value),sha256=p.sha(value)) for path,value in watched.items()})
  result=dict(status="PASS_COMPLETE1221_NEGATIVE_SOURCE_SEAL_ONLY",source_sha256=p.sha(candidate),functions=p.FUNCTIONS,
   source_contract_sha256=p.sha(raw),project_sha256=p.sha(p.read(HERE/"project.py")),
   source_proof_sha256=p.sha((args.output/"aggregate.source-proof.json").read_bytes()),
   source_inputs_sha256=p.sha((args.output/"source-inputs.json").read_bytes()),complete_source_files=len(watched),
   whole_actual_to_original800_source_chain_verified=True,canonical800_sha256=p.sha(original),
   complete_common1217_byte_inverse=True,all_declared_changed_and_added_sources_restored_exactly=True,
   all1221_function_ssa_unique=True,blocks=parsed["blocks"],added_functions=len(p.ADDED),changed_parent_functions=len(p.CHANGED),
   additional_alpha_renames=0,native_execution_performed=False,numerical_qualification_transferred=False,
   full_pytorch_rewrite_complete=False)
  save(args.output/"report.json",result);print(json.dumps(result,sort_keys=True),flush=True)
 except BaseException:
  save(args.output/"failure.json",dict(status="FAIL",traceback=traceback.format_exc(),
   native_execution_performed=False,numerical_qualification_transferred=False));raise
if __name__=="__main__":main()
