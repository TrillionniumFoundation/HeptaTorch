#!/usr/bin/env python3
"""Seal the actual combined source and complete original800 ancestry; no native qualification."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source",type=Path,required=True)
    parser.add_argument("--output-source",type=Path,required=True)
    args=parser.parse_args()
    if not(sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize and sys.version_info[:2]==(3,12)):
        raise ValueError("isolated unoptimized CPython3.12 source seal")
    spec=importlib.util.spec_from_file_location("actual1083_source_sealer",HERE/"project.py")
    p=importlib.util.module_from_spec(spec);sys.modules[spec.name]=p
    exec(compile((HERE/"project.py").read_bytes(),str(HERE/"project.py"),"exec",
                 dont_inherit=True,optimize=0),p.__dict__)
    parent=p.read(args.parent_source.resolve(strict=True),p.PARENT)
    candidate=p.construct(parent);changed,added=p.declared_sets()
    record=dict(schema="heptatorch.integrated-activation1083.source-contract.v1",
        parent_source_sha256=p.PARENT,parent_functions=1063,
        candidate_source_sha256=p.sha(candidate),candidate_functions=p.FUNCTIONS,
        source_sha256=p.sha(candidate),functions=p.FUNCTIONS,
        parent_project_sha256=p.BASE_PROJECT,parent_contract_sha256=p.BASE_CONTRACT,
        components=p.COMPONENTS,
        operations=[dict(command=3,wire=65554,graph=75),dict(command=3,wire=65555,graph=76)],
        changed_functions=sorted(changed),added_functions=sorted(added),
        local_inputs={name:p.sha(p.read(HERE/name)) for name in p.LOCAL},
        native_execution_performed=False,numerical_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)
    with (HERE/"source-contract.json").open("x") as stream:
        json.dump(record,stream,sort_keys=True,indent=2);stream.write("\n")
    p.need(p.recover_parent(candidate)==parent,"entire actual three-layer inverse")
    watched={}
    def bind(path,digest=None):
        raw=p.read(path,digest)
        p.need(path not in watched or watched[path]==raw,"one complete physical source identity")
        watched[path]=raw;return raw
    original,proof=p.verify_source(candidate,bind)
    p.need(proof["whole_actual_to_original800_source_chain_verified"]
           and all(p.read(path)==raw for path,raw in watched.items()),"complete original800 ancestry unchanged")
    args.output_source.parent.mkdir(parents=True,exist_ok=True)
    with args.output_source.open("xb") as stream:stream.write(candidate)
    with args.output_source.with_suffix(".source-proof.json").open("x") as stream:
        json.dump(proof,stream,sort_keys=True,indent=2);stream.write("\n")
    print(json.dumps(dict(status="SEALED_SOURCE_ONLY",source_sha256=p.sha(candidate),functions=p.FUNCTIONS,
        source_contract_sha256=p.sha(p.read(HERE/"source-contract.json")),
        project_sha256=p.sha(p.read(HERE/"project.py")),original800_sha256=p.sha(original),
        source_input_files=len(watched),numerical_qualification_transferred=False)),flush=True)
if __name__=="__main__":main()
