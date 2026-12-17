#!/usr/bin/env python3
"""Recompose the exact2553 donor from the restored2547 source, without execution."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = '021d62103c57c404f81f7de375fde2fb7507529412f1e1bae8fd4f3dcb8cb6cb'
SOURCE = '4d78f900c395ba41c71514340b77cbcc75643e3715002a25ce60cc6ae5eaf37d'


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--parent', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    source_path = ROOT / 'tools/current_runtime/rankn_logical_not_v2/compose.py'
    original = source_path.read_bytes()
    spec = importlib.util.spec_from_file_location('common2699_frozen2553_donor_composition', source_path)
    composer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(composer)
    source, proof = composer.compose(args.parent, PARENT)
    composer.need(hashlib.sha256(source).hexdigest() == SOURCE and len(composer.functions(source)) == 2553
                  and composer.inverse(source, PARENT) == args.parent.read_bytes(),
                  'whole fixed2553 donor and every original2547 source byte')
    composer.need(source_path.read_bytes() == original, 'whole original composer unchanged')
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / 'aggregate.hepta').write_bytes(source)
    report = dict(schema='heptatorch.common2699.fixed2553-donor-source-only.v1',
        status='PASS_EXACT2553_DONOR_COMPLETE2547_INVERSE', source_sha256=SOURCE,
        source_bytes=len(source), functions=2553, complete_original_source_admission=proof,
        composer=dict(bytes=len(original), sha256=hashlib.sha256(original).hexdigest()),
        compiler_executed=False, native_executed=False, Torch_executed=False,
        donor_numerical_qualification_transferred=False)
    (args.output / 'report.json').write_text(json.dumps(report, sort_keys=True, indent=2) + '\n')
    print(json.dumps({key: report[key] for key in ('status', 'source_sha256', 'source_bytes', 'functions')}))


if __name__ == '__main__': main()
