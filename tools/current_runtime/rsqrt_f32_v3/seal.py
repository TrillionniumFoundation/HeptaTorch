#!/usr/bin/env python3
"""Seal complete rsqrt/F32 bytes and the original800 inverse before native execution."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--parent-source', type=Path, required=True)
    parser.add_argument('--output-source', type=Path, required=True)
    args = parser.parse_args()
    if not (sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize and sys.version_info[:2] == (3, 12)):
        raise ValueError('isolated unoptimized CPython3.12 source seal')
    spec = importlib.util.spec_from_file_location('rsqrt_source_sealer', HERE / 'project.py')
    p = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = p
    exec(compile((HERE / 'project.py').read_bytes(), str(HERE / 'project.py'),
                 'exec', dont_inherit=True, optimize=0), p.__dict__)
    parent = p.read(args.parent_source.resolve(strict=True), p.PARENT)
    kernels = b''.join(p.read(HERE / name) for name in p.KERNELS)
    candidate = p.construct(parent, kernels)
    record = dict(schema='heptatorch.rsqrt-f32.source-contract.v1',
        parent_source_sha256=p.PARENT, parent_functions=p.PARENT_FUNCTIONS,
        candidate_source_sha256=p.sha(candidate), candidate_functions=p.FUNCTIONS,
        source_sha256=p.sha(candidate), functions=p.FUNCTIONS,
        operation={'command': 3, 'wire': p.WIRE, 'graph': p.GRAPH},
        changed_functions=sorted(p.CHANGED), added_functions=sorted(p.ADDED),
        parent_project_sha256=p.BASE_PROJECT, parent_contract_sha256=p.BASE_CONTRACT,
        kernel_files={name: p.sha(p.read(HERE / name)) for name in p.KERNELS},
        local_inputs={name: p.sha(p.read(HERE / name)) for name in p.LOCAL},
        native_execution_performed=False, numerical_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)
    contract_bytes = (json.dumps(record, sort_keys=True, indent=2) + '\n').encode()
    contract_path = HERE / 'source-contract.json'
    if contract_path.exists():
        p.need(p.read(contract_path) == contract_bytes, 'existing complete contract is exactly identical')
    else:
        with contract_path.open('xb') as stream:
            stream.write(contract_bytes)
    p.need(p.recover_parent(candidate) == parent, 'whole frozen final1177 inverse')
    watched = {}
    def bind(path, digest=None):
        raw = p.read(path, digest)
        p.need(path not in watched or watched[path] == raw, 'one complete physical source identity')
        watched[path] = raw
        return raw
    original, proof = p.verify_source(candidate, bind)
    p.need(proof['whole_actual_to_original800_source_chain_verified']
           and all(p.read(path) == raw for path, raw in watched.items()),
           'every complete original800 ancestry input unchanged')
    args.output_source.parent.mkdir(parents=True, exist_ok=True)
    with args.output_source.open('xb') as stream:
        stream.write(candidate)
    with args.output_source.with_suffix('.source-proof.json').open('x') as stream:
        json.dump(proof, stream, sort_keys=True, indent=2)
        stream.write('\n')
    print(json.dumps(dict(status='SEALED_SOURCE_ONLY', source_sha256=p.sha(candidate),
        functions=p.FUNCTIONS, source_contract_sha256=p.sha(contract_bytes),
        original800_sha256=p.sha(original), source_input_files=len(watched),
        numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)), flush=True)


if __name__ == '__main__':
    main()
