"""Reconstruct the exact immutable evidence archive from its Git byte volumes."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat

ARCHIVE_SHA = 'fa814f6d31c86b4548b67d274b587c674f67f5c00c965e2619959de9aaa72db6'
ARCHIVE_BYTES = 13684196


def require(value, message):
    if not value:
        raise ValueError(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    root = Path(__file__).absolute().parent
    manifest = json.loads((root/'VOLUMES.json').read_text())
    require(manifest['archive'] == {'bytes':ARCHIVE_BYTES, 'sha256':ARCHIVE_SHA}, 'exact complete archive identity')
    pieces = []
    digest = hashlib.sha256()
    total = 0
    for ordinal,row in enumerate(manifest['volumes']):
        expected = 'volumes/part-'+str(ordinal).zfill(2)+'.bin'
        require(row['path'] == expected, 'exact ordered volume path')
        path = root/expected
        require(not any(p.is_symlink() for p in (path,*path.parents)), 'regular volume path')
        with path.open('rb') as stream:
            before = os.fstat(stream.fileno())
            raw = stream.read()
            after = os.fstat(stream.fileno())
        fields = lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
        require(stat.S_ISREG(before.st_mode) and fields(before) == fields(after), 'stable regular volume')
        require(len(raw) == row['bytes'] and hashlib.sha256(raw).hexdigest() == row['sha256'], 'volume identity')
        pieces.append(raw);digest.update(raw);total += len(raw)
    require(total == ARCHIVE_BYTES and digest.hexdigest() == ARCHIVE_SHA, 'complete byte concatenation identity')
    output = args.output.absolute()
    require(output.parent.is_dir() and not output.exists(), 'fresh output in an existing directory')
    require(not any(p.is_symlink() for p in (output,*output.parents)), 'regular output path')
    with output.open('xb') as stream:
        for raw in pieces:
            stream.write(raw)
        stream.flush();os.fsync(stream.fileno())
    require(output.stat().st_size == ARCHIVE_BYTES and hashlib.sha256(output.read_bytes()).hexdigest() == ARCHIVE_SHA,
            'reconstructed archive readback')
    print(json.dumps({'status':'PASS_EXACT_ARCHIVE_RECONSTRUCTION','output':str(output),
                      'bytes':ARCHIVE_BYTES,'sha256':ARCHIVE_SHA,'native_or_torch_executed':False}))


if __name__ == '__main__':
    main()
