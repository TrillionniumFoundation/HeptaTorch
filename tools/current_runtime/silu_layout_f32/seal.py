#!/usr/bin/env python3
"""Create-only seal of the two-hook SiLU successor before its own numerical run."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source",type=Path,required=True)
    parser.add_argument("--output-source",type=Path,required=True)
    args=parser.parse_args()
    if not (sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize):
        raise ValueError("isolated unoptimized source sealer")
    path=HERE/"project.py"
    spec=importlib.util.spec_from_file_location("silu_layout_source_sealer",path)
    p=importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),p.__dict__)
    parent=p.read(args.parent_source.resolve(strict=True),p.PARENT)
    candidate=p.construct(parent)
    names=("project.py","source_controls.py","build_pair.py","seal.py","README.md","oracle-contract.json")
    c=dict(schema="heptatorch.silu-layout-f32.source-contract.v1",
        parent_source_sha256=p.PARENT,source_sha256=p.sha(candidate),functions=p.FUNCTIONS,
        parent_project_sha256=p.BASE_PROJECT,parent_contract_sha256=p.BASE_CONTRACT,
        changed_functions=sorted(p.CHANGED),added_functions=[],
        local_inputs={name:p.sha(p.read(HERE/name)) for name in names},
        original_failing_source_preserved=True,original_failed_matrix_reclassified=False,
        numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
    with (HERE/"source-contract.json").open("x") as stream:
        json.dump(c,stream,sort_keys=True,indent=2);stream.write("\n")
    args.output_source.parent.mkdir(parents=True,exist_ok=True)
    with args.output_source.open("xb") as stream:stream.write(candidate)
    p.need(p.apply_extension(parent)==candidate and p.recover_parent(candidate)==parent,
           "whole source reconstruction and inverse")
    print(json.dumps(dict(status="SEALED_SOURCE_ONLY",source_sha256=p.sha(candidate),
        source_contract_sha256=p.sha(p.read(HERE/"source-contract.json")),functions=p.FUNCTIONS)),flush=True)


if __name__ == "__main__":
    main()
