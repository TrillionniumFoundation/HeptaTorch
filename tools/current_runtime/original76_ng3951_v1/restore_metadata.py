#!/usr/bin/env python3
"""Restore a complete recorded recovery attempt's metadata, without execution."""
import argparse
import base64
import hashlib
import io
import json
import lzma
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import tarfile


def need(value, message):
    if not value:
        raise ValueError('original76 metadata recovery: ' + message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2) + '\n').encode()


def relative(name):
    p = PurePosixPath(name)
    need(name and not p.is_absolute() and '..' not in p.parts and p.as_posix() == name,
         'closed relative metadata path')
    return name


def identity(s):
    return [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns]


def read(path, expected=None):
    need(path.resolve(strict=True) == path, 'canonical input')
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, 'ordinary input')
    raw = path.read_bytes()
    need(identity(path.lstat()) == identity(before), 'stable full input')
    if expected is not None:
        need(pin(raw) == {k: expected[k] for k in ('bytes', 'sha256')}, 'whole pinned input')
    return raw


def save(path, raw, mode=0o644):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    path.chmod(mode)
    need(read(path) == raw and stat.S_IMODE(path.stat().st_mode) == mode,
         'complete restored metadata bytes and mode')


def audit(event, args):
    if event.startswith(('subprocess.', 'os.exec', 'os.spawn', 'os.fork', 'os.posix_spawn')) or event == 'os.system':
        raise RuntimeError('metadata reader forbids process execution')
    if event == 'import' and (args[0] == 'torch' or args[0].startswith('torch.')):
        raise RuntimeError('metadata reader forbids Torch import')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--index', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'isolated nonoptimized -I -S -B reader')
    sys.addaudithook(audit)
    index_path = args.index.resolve(strict=True)
    output = args.output.absolute()
    need(output.resolve() == output and not output.exists(), 'fresh canonical output')
    index_raw = read(index_path)
    index = json.loads(index_raw)
    need(index['schema'] in (
        'heptatorch.original76.failed-recovery.v2.metadata-transport.v1',
        'heptatorch.original76.complete-recovery.v3.metadata-transport.v1'), 'metadata index schema')
    preservation_raw = read(index_path.parent / relative(index['preservation']))
    preservation = json.loads(preservation_raw)
    need(preservation['archive'] == index['archive'], 'same whole metadata archive')
    pieces = []
    offset = 0
    for number, row in enumerate(index['parts']):
        need(row['path'] == 'metadata-transport/part-%04d.b64' % number and row['offset'] == offset,
             'contiguous complete metadata parts')
        encoded = read(index_path.parent / relative(row['path']), row)
        need(encoded.endswith(b'\n') and encoded.count(b'\n') == 1, 'entire base64 line')
        raw = base64.b64decode(encoded[:-1], validate=True)
        need(base64.b64encode(raw) + b'\n' == encoded and len(raw) == row['raw_bytes']
             and hashlib.sha256(raw).hexdigest() == row['raw_sha256'], 'whole decoded metadata part')
        pieces.append(raw)
        offset += len(raw)
    archive = b''.join(pieces)
    need(pin(archive) == index['archive'], 'whole original metadata archive')
    decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
    decoded = []
    total = 0
    while True:
        block = decoder.decompress(archive if not decoded else b'', max_length=1048576)
        decoded.append(block)
        total += len(block)
        need(total <= 67108864, 'bounded complete metadata tar')
        if decoder.eof or decoder.needs_input:
            break
    need(decoder.eof and not decoder.unused_data and decoder.check == lzma.CHECK_CRC64,
         'single complete CRC64 XZ metadata stream')
    raw_tar = b''.join(decoded)
    rows = preservation['members']
    expected = {relative(r['path']): r for r in rows}
    need(len(expected) == len(rows), 'unique complete metadata population')
    output.mkdir(parents=True)
    save(output / 'metadata-index.json', index_raw)
    save(output / 'preservation.json', preservation_raw)
    save(output / 'complete-metadata.tar.xz', archive)
    found = set()
    with tarfile.open(fileobj=io.BytesIO(raw_tar), mode='r:') as tar:
        for member in tar:
            name = relative(member.name)
            need(name in expected and name not in found and member.isfile()
                 and member.uid == 0 and member.gid == 0, 'ordinary closed original metadata member')
            row = expected[name]
            need(isinstance(row['mode'], int) and 0 <= row['mode'] <= 0o777
                 and member.mode == row['mode'] and member.size == row['bytes'], 'exact original metadata mode and length')
            raw = tar.extractfile(member).read()
            need(pin(raw) == {k: row[k] for k in ('bytes', 'sha256')}, 'whole original metadata member')
            save(output / 'originals' / name, raw, member.mode)
            found.add(name)
    need(found == set(expected), 'every original metadata member restored')
    report = dict(schema='heptatorch.original76.metadata-recovery.v1',
        status='PASS_COMPLETE_METADATA_BYTES_AND_MODES', archive=pin(archive), raw_tar=pin(raw_tar),
        source_index=pin(index_raw), preservation=pin(preservation_raw),
        files=len(rows), bytes=sum(r['bytes'] for r in rows),
        original_process_reexecuted=False, native_or_Torch_executed=False,
        old_physical_identities_reused=False, historical_qualification_transferred=False)
    save(output / 'report.json', encode(report))
    print(json.dumps(report, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
