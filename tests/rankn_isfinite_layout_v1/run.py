#!/usr/bin/env python3
"""Run the exact paired isfinite regression predicates with explicit input paths."""
import argparse
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE/'original/native-diagnostic-v4.py'
ORIGINAL_SHA256 = '56d2af9e8b205246040709254c92197da7a85fc9bd1428cbd2498c9984dca24d'
EDITS = (
    ("BASE=Path('/workspace/scratch/d5c0a953b5f8')", "BASE=Path(__file__).resolve().parents[3]"),
    ("REPO=BASE/'HeptaTorch'", "REPO=Path(__file__).resolve().parents[2]"),
    ("OUT=HERE/'existing2544-and-repaired2547-native-v4'", "OUT=ARGS.output.resolve()"),
    ("REFERENCE=HERE/'actual-torch-v1'", "REFERENCE=ARGS.reference.resolve()"),
    ("BASELINE=BASE/'extensions2544-cli-build-v1'", "BASELINE=ARGS.baseline_build.resolve()"),
    ("REPAIRED=Path('/tmp/HeptaTorch-isfinite2547-build-v1')", "REPAIRED=ARGS.repaired_build.resolve()"),
    ("parent=BASE/'logical-binary2544-build-v1/aggregate.hepta'", "parent=ARGS.parent_source.resolve()"),
    ("sources={Path(__file__),REPO/'tests/rankn_index_views/support.py'", "sources={Path(__file__),ORIGINAL,REPO/'tests/rankn_index_views/support.py'"),
)

def derive():
    raw=ORIGINAL.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=ORIGINAL_SHA256:
        raise ValueError('entire executed diagnostic producer identity')
    source=raw.decode()
    for before,after in EDITS:
        if source.count(before)!=1 or after in source:
            raise ValueError('one explicit path binding site')
        source=source.replace(before,after,1)
    inverse=source
    for before,after in reversed(EDITS):
        if inverse.count(after)!=1:raise ValueError('one complete inverse site')
        inverse=inverse.replace(after,before,1)
    if inverse.encode()!=raw:raise ValueError('entire original native predicates restore byte for byte')
    return source,dict(schema='heptatorch.isfinite-layout.test-path-adapter.v1',original_sha256=ORIGINAL_SHA256,
        derived_sha256=hashlib.sha256(source.encode()).hexdigest(),complete_original_source_inverse=True,
        original_numerical_and_owner_and_build_predicates_unchanged=True,
        edits=[dict(before=a,after=b,occurrences=1) for a,b in EDITS])

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reference',type=Path,required=True)
    parser.add_argument('--baseline-build',type=Path,required=True)
    parser.add_argument('--repaired-build',type=Path,required=True)
    parser.add_argument('--parent-source',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    source,derivation=derive()
    scope=dict(__name__='isfinite_exact_native_diagnostic',__file__=str(Path(__file__).resolve()),ARGS=args,ORIGINAL=ORIGINAL)
    exec(compile(source,str(HERE/'derived-native.py'),'exec'),scope)
    if derive()!=(source,derivation):raise ValueError('entire producer unchanged after actual execution')
    (args.output/'path-adapter-derivation.json').write_text(json.dumps(derivation,sort_keys=True,indent=2)+'\n')

if __name__=='__main__':
    main()
