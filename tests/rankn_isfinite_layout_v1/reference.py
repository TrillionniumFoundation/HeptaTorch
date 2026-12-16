#!/usr/bin/env python3
"""Collect the original complete 648-fixture actual unary reference at explicit paths."""
import argparse
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE/'original/unary-reference-v1.py'
ORIGINAL_SHA256 = '4115aab3c8fbeb4f1145cec87dda1cf8579daa29f2dc133bb1d4fd7a0fdefd37'
EDITS = (
    ("ROOT = Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch')", "ROOT = Path(__file__).resolve().parents[2]"),
    ("OUT = HERE / 'actual-torch-v1'", "OUT = ARGS.output.resolve()"),
    ("paths = [Path(__file__), ROOT /", "paths = [Path(__file__), ORIGINAL, ROOT /"),
    ("*sorted((HERE / 'upstream').glob('*'))", "*sorted(ARGS.upstream.resolve().glob('*'))"),
)

def derive():
    raw=ORIGINAL.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=ORIGINAL_SHA256:
        raise ValueError('entire actually executed original reference producer identity')
    source=raw.decode()
    for before,after in EDITS:
        if source.count(before)!=1 or after in source:raise ValueError('one explicit source/output path binding')
        source=source.replace(before,after,1)
    inverse=source
    for before,after in reversed(EDITS):
        if inverse.count(after)!=1:raise ValueError('one complete inverse site')
        inverse=inverse.replace(after,before,1)
    if inverse.encode()!=raw:raise ValueError('all original fixtures and Torch predicates restore byte for byte')
    return source,dict(schema='heptatorch.isfinite-layout.reference-path-adapter.v1',original_sha256=ORIGINAL_SHA256,
        derived_sha256=hashlib.sha256(source.encode()).hexdigest(),complete_original_source_inverse=True,
        fixtures_and_oracle_and_result_predicates_unchanged=True,actual_adapter_execution_qualified=False,
        edits=[dict(before=a,after=b,occurrences=1) for a,b in EDITS])

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--upstream',type=Path,required=True,help='directory of the recorded official source/provenance files')
    args=parser.parse_args()
    if not args.upstream.is_dir():parser.error('existing recorded upstream source directory required')
    source,derivation=derive()
    scope=dict(__name__='isfinite_exact_actual_reference',__file__=str(Path(__file__).resolve()),ARGS=args,ORIGINAL=ORIGINAL)
    exec(compile(source,str(HERE/'derived-reference.py'),'exec'),scope)
    if derive()!=(source,derivation):raise ValueError('whole producer unchanged after actual execution')
    (args.output/'path-adapter-derivation.json').write_text(json.dumps(derivation,sort_keys=True,indent=2)+'\n')

if __name__=='__main__':
    main()
