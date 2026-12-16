#!/usr/bin/env python3
"""Derive the complete unchanged native build driver with six literal bindings."""
import argparse
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / 'rankn_logical_binary_v1/build.py'
ORIGINAL_SHA256 = '155bd72473671b23a7e155183277e8725f3ddbed31bd2f5b6aa4bd98ba233f82'
CHANGES = (
    ('Compose protocol60024 and cold-build every native unit with the fixed image16 linker.',
     'Repair floating isfinite layouts and cold-build every native unit with the fixed image16 linker.'),
    ('a0e88058fc6add7ac038038602f1f4602372fe08f3efab0f330eaa66b6c9712a',
     '7d753bcc23893c884c6a1ffc38a533808037e7b8ec74ba2e854dcb502087f97e'),
    ('logical_binary_builder_compose', 'isfinite_layout_builder_compose'),
    ('heptatorch.rankn-logical-binary.build.v1', 'heptatorch.rankn-isfinite-layout.build.v1'),
    ('"rankn-logical-binary-v1"', '"rankn-isfinite-layout-v1"'),
    ('"hialogic"', '"hiafinite"'),
)

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def derive():
    original = ORIGINAL.read_bytes()
    assert digest(original) == ORIGINAL_SHA256, 'complete original build driver identity'
    result = original
    for old, new in CHANGES:
        before, after = old.encode(), new.encode()
        assert result.count(before) == 1 and after not in result, 'one literal binding site'
        result = result.replace(before, after, 1)
    inverse = result
    for old, new in reversed(CHANGES):
        before, after = old.encode(), new.encode()
        assert inverse.count(after) == 1, 'one complete inverse site'
        inverse = inverse.replace(after, before, 1)
    assert inverse == original, 'complete original build driver retained byte for byte'
    assert ORIGINAL.read_bytes() == original, 'fixed original build driver unchanged'
    report = dict(schema='heptatorch.rankn-isfinite-layout.build-derivation.v1',
        status='PASS_COMPLETE_BUILD_DRIVER_INVERSE', original_path=str(ORIGINAL),
        original_bytes=len(original), original_sha256=digest(original),
        derived_bytes=len(result), derived_sha256=digest(result),
        changes=[dict(before=old, after=new) for old,new in CHANGES],
        complete_original_inverse=True, all_build_and_tool_predicates_preserved=True,
        native_executed=False, runtime_qualified=False)
    return result, report

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    result, report = derive()
    if args.write:
        for path, raw in ((HERE/'build.py', result),
                          (HERE/'build-derivation.json', (json.dumps(report,sort_keys=True,indent=2)+'\n').encode())):
            assert not path.exists(), 'fresh derived driver artifact'
            path.write_bytes(raw)
    else:
        assert (HERE/'build.py').read_bytes() == result, 'entire actual driver matches the derivation'
        assert json.loads((HERE/'build-derivation.json').read_bytes()) == report, 'entire derivation report'
    print(json.dumps(report,sort_keys=True))

if __name__ == '__main__':
    main()
