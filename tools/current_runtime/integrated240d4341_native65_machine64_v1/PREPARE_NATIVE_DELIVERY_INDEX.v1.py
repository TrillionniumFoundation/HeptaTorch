#!/usr/bin/env python3
"""Preserve the complete completed build, machine check and image binding."""
import base64
import hashlib
import json
from pathlib import Path

B = Path('/workspace/library-files/heptatorch-execution-cp175')
D = B / 'root-integrated-runtime-v7'
T = Path('/tmp/heptatorch-root-integrated-runtime-v7')
PREFIX = 'tools/current_runtime/integrated240d4341_native65_machine64_v1'
rows = []


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest(),
            'sha': hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()}


def add(source, target):
    assert source.is_file() and not source.is_symlink()
    raw = source.read_bytes()
    raw.decode('utf-8')
    rows.append({'path': PREFIX + '/' + target, 'local_path': str(source), **pin(raw)})


def preserve(source, target):
    raw = source.read_bytes()
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open('xb') as stream:
        assert stream.write(raw) == len(raw)
    assert source.read_bytes() == target.read_bytes() == raw


for name in ('REPORT.json', 'PRE_BUILD_INPUT_BINDING.json', 'builder.stdout', 'builder.stderr'):
    preserve(T / 'native65' / name, D / 'durable-native-core' / name)
preserve(T / 'native65/cold/build.json', D / 'durable-native-core/build.json')
for source in sorted((T / 'machine-v1').rglob('*')):
    if source.is_file():
        preserve(source, D / 'durable-machine' / source.relative_to(T / 'machine-v1'))
for source in sorted((T / 'native-capsule-v1').iterdir()):
    if source.is_file() and (source.suffix == '.b64' or source.name in ('CAPTURE_REPORT.json', 'COMPLETE_ORIGINALS.MANIFEST.json')):
        add(source, 'capsule/' + source.name)
assert sum(row['path'].endswith('.b64') for row in rows) == 84
for directory in ('native-controls-v1', 'durable-native-core', 'native-capture-process-v1',
                  'machine-process-v1', 'durable-machine', 'native-binding-controls-v1',
                  'native-binding-v1', 'native-binding-process-v1'):
    for source in sorted((D / directory).rglob('*')):
        if source.is_file():
            relative = source.relative_to(D).as_posix()
            if source.suffix == '.zlib':
                carrier = T / 'delivery-carriers' / (relative + '.b64')
                carrier.parent.mkdir(parents=True, exist_ok=True)
                raw = source.read_bytes()
                with carrier.open('xb') as stream:
                    stream.write(base64.b64encode(raw) + b'\n')
                assert base64.b64decode(carrier.read_bytes().strip(), validate=True) == raw
                add(carrier, relative + '.b64')
            else:
                add(source, relative)
for name in ('PREPARE_NATIVE65.v1.py', 'PREPARE_MACHINE64.v1.py', 'NATIVE_ORIGINAL_SELECTION.json',
             'PREPARE_NATIVE_DELIVERY_INDEX.v1.py', 'OLD_DECODED_RELATION_RECLAMATION.json',
             'OLD_LINK_REQUEST_RECLAMATION.json'):
    add(D / name, name)
for name in ('CAPTURE_BASELINE.py', 'RESTORE_BASELINE.py'):
    add(B / 'root-rrelu-public-v1' / name, 'archive-controls/' + name)
assert len({row['path'] for row in rows}) == len(rows)
record = {'schema': 'heptatorch.integrated240d4341.native-delivery-index.v1',
          'prefix': PREFIX, 'files': rows, 'payload_files': len(rows),
          'payload_bytes': sum(row['bytes'] for row in rows),
          'native_original_count': 204, 'native_original_bytes': 92050140,
          'preserved_original_JSON_reserialized': False}
out = D / 'NATIVE_DELIVERY_INDEX.v1.json'
with out.open('x') as stream:
    json.dump(record, stream, indent=2, sort_keys=True)
    stream.write('\n')
print(json.dumps({'status': 'PASS_COMPLETE_NATIVE_MACHINE_AND_BINDING_SELECTION',
                  'files': len(rows), 'bytes': record['payload_bytes'], 'index': str(out)}))
