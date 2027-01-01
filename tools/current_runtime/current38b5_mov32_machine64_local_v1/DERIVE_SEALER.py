#!/usr/bin/env python3
"""Bind the existing complete-record sealer to the finished 38b5 machine run."""
import hashlib
import json
from pathlib import Path
import resource
import signal
import zlib

ROOT = Path(__file__).resolve().parent
resource.setrlimit(resource.RLIMIT_CPU, (30, 30))
resource.setrlimit(resource.RLIMIT_AS, (256 << 20, 256 << 20))
signal.alarm(60)

def pin(body):
    return {'bytes': len(body), 'sha256': hashlib.sha256(body).hexdigest(), 'git_blob_sha': hashlib.sha1(b'blob ' + str(len(body)).encode() + b'\0' + body).hexdigest()}

def put(path, body):
    with path.open('xb') as out:
        assert out.write(body) == len(body)
    assert path.read_bytes() == body

old = (ROOT.parent / 'machine82680f16-v1/SEAL_COMPLETE_RECORDS.py').read_bytes()
assert pin(old)['sha256'] == '7559bc7f6a266252f6299c03ae07f8a7b66f05160487684eb6b2f1cde7a2faf8'
proof = (ROOT / 'controls/result/COMPLETE64_MACHINE_STACK_PROOF.json.zlib').read_bytes()
assert pin(proof)['sha256'] == 'ad2f27d43fd13a7cd1af232f69c1755a0f5e6bf4f045adcf8483c721c4ba1ec7'
decoder = zlib.decompressobj()
decoded = decoder.decompress(proof) + decoder.flush()
assert decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
assert pin(decoded)['sha256'] == '6f4cc03b6df5719629f9289605fc83130b9ffdb14f50333c6d3bb4768a79b56f'
parsed = json.loads(decoded)
assert len(parsed['units']) == 64 and len(parsed['original_processes']) == 65
changes = [
    ('82680f16', '38b5_mov32'),
    ('bfaf11d46170a8ba49c33947343cd2a3a8ccd08496b6adb6fe35770ba1adfe97', pin(proof)['sha256']),
    ('21b75eba3d3d7f47d21469a8bfb08d097d7a0aec70a9c92496259751e073a2c3', pin(decoded)['sha256']),
    ("'original_session': 8614", "'original_session': 33431"),
]
before = old.decode('utf-8')
after = before
edits = []
for left, right in changes:
    count = after.count(left)
    assert count > 0 and right not in after
    after = after.replace(left, right)
    edits.append({'before': left, 'after': right, 'occurrences': count})
recovered = after
for item in reversed(edits):
    assert recovered.count(item['after']) == item['occurrences']
    recovered = recovered.replace(item['after'], item['before'])
assert recovered == before
compile(after, 'SEAL_COMPLETE_RECORDS.py', 'exec')
body = after.encode('utf-8')
put(ROOT / 'SEAL_COMPLETE_RECORDS.py', body)
relation = {'schema': 'heptatorch.complete-machine-sealer-source-inverse.v1', 'status': 'PASS_COMPLETE_SOURCE_INVERSE', 'before': pin(old), 'after': pin(body), 'full_before_source': before, 'full_after_source': after, 'edits': edits, 'whole_inverse_equal': True, 'compressed_proof': pin(proof), 'decoded_proof': pin(decoded), 'original_session': 33431, 'native_executed_by_deriver': False, 'original_30CPU_60wall_256MiB_limits_preserved': True}
put(ROOT / 'SEALER_FULL_SOURCE_INVERSE.json', (json.dumps(relation, indent=2, sort_keys=True) + '\n').encode())
print(json.dumps({'status': relation['status'], 'sealer': pin(body), 'edits': len(edits), 'units': 64, 'processes': 65}, sort_keys=True), flush=True)
