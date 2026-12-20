#!/usr/bin/env python3
"""Rebuild a durable receipt from whole verified original and resumed parts."""
import base64
import hashlib
import json
import os
from pathlib import Path
import stat

BASE = Path('/run/heptatorch-root-original76-publication-v1')
DURABLE = Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-original76-v5-publication-v1')


def main():
    result = json.loads((BASE / 'download-multi.json').read_bytes())
    assert set(result['records']) == {str(i) for i in range(40)}
    for p in sorted((BASE / 'download-records').glob('*.json')):
        row = json.loads(p.read_bytes())
        number = row['offset'] // 48000
        assert number >= 40 and row['offset'] == number * 48000
        if str(number) in result['records']:
            assert result['records'][str(number)] == row
        result['records'][str(number)] = row
    for key, row in result['records'].items():
        p = Path(row['source'])
        s = p.lstat()
        assert stat.S_ISREG(s.st_mode) and s.st_nlink == 1 and p.resolve(strict=True) == p
        raw = p.read_bytes()
        assert len(raw) == row['bytes'] and hashlib.sha256(raw).hexdigest() == row['sha256']
        assert hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == row['git_blob']
        assert raw.count(b'\n') == 1 and raw.endswith(b'\n')
        decoded = base64.b64decode(raw[:-1], validate=True)
        assert len(decoded) == row['raw_bytes'] and hashlib.sha256(decoded).hexdigest() == row['raw_sha256']
        assert row['offset'] == int(key) * 48000
    raw = (json.dumps(result, sort_keys=True, indent=2) + '\n').encode()
    for path in (BASE / 'download-scan480.json', DURABLE / 'download-checkpoint.json'):
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_suffix('.tmp')
        with temporary.open('wb') as f:
            f.write(raw)
            f.flush()
            os.fsync(f.fileno())
        temporary.replace(path)
        assert path.read_bytes() == raw
    print(json.dumps(dict(parts=len(result['records']), bytes=len(raw),
                         sha256=hashlib.sha256(raw).hexdigest(), path=str(DURABLE / 'download-checkpoint.json'))))


if __name__ == '__main__':
    main()
