#!/usr/bin/env python3
"""Materialize the complete HIA source as ordered source parts."""
import hashlib
import json
from pathlib import Path
import re
import shutil

ROOT = Path(__file__).resolve().parent
OLD = ROOT.parent / 'HeptaTorch-r42-clone-view'
DEST = ROOT / 'tools/current_runtime/clone_view2774_v1'

def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}

def main():
    source = (OLD/'new2774-source-v12/aggregate.hepta').read_bytes()
    assert pin(source) == {'bytes': 9195082, 'sha256': '2a58b7e5394e099c45f157e5f653d542652082e539e4be7433a3b070a27516d8'}
    (DEST/'source').mkdir(parents=True, exist_ok=False)
    starts = [m.start() for m in re.finditer(rb'^fn ', source, re.M)]
    assert len(starts) == 2774
    boundaries = [0]
    for start in starts:
        if start - boundaries[-1] > 150000:
            boundaries.append(start)
    boundaries.append(len(source))
    parts = []
    for number, (first, last) in enumerate(zip(boundaries, boundaries[1:])):
        raw = source[first:last]
        relative = 'source/part-%03d.hepta' % number
        (DEST/relative).write_bytes(raw)
        parts.append({'path': relative, **pin(raw), 'functions': len(re.findall(rb'^fn ', raw, re.M))})
    assert b''.join((DEST/p['path']).read_bytes() for p in parts) == source
    index = {'schema': 'heptatorch.complete-hia-source-parts.v1', 'source': pin(source),
             'functions': 2774, 'parts': parts,
             'original_source_commit': 'ce6f25358317263073a0bba2500b09a816352e7e',
             'original_parent': {'bytes': 9091888, 'sha256': '012feec6f14295ed7e05c9e41daf28423413f58096433230cb989a16f14d0d27'},
             'original_composer': 'tools/current_runtime/typed_clone_view2774_v3/compose.py',
             'original_composer_sha256': '6da0d6d8c8cadd5bf95b70d39efbd12799327654fcb81482f7aed4dddd90be8d',
             'numerical_qualifications_transferred': False}
    raw = (json.dumps(index, sort_keys=True, indent=2)+'\n').encode()
    (DEST/'source-index.json').write_bytes(raw)
    dependency = json.loads((OLD/'source2774-v3/build-dependencies.json').read_bytes())
    for relative, expected in dependency['project_inputs'].items():
        original = OLD/'parent-project'/relative
        assert pin(original.read_bytes()) == expected
        target = ROOT/relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(original, target)
    target = ROOT/'tools/current_runtime/typed_clone_view2774_v3'
    shutil.copytree(OLD/'source2774-v3', target)
    report = {'status': 'PASS_COMPLETE_HIA_PARTITION_REJOIN_ONLY', 'parts': len(parts),
              'index': pin(raw), 'source': pin(source),
              'max_part_bytes': max(p['bytes'] for p in parts),
              'source_original_unchanged': (OLD/'new2774-source-v12/aggregate.hepta').read_bytes() == source}
    (ROOT/'source-partition-report.json').write_text(json.dumps(report, sort_keys=True, indent=2)+'\n')
    print(json.dumps(report, sort_keys=True))

if __name__ == '__main__':
    main()
