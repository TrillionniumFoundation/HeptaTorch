#!/usr/bin/env python3
"""Capture every present bound external source without changing any original physical input."""
import argparse
import importlib.util
import json
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIXED = HERE.parent / 'fixed_torch_ci_v2'
_spec = importlib.util.spec_from_file_location('retainedview160_bound_source_capture_common', FIXED / 'common.py')
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
need = common.need

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--environment', type=Path, required=True)
    parser.add_argument('--observation', type=Path, required=True)
    args = parser.parse_args()
    environment = args.environment.absolute()
    observation = args.observation.absolute()
    observation.mkdir(parents=True, exist_ok=True)
    output = observation / 'complete-bound-source-copies'
    output.mkdir(exist_ok=False)
    (output / 'originals').mkdir()
    paths = {str(path.resolve(strict=True)) for path in HERE.iterdir() if path.is_file()}
    declarations = {}
    evidence = []
    candidates = [
        (observation / 'source/profile.json', ('inputs',)),
        (observation / 'report.json', ('source_inputs',)),
        (observation / 'actual/retainedview160-report.json', ('source_inputs', 'original_provenance_inputs')),
        (observation / 'actual/report.json', ('inputs',)),
    ]
    for path, keys in candidates:
        if not path.is_file():
            evidence.append(dict(path=str(path), present=False))
            continue
        raw = common.read(path)
        value = json.loads(raw)
        evidence.append(dict(path=str(path), present=True, **common.bytes_pin(raw)))
        for key in keys:
            rows = value.get(key, {})
            need(isinstance(rows, dict), 'complete bound input map')
            for original, declared in rows.items():
                paths.add(original)
                declarations.setdefault(original, []).append(dict(report=str(path), key=key, expected=declared))
    rows = {}
    for original in sorted(paths):
        path = Path(original).absolute()
        if path.is_relative_to(environment) or path.is_relative_to(observation) or path.is_relative_to(FIXED.resolve(strict=True)):
            rows[original] = dict(present=path.is_file(), captured_by_complete_fixed_freeze=True,
                current=None if not path.is_file() else common.identity(path),
                declarations=declarations.get(original, []))
            continue
        if not path.is_file():
            rows[original] = dict(present=False, captured_by_complete_fixed_freeze=False,
                declarations=declarations.get(original, []))
            continue
        before = common.identity(path)
        name = 'originals/%06d.bin' % len(rows)
        target = output / name
        with path.open('rb') as source, target.open('xb') as destination:
            while block := source.read(common.CHUNK):
                destination.write(block)
        os.chmod(target, before['mode'])
        need(common.identity(path) == before and common.simple(common.identity(target)) == common.simple(before)
             and common.identity(target)['mode'] == before['mode'],
             'whole original unchanged while every byte and original mode is copied')
        rows[original] = dict(present=True, captured_by_complete_fixed_freeze=False,
            copy=name, original=before, copy_identity=common.identity(target),
            declarations=declarations.get(original, []),
            copied_bytes_are_original_physical_identity=False)
    missing = [name for name, row in rows.items() if not row['present']]
    result = dict(schema='heptatorch.retainedview160.complete-bound-source-copies.v1',
        status='PASS_ALL_PRESENT_BOUND_SOURCE_BYTES_AND_MODES_CAPTURED',
        originals=rows, candidate_reports=evidence, missing_original_paths=missing,
        all_declared_paths_present=not missing, copies_have_explicit_distinct_physical_identities=True,
        source_native_or_Torch_qualification_inferred=False)
    common.save(output / 'manifest.json', result)
    print(json.dumps(dict(status=result['status'], bound_paths=len(rows),
        copied_sources=sum('copy' in row for row in rows.values()), missing_original_paths=missing)), flush=True)

if __name__ == '__main__':
    main()
