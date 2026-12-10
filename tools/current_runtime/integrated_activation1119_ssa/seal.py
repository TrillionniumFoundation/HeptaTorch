#!/usr/bin/env python3
"""Seal a complete lossless SSA correction and rederive the original800 source."""
import argparse,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def main():
 a=argparse.ArgumentParser(description=__doc__)
 for name in ("parent-source","output"):a.add_argument("--"+name,type=Path,required=True)
 args=a.parse_args()
 if not(sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize and sys.version_info[:2]==(3,12)):
  raise ValueError("fixed isolated unoptimized CPython3.12")
 spec=importlib.util.spec_from_file_location("actual1119_ssa_complete_source_seal_project",HERE/"project.py")
 p=importlib.util.module_from_spec(spec);sys.modules[spec.name]=p
 exec(compile((HERE/"project.py").read_bytes(),str(HERE/"project.py"),"exec"),p.__dict__)
 parent=p.read(args.parent_source.resolve(strict=True),p.PARENT);candidate=p.construct(parent)
 parsed=p.generic_parse(candidate);p.need(p.recover_parent(candidate)==parent,"whole actual1119 source inverse")
 p.verify_build_driver({HERE/name:p.read(HERE/name) for name in p.LOCAL})
 value=dict(schema="heptatorch.integrated-activation1119-ssa.source-contract.v1",
  parent_source_sha256=p.PARENT,parent_project_sha256=p.BASE_PROJECT,parent_contract_sha256=p.BASE_CONTRACT,
  parent_functions=p.FUNCTIONS,functions=p.FUNCTIONS,candidate_functions=p.FUNCTIONS,
  source_sha256=p.sha(candidate),candidate_source_sha256=p.sha(candidate),changed_functions=sorted(p.CHANGED),
  added_functions=[],alpha_sha256=p.ALPHA,derivation_sha256=p.DERIVATION,
  original_builder_sha256=p.BUILDER,original_partition_sha256=p.PARTITION,
  original_compiler_sha256=p.COMPILER,original_parameter_limit=16,
  local_inputs={name:p.sha(p.read(HERE/name)) for name in p.LOCAL},
  native_execution_performed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 raw=(json.dumps(value,sort_keys=True,indent=2)+"\n").encode()
 with (HERE/"source-contract.json").open("xb") as f:f.write(raw)
 args.output.mkdir(parents=True,exist_ok=False);watched={}
 def bind(path,pin=None):
  value=p.read(path,pin);p.need(path not in watched or watched[path]==value,"one complete physical input")
  watched[path]=value;return value
 original,proof=p.verify_source(candidate,bind)
 p.need(proof["whole_actual_to_original800_source_chain_verified"] and all(p.read(path)==value for path,value in watched.items()),
 "whole original800 inverse and all input bytes unchanged")
 (args.output/"aggregate.hepta").write_bytes(candidate)
 def save(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2)+"\n")
 save(args.output/"aggregate.source-proof.json",proof)
 save(args.output/"source-inputs.json",{str(path):dict(bytes=len(value),sha256=p.sha(value)) for path,value in watched.items()})
 result=dict(status="PASS_COMPLETE_SSA_SOURCE_SEAL_ONLY",source_sha256=p.sha(candidate),functions=p.FUNCTIONS,
  source_contract_sha256=p.sha(raw),project_sha256=p.sha(p.read(HERE/"project.py")),
  source_proof_sha256=p.sha((args.output/"aggregate.source-proof.json").read_bytes()),
  source_inputs_sha256=p.sha((args.output/"source-inputs.json").read_bytes()),complete_source_files=len(watched),
  whole_actual_to_original800_source_chain_verified=True,canonical800_sha256=p.sha(original),
  complete_actual1119_byte_inverse=True,all1119_function_ssa_unique=True,blocks=parsed["blocks"],
  native_execution_performed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 save(args.output/"report.json",result);print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()
