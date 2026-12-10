#!/usr/bin/env python3
"""Freeze complete1102 source, exact1083 inverse and full original800 ancestry; no cold build."""
import argparse,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument("--parent-source",required=True,type=Path)
 parser.add_argument("--output-source",required=True,type=Path);args=parser.parse_args()
 if not(sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize and sys.version_info[:2]==(3,12)):
  raise ValueError("isolated unoptimized actual CPython3.12")
 spec=importlib.util.spec_from_file_location("actual1102_source_sealer",HERE/"project.py")
 p=importlib.util.module_from_spec(spec);sys.modules[spec.name]=p
 exec(compile((HERE/"project.py").read_bytes(),str(HERE/"project.py"),"exec",dont_inherit=True,optimize=0),p.__dict__)
 parent=p.read(args.parent_source.resolve(strict=True),p.PARENT);candidate=p.construct(parent)
 changed,added=p.declared_sets()
 record=dict(schema="heptatorch.integrated-activation1102.source-contract.v1",
  parent_source_sha256=p.PARENT,parent_functions=1083,parent_project_sha256=p.BASE_PROJECT,
  parent_contract_sha256=p.BASE_CONTRACT,candidate_source_sha256=p.sha(candidate),candidate_functions=p.FUNCTIONS,
  source_sha256=p.sha(candidate),functions=p.FUNCTIONS,
  component=dict(directory="prelu_f32",project_sha256=p.PRELU_PROJECT,contract_sha256=p.PRELU_CONTRACT,
   source_sha256=p.PRELU_SOURCE,functions=1082,parent_source_sha256=p.COMMON1063),
  operation=dict(command=3,wire=p.WIRE,graph=p.GRAPH),
  changed_functions=sorted(changed),added_functions=sorted(added),
  local_inputs={name:p.sha(p.read(HERE/name)) for name in p.LOCAL},
  native_execution_performed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 with (HERE/"source-contract.json").open("x") as f:json.dump(record,f,sort_keys=True,indent=2);f.write("\n")
 p.need(p.recover_parent(candidate)==parent,"entire actual1083 byte inverse")
 watched={}
 def bind(path,pin=None):
  raw=p.read(path,pin);p.need(path not in watched or watched[path]==raw,"one full source identity")
  watched[path]=raw;return raw
 original,proof=p.verify_source(candidate,bind)
 p.need(proof["whole_actual_to_original800_source_chain_verified"] and
  all(p.read(path)==raw for path,raw in watched.items()),"all full source inputs and complete800 inverse")
 args.output_source.parent.mkdir(parents=True,exist_ok=True)
 with args.output_source.open("xb") as f:f.write(candidate)
 with args.output_source.with_suffix(".source-proof.json").open("x") as f:json.dump(proof,f,sort_keys=True,indent=2);f.write("\n")
 print(json.dumps(dict(status="SEALED_SOURCE_ONLY",source_sha256=p.sha(candidate),functions=p.FUNCTIONS,
  source_contract_sha256=p.sha(p.read(HERE/"source-contract.json")),project_sha256=p.sha(p.read(HERE/"project.py")),
  original800_sha256=p.sha(original),source_input_files=len(watched),native_execution_performed=False)),flush=True)
if __name__=="__main__":main()
