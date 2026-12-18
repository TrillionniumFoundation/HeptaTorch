"""Join only complete version-pinned slices; keep partial progress unqualified."""
import base64
import hashlib
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent
SIZE = 39624671
VERSION = '2050:44318068:39624671:1797627321049417543:1797627321049417543'
PATH = '/tmp/heptatorch-pair633f-complete-originals-c10d-v2/complete-originals.zip'
rows = {}
errors = []
for path in sorted(ROOT.glob('chunk-*-attempt*.json')):
    raw = path.read_bytes()
    try:
        row = json.loads(raw)
    except (ValueError, UnicodeError):
        errors.append({'path': path.name, 'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()})
        continue
    assert row['version'] == VERSION and row['size'] == SIZE and row['path'] == PATH
    offset = row['offset']
    assert offset % 65536 == 0 and 0 <= offset < SIZE
    data = base64.b64decode(row['data_base64'], validate=True)
    assert len(data) == min(65536, SIZE-offset) and row['next_offset'] == offset+len(data)
    assert row['eof'] is (row['next_offset'] == SIZE)
    assert hashlib.sha256(data).hexdigest() == row['chunk_sha256']
    binary = path.with_suffix('.bin')
    if not binary.exists():
        binary = ROOT / ('chunk-%08d.bin' % offset)
    assert binary.read_bytes() == data
    record = {'offset': offset, 'next_offset': row['next_offset'], 'bytes': len(data),
              'sha256': row['chunk_sha256'], 'original_tool_response': path.name,
              'original_tool_response_sha256': hashlib.sha256(raw).hexdigest(),
              'local_binary': binary.name}
    if offset in rows:
        assert rows[offset][1] == data
    else:
        rows[offset] = (record, data)
cursor = 0
while cursor in rows:
    cursor = rows[cursor][0]['next_offset']
parts = []
part_dir = ROOT / 'parts'
part_dir.mkdir(exist_ok=True)
for start in range(0, cursor, 512*1024):
    end = min(SIZE, start+512*1024)
    if end > cursor:
        break
    data = b''.join(rows[offset][1] for offset in range(start, end, 65536))
    assert len(data) == end-start
    path = part_dir / ('part-%03d.bin' % (start//(512*1024)))
    if path.exists():
        assert path.read_bytes() == data
    else:
        with path.open('xb') as f:
            f.write(data)
    parts.append({'name': path.name, 'offset': start, 'bytes': len(data),
                  'sha256': hashlib.sha256(data).hexdigest(),
                  'git_blob_sha1': hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()})
result = {'schema': 'heptatorch.pair633f.version-pinned-binary-progress.v1',
          'source_path': PATH, 'source_version': VERSION, 'expected_whole_bytes': SIZE,
          'expected_whole_sha256': '892619a3c8200f3b829bab113d8add9f06890ac470aca75563e91ce62c69bd3f',
          'contiguous_bytes_read': cursor, 'successful_slices': len(rows),
          'slices': [rows[k][0] for k in sorted(rows)], 'tool_errors': errors,
          'complete_parts': parts, 'all_original_archive_bytes_read': cursor == SIZE,
          'whole_zip_member_verification_performed': False,
          'original_pair_qualified': False, 'transport660d_terminal_observed': False,
          'original_numeric_or_archive_process_restarted': False}
output = ROOT / sys.argv[1]
with output.open('xb') as f:
    f.write((json.dumps(result, indent=2, sort_keys=True)+'\n').encode())
print(json.dumps({'snapshot': str(output), 'contiguous_bytes_read': cursor,
                  'successful_slices': len(rows), 'complete_parts': len(parts),
                  'whole_zip_member_verification_performed': False}, sort_keys=True))
