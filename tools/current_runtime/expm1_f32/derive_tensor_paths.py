#!/usr/bin/env python3
"""Read complete actual HIA templates and verify every declared edit and inverse."""
import json


def observe(p, parent):
    proof = json.loads(p.read(p.HERE / 'tensor-path-derivation.json'))
    p.need(proof['schema'] == 'heptatorch.expm1-f32.tensor-path-derivation.v1',
           'exact tensor-path proof schema')
    inherited = p.bodies(parent)
    results = []
    for row in proof['files']:
        original = p.read(p.HERE / row['original_path'], row['original_sha256'])
        p.need(inherited[row['original_function']] == original,
               'actual full parent body equals template')
        actual = original
        for edit in row['edits']:
            actual = p.replace(actual, edit['before'].encode(), edit['after'].encode())
        physical = p.read(p.HERE / row['candidate_path'], row['candidate_sha256'])
        p.need(actual == physical, 'entire production tensor path equals explicit derivation')
        restored = actual
        for edit in reversed(row['edits']):
            restored = p.replace(restored, edit['after'].encode(), edit['before'].encode())
        p.need(restored == original, 'whole tensor-path byte inverse')
        results.append({'file': row['candidate_path'], 'sha256': p.sha(actual),
                        'original_sha256': p.sha(original), 'edits': len(row['edits']),
                        'complete_inverse': True})
    p.need(len(results) == 4 and len({x['file'] for x in results}) == 4,
           'all four full tensor and layout derivations')
    return {'status': 'PASS_SOURCE_DERIVATION_ONLY', 'files': results,
            'native_execution_performed': False}
