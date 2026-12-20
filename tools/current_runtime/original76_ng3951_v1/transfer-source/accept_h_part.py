#!/usr/bin/env python3
"""Preserve one whole immutable UTF-8 H read and verify its decoded bytes."""
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys

BASE = Path('/run/heptatorch-root-original76-publication-v1')
REMOTE = '/var/tmp/HeptaTorch-root-original76-NG3951-getters-v5/publication-transport-v1/base64-parts-v1/'
TOTAL = 11658084


def save(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        assert path.read_bytes() == raw
    else:
        with path.open('xb') as f:
            f.write(raw)
            f.flush()
            os.fsync(f.fileno())
    assert path.resolve(strict=True) == path
    s = path.lstat()
    assert stat.S_ISREG(s.st_mode) and s.st_nlink == 1 and path.read_bytes() == raw


def main():
    item = json.loads(sys.argv[1])
    raw = sys.argv[2].encode('utf-8')
    name = Path(item['path']).name
    match = re.fullmatch(r'part-([0-9]{4})\.b64', name)
    assert match and item['path'] == REMOTE + name and item['eof'] is True
    number = int(match.group(1))
    assert 0 <= number < 243 and len(raw) == item['size']
    assert hashlib.sha256(raw).hexdigest() == item['sha256']
    assert raw.endswith(b'\n') and raw.count(b'\n') == 1
    decoded = base64.b64decode(raw[:-1], validate=True)
    assert len(decoded) == min(48000, TOTAL - number * 48000)
    assert base64.b64encode(decoded) + b'\n' == raw
    target = BASE / 'repository/tools/current_runtime/original76_ng3951_v1/transport' / name
    save(target, raw)
    record = dict(part=name, offset=number * 48000, raw_bytes=len(decoded),
        raw_sha256=hashlib.sha256(decoded).hexdigest(), bytes=len(raw),
        sha256=hashlib.sha256(raw).hexdigest(),
        git_blob=hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest(),
        version=item['version'], source_path=item['path'], source=str(target))
    encoded = (json.dumps(record, sort_keys=True, indent=2) + '\n').encode()
    save(BASE / 'download-records' / (name + '.json'), encoded)
    print(json.dumps(record, sort_keys=True))


if __name__ == '__main__':
    main()
