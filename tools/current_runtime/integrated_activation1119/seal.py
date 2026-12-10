#!/usr/bin/env python3
"""Seal the complete1119 composition after unchanged original parser and partition admission."""
import argparse,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def main():
 parser=argparse.ArgumentParser(description=__doc__)
 for name in ("parent-source","output"):parser.add_argument("--"+name,type=Path,required=True)
 args=parser.parse_args()
 if not(sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize and sys.version_info[:2]==(3,12)):
  raise ValueError("fixed isolated unoptimized CPython3.12 source seal")
 spec=importlib.util.spec_from_file_location("actual1119_complete_source_seal_project",HERE/"project.py")
 p=importlib.util.module_from_spec(spec);sys.modules[spec.name]=p
 exec(compile((HERE/"project.py").read_bytes(),str(HERE/"project.py"),"exec",dont_inherit=True,optimize=0),p.__dict__)
 parent=p.read(args.parent_source.resolve(strict=True),p.PARENT);candidate=p.construct(parent)
 parsed=p.generic_parse(candidate);changed,added=p.declared_sets()
 p.need(p.recover_parent(candidate)==parent,"whole corrected1102 inverse before sealing")
 p.verify_build_driver({HERE/name:p.read(HERE/name) for name in p.LOCAL})
 contract=dict(schema="heptatorch.integrated-activation1119.source-contract.v1",
  parent_source_sha256=p.PARENT,parent_project_sha256=p.BASE_PROJECT,parent_contract_sha256=p.BASE_CONTRACT,
  parent_functions=1102,functions=p.FUNCTIONS,candidate_functions=p.FUNCTIONS,
  source_sha256=p.sha(candidate),candidate_source_sha256=p.sha(candidate),
  component=dict(directory="nan_to_num_f32_v4",project_sha256=p.NAN_PROJECT,contract_sha256=p.NAN_CONTRACT,
   source_sha256=p.NAN_SOURCE,functions=1080,parent_source_sha256=p.COMMON1063),
  operation=dict(command=3,wire=p.WIRE,graph=p.GRAPH),
  changed_functions=sorted(changed),added_functions=sorted(added),
  original_builder_sha256=p.BUILDER,original_partition_sha256=p.PARTITION,original_parameter_limit=16,
  local_inputs={name:p.sha(p.read(HERE/name)) for name in p.LOCAL},
  native_execution_performed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 encoded=(json.dumps(contract,sort_keys=True,indent=2)+"\n").encode()
 with (HERE/"source-contract.json").open("xb") as f:f.write(encoded)
 args.output.mkdir(parents=True,exist_ok=False);watched={}
 def bind(path,pin=None):
  raw=p.read(path,pin);p.need(path not in watched or watched[path]==raw,"one complete physical source input identity")
  watched[path]=raw;return raw
 original,proof=p.verify_source(candidate,bind)
 p.need(proof["whole_actual_to_original800_source_chain_verified"] and all(p.read(path)==raw for path,raw in watched.items()),
  "entire original800 inverse and every complete physical input unchanged")
 (args.output/"aggregate.hepta").write_bytes(candidate)
 (args.output/"aggregate.source-proof.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n")
 manifest={str(path):dict(bytes=len(raw),sha256=p.sha(raw)) for path,raw in watched.items()}
 (args.output/"source-inputs.json").write_text(json.dumps(manifest,sort_keys=True,indent=2)+"\n")
 result=dict(status="PASS_COMPLETE_SOURCE_SEAL_ONLY",source_sha256=p.sha(candidate),functions=p.FUNCTIONS,
  source_contract_sha256=p.sha(encoded),project_sha256=p.sha(p.read(HERE/"project.py")),
  source_proof_sha256=p.sha((args.output/"aggregate.source-proof.json").read_bytes()),
  source_inputs_sha256=p.sha((args.output/"source-inputs.json").read_bytes()),complete_source_files=len(watched),
  whole_actual_to_original800_source_chain_verified=True,canonical800_sha256=p.sha(original),
  complete_original_parser_passed=True,parsed_blocks=parsed["blocks"],
  complete_corrected1102_inverse=True,complete_nan_component_inverse=True,
  native_execution_performed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 (args.output/"report.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
 print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()
