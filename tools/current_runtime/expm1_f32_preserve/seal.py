#!/usr/bin/env python3
"""Seal the exact graph82 preserve repair and recompute every original800 ancestor."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--parent-source', type=Path, required=True)
    ap.add_argument('--output-source', type=Path, required=True)
    args = ap.parse_args()
    if not (sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.no_site
            and not sys.flags.optimize and __debug__):
        raise ValueError('isolated unoptimized CPython3.12 source seal')
    path = HERE / 'project.py'
    spec = importlib.util.spec_from_file_location('expm1_preserve_source_sealer', path)
    p = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = p
    exec(compile(path.read_bytes(), str(path), 'exec', dont_inherit=True, optimize=0), p.__dict__)
    parent = p.read(args.parent_source.resolve(strict=True), p.PARENT)
    record = p.declaration(parent)
    raw = (json.dumps(record, sort_keys=True, indent=2) + '\n').encode()
    cp = HERE / 'source-contract.json'
    if cp.exists():
        p.need(p.read(cp) == raw, 'whole existing contract matches exact current declaration')
    else:
        with cp.open('xb') as stream:
            stream.write(raw)
    candidate = p.apply_extension(parent)
    watched = {}
    def bind(path, pin=None):
        path = Path(path)
        body = p.read(path, pin)
        p.need(path not in watched or watched[path] == body, 'one complete physical source identity')
        watched[path] = body
        return body
    original, proof = p.verify_source(candidate, bind)
    p.need(proof['whole_actual_to_original800_source_chain_verified']
           and p.sha(original) == 'aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c'
           and all(p.read(path) == body for path, body in watched.items()),
           'every full source input and original800 inverse unchanged')
    args.output_source.parent.mkdir(parents=True, exist_ok=True)
    with args.output_source.open('xb') as stream:
        stream.write(candidate)
    with args.output_source.with_suffix('.source-proof.json').open('x') as stream:
        json.dump(proof, stream, sort_keys=True, indent=2)
        stream.write('\n')
    snapshot = args.output_source.parent / 'complete-source-inputs'
    snapshot.mkdir(exist_ok=False)
    census = {}
    for path, body in watched.items():
        digest = p.sha(body)
        dst = snapshot / digest
        if dst.exists():
            p.need(p.read(dst) == body, 'complete repeated source snapshot')
        else:
            with dst.open('xb') as stream:
                stream.write(body)
        census[str(path)] = dict(bytes=len(body), sha256=digest,
                                mode=path.lstat().st_mode & 0o7777, snapshot=str(dst))
    manifest = args.output_source.with_suffix('.source-inputs.json')
    with manifest.open('x') as stream:
        json.dump(census, stream, sort_keys=True, indent=2)
        stream.write('\n')
    print(json.dumps(dict(status='SEALED_SOURCE_ONLY', source_sha256=p.sha(candidate),
        functions=p.FUNCTIONS, source_contract_sha256=p.sha(raw),
        original800_sha256=p.sha(original), source_input_files=len(watched),
        complete_source_manifest_sha256=p.sha(p.read(manifest)),
        native_execution_performed=False, numerical_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)), flush=True)


if __name__ == '__main__':
    main()
