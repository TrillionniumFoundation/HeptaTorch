#!/usr/bin/env python3
"""Seal the complete Softplus scalar/AVX2 successor before native compilation."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent


def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--parent-source",type=Path,required=True)
    args=a.parse_args()
    spec=importlib.util.spec_from_file_location("softplus_cpu_seal_projection",HERE/"project.py")
    p=importlib.util.module_from_spec(spec);sys.modules[spec.name]=p
    exec(compile((HERE/"project.py").read_bytes(),str(HERE/"project.py"),"exec",dont_inherit=True,optimize=0),p.__dict__)
    p.need(sys.flags.isolated and not sys.flags.optimize,"isolated enabled sealing")
    parent=p.read(args.parent_source,p.PARENT)
    kernels=b"".join(p.read(HERE/name) for name in p.KERNELS)
    candidate=p.construct(parent,kernels)
    record=dict(schema="heptatorch.softplus-cpu-f32.source-contract.v1",
        parent_source_sha256=p.PARENT,parent_functions=1017,source_sha256=p.sha(candidate),
        functions=p.FUNCTIONS,changed_functions=sorted(p.CHANGED),added_functions=list(p.ADDED),
        kernel_files={name:p.sha(p.read(HERE/name)) for name in p.KERNELS},
        local_inputs={name:p.sha(p.read(HERE/name)) for name in p.LOCAL},
        operation=dict(command=3,wire=p.WIRE,graph=p.GRAPH),
        native_execution_performed=False,numerical_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)
    with (HERE/"source-contract.json").open("x") as f:
        json.dump(record,f,sort_keys=True,indent=2);f.write("\n")
    watched={}
    def bind(path,digest=None):
        raw=p.read(path,digest)
        p.need(path not in watched or watched[path]==raw,"one exact source input identity")
        watched[path]=raw
        return raw
    original,proof=p.verify_source(candidate,bind)
    p.need(proof["whole_actual_to_original800_source_chain_verified"]
           and all(p.read(path)==raw for path,raw in watched.items()),
           "entire source ancestry and immutable complete inputs")
    print(json.dumps(dict(status="SEALED_SOURCE_ONLY",functions=p.FUNCTIONS,
        source_sha256=p.sha(candidate),source_contract_sha256=p.sha(p.read(HERE/"source-contract.json")),
        original800_sha256=p.sha(original)),sort_keys=True),flush=True)


if __name__=="__main__":main()
