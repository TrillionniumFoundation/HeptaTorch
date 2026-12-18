"""Preserve one existing-file tool response and verify its fixed binary slice."""
import base64
import hashlib
import json
import pathlib
import sys

base = pathlib.Path(sys.argv[1])
offset = int(sys.argv[2])
payload = base.with_suffix('.tool-payload.b64')
raw = base64.b64decode(payload.read_bytes(), validate=False)
original = base.with_suffix('.json')
with original.open('xb') as f:
    f.write(raw)
assert original.read_bytes() == raw
try:
    value = json.loads(raw)
except (ValueError, UnicodeError):
    print(json.dumps({'offset': offset, 'tool_error_preserved': True,
                      'original_tool_text_sha256': hashlib.sha256(raw).hexdigest(),
                      'text': raw.decode('utf-8', errors='strict')}))
    raise SystemExit(3)
assert value['path'] == '/tmp/heptatorch-pair633f-complete-originals-c10d-v2/complete-originals.zip'
assert value['version'] == '2050:44318068:39624671:1797627321049417543:1797627321049417543'
assert value['size'] == 39624671 and value['offset'] == offset
data = base64.b64decode(value['data_base64'], validate=True)
expected = min(65536, 39624671 - offset)
assert len(data) == expected and value['next_offset'] == offset + expected
assert value['eof'] is (offset + expected == 39624671)
assert hashlib.sha256(data).hexdigest() == value['chunk_sha256']
with base.with_suffix('.bin').open('xb') as f:
    f.write(data)
assert base.with_suffix('.bin').read_bytes() == data
print(json.dumps({'offset': offset, 'next_offset': value['next_offset'],
                  'bytes': len(data), 'sha256': value['chunk_sha256'],
                  'version': value['version'],
                  'original_tool_text_sha256': hashlib.sha256(raw).hexdigest()}))
