#!/usr/bin/env python3
"""Derive the unchanged complete machine-record sealer for the new native proof."""
import ast
import hashlib
import json
from pathlib import Path

ROOT = Path('/workspace/library-files/heptatorch-execution-cp175')
OUT = Path(__file__).resolve().parent

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def need(value, message):
    if not value:
        raise AssertionError(message)

def put(name, raw):
    path = OUT / name
    with path.open('xb') as stream:
        need(stream.write(raw) == len(raw), 'whole source output')
        stream.flush()
    need(path.read_bytes() == raw, 'whole source readback')

def main():
    original = (ROOT / 'machine3d4d-v1/SEAL_COMPLETE_RECORDS.py').read_bytes()
    need(pin(original) == dict(bytes=5878, sha256='66e7899b12e8ae5267b4932427f99e34ec97bdb262184d5556995d266e152b1a'), 'fixed complete original sealer')
    before, after, edits = original.decode(), original.decode(), []
    for old, new, count in [
        ('3d4d', '502e99cd', 3),
        ('d6cb936e077152916e23e8a79db85f8fb43c0040e1b3a017757a4e111783cee2', 'dbe5e3824e1f857ed02b1c63a76dbc1ef3c7f1f2e2094acaf78ff00f3cc90b6e', 1),
        ('85c08061fcfb8e75a9f4afdefb0a58d0cda73129f8bec1534a649f1fed76a42c', '98114f2c64b8780f5afd52df49883282a87d173e9734423bd9568ec23a714ad7', 1),
        ("'original_session': 11384", "'original_session': 33531", 1),
    ]:
        need(after.count(old) == count and new not in after, 'exact sealer binding')
        after = after.replace(old, new)
        edits.append(dict(before=old, after=new, count=count))
    inverse = after
    for item in reversed(edits):
        need(inverse.count(item['after']) == item['count'], 'inverse occurrence count')
        inverse = inverse.replace(item['after'], item['before'])
    need(inverse == before, 'whole sealer inverse')
    ast.parse(after)
    relation = dict(schema='heptatorch.current502e99cd.machine-sealer.full-inverse.v1', before=pin(original), after=pin(after.encode()), before_utf8=before, after_utf8=after, edits=edits, whole_forward_inverse=True, whole_reverse_inverse=True, all_original30_CPU_60_wall_256MiB_limits_unchanged=True, original_file_capture_and_transport_algorithms_unchanged=True)
    put('SEAL_COMPLETE_RECORDS.py', after.encode())
    put('SEALER_FULL_SOURCE_INVERSE.json', (json.dumps(relation, sort_keys=True, indent=2) + '\n').encode())
    print(json.dumps(dict(status='PASS_SEALER_SOURCE_DERIVATION', sealer=pin(after.encode()))), flush=True)

if __name__ == '__main__':
    main()
