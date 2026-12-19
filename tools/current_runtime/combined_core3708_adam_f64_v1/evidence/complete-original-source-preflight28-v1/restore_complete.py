#!/usr/bin/env python3
"""Restore the exact 28 captured records without executing any producer."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import stat
import zlib

INDEX = {'bytes': 23947, 'sha256': '1fca3131dfe7c5434df5a4dcf54b662e708226cdcfa60ab5751c7ce1c30c1f8a'}

def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}

def checked(raw, expected):
    assert pin(raw) == expected, (pin(raw), expected)
    return raw

def ordinary(path):
    before = path.lstat()
    assert stat.S_ISREG(before.st_mode) and before.st_nlink == 1
    data = path.read_bytes()
    after = path.lstat()
    names = ('st_dev', 'st_ino', 'st_mode', 'st_size', 'st_nlink', 'st_mtime_ns', 'st_ctime_ns')
    assert all(getattr(before, x) == getattr(after, x) for x in names)
    return data

def relative(raw):
    path = Path(raw)
    assert not path.is_absolute() and '..' not in path.parts and str(path) == raw
    return path

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--package', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    package = args.package.resolve(strict=True)
    index_raw = checked(ordinary(package / 'index.json'), INDEX)
    index = json.loads(index_raw)
    assert index['record_count'] == 28 and len(index['originals']) == 28
    assert len(index['chunks']) == 50
    output = args.output.absolute()
    assert not output.exists() and not output.is_symlink()
    chunks, offset = [], 0
    for row in index['chunks']:
        path = package / relative(row['path'])
        raw = checked(ordinary(path), row['encoded'])
        assert raw.endswith(b'\n') and raw.count(b'\n') == 1
        data = base64.b64decode(raw[:-1], validate=True)
        checked(data, row['decoded'])
        assert row['offset'] == offset
        offset += len(data)
        chunks.append(data)
    packed = checked(b''.join(chunks), index['archive'])
    decoder = zlib.decompressobj(31)
    raw = decoder.decompress(packed) + decoder.flush()
    assert decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
    checked(raw, index['uncompressed'])
    document = json.loads(raw)
    records = document['records']
    assert len(records) == 28
    expected = {row['relative']: row for row in index['originals']}
    assert len(expected) == 28 and {row['relative'] for row in records} == set(expected)
    prepared = []
    for row in records:
        assert row['encoding'] == 'utf-8'
        name = relative(row['relative'])
        content = row['content'].encode()
        identity = row['original']
        wanted = expected[str(name)]
        checked(content, {key: wanted[key] for key in ('bytes', 'sha256')})
        assert identity['bytes'] == wanted['bytes'] and identity['sha256'] == wanted['sha256']
        assert identity['mode'] == wanted['mode'] and identity['nlink'] == 1
        assert identity['mode'] in (0o600, 0o644)
        prepared.append((name, content, wanted))
    os.umask(0o022)
    output.mkdir(parents=True, exist_ok=False)
    results = []
    for name, content, wanted in prepared:
        path = output / name
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open('xb') as stream:
            stream.write(content)
        path.chmod(wanted['mode'])
        checked(ordinary(path), {key: wanted[key] for key in ('bytes', 'sha256')})
        assert stat.S_IMODE(path.stat().st_mode) == wanted['mode']
        results.append(wanted)
    report = {'status': 'PASS_COMPLETE28_ORIGINAL_BYTES_AND_MODES_RESTORED',
              'archive': pin(raw), 'gzip': pin(packed), 'records': results,
              'original_producers_executed': False, 'local_original_inodes_claimed': False}
    (output / 'restore-report.json').write_text(json.dumps(report, sort_keys=True, indent=2) + '\n')
    print(json.dumps({'status': report['status'], 'records': len(results),
                      'archive': pin(raw), 'gzip': pin(packed)}, sort_keys=True))

if __name__ == '__main__':
    main()
