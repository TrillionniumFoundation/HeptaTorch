#!/usr/bin/env python3
"""Restore every complete original reference byte without rerunning Torch."""
import argparse
import base64
import hashlib
import json
import lzma
import stat
from pathlib import Path

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def need(value, message):
    if not value:
        raise ValueError(message)

def relative(name):
    path = Path(name)
    need(not path.is_absolute() and '..' not in path.parts and path.as_posix() == name, 'ordinary relative path')
    return path

def regular(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink() and before.st_nlink == 1, 'ordinary complete input')
    raw = path.read_bytes()
    after = path.lstat()
    need(all(getattr(before, name) == getattr(after, name) for name in
             ('st_dev', 'st_ino', 'st_size', 'st_mode', 'st_nlink', 'st_mtime_ns', 'st_ctime_ns')), 'stable complete input')
    return raw

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--package', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    package = args.package.resolve(strict=True)
    index_raw = regular(package / 'index.json')
    need(pin(index_raw) == dict(bytes=9135, sha256='7e6cee7333cfaaa9cacd2ef455bfebb983a3929aec985cae747c6cb56ef61165'), 'full original index')
    index = json.loads(index_raw)
    repack_raw = regular(package / 'xz-repack.json')
    need(pin(repack_raw) == dict(bytes=623, sha256='064ecbc6c0448e8112a6bdc61be055c793c04fc16a78ced310a713862b696ecb'), 'full original lossless repack record')
    repack = json.loads(repack_raw)
    parts_raw = regular(package / 'archive-parts.json')
    parts = json.loads(parts_raw)
    need(repack['original_gzip'] == index['archive'] and repack['index'] == pin(index_raw)
         and repack['envelope'] == index['envelope'] and parts['archive'] == repack['xz'], 'whole original archive chain')
    seen = set()
    decoded = []
    originals = {package / 'index.json': index_raw, package / 'xz-repack.json': repack_raw,
                 package / 'archive-parts.json': parts_raw}
    for row in parts['parts']:
        path = package / relative(row['path'])
        need(path not in seen, 'unique complete part')
        seen.add(path)
        raw = regular(path)
        need(pin(raw) == {key: row[key] for key in ('bytes', 'sha256')} and raw.endswith(b'\n'), 'whole encoded part')
        part = base64.b64decode(raw[:-1], validate=True)
        need(len(part) == row['decoded_bytes'], 'complete decoded part')
        decoded.append(part)
        originals[path] = raw
    archive = b''.join(decoded)
    need(pin(archive) == parts['archive'] == dict(bytes=1966920, sha256='f6b60fd46a1d8c2c131bf777288c62f3ec46f047dea4b5d41917c43e7cbc950e'), 'entire fixed XZ archive')
    decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ, memlimit=256 * 1024 * 1024)
    envelope = decoder.decompress(archive, max_length=index['envelope']['bytes'] + 1)
    need(decoder.eof and not decoder.unused_data and pin(envelope) == index['envelope'], 'single XZ member CRC and complete EOF')
    data = json.loads(envelope)
    need(data['schema'] == 'heptatorch.complete-originals.v1' and len(data['files']) == len(index['files']) == 23, 'every original file')
    rows = []
    seen = set()
    for original, row in zip(index['files'], data['files'], strict=True):
        need({key: value for key, value in row.items() if key != 'data_base64'} == original, 'every full original metadata row including integer identities')
        path = relative(row['path'])
        need(path not in seen and row['mode'] == 0o644, 'unique original path and mode')
        seen.add(path)
        raw = base64.b64decode(row['data_base64'], validate=True)
        need(pin(raw) == {key: row[key] for key in ('bytes', 'sha256')}, 'entire original file bytes')
        rows.append((path, row, raw))
    need(sum(len(raw) for _, _, raw in rows) == index['original_bytes'] == 27108882, 'entire original population bytes')
    args.output.mkdir(parents=True, exist_ok=False)
    for path, row, raw in rows:
        target = args.output / 'originals' / path
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open('xb') as stream:
            stream.write(raw)
        target.chmod(row['mode'])
        need(regular(target) == raw and stat.S_IMODE(target.stat().st_mode) == row['mode'], 'whole restored original readback and mode')
    need(all(regular(path) == raw for path, raw in originals.items()), 'all archive source inputs unchanged')
    report = dict(status='PASS_COMPLETE_ORIGINAL_REFERENCE_RESTORATION', original_files=23, original_bytes=27108882,
                  archive=pin(archive), envelope=pin(envelope), index=pin(index_raw), original_modes_preserved=True,
                  original_integer_metadata_preserved=True, all_sources_unchanged=True,
                  native_executed=False, Torch_executed=False)
    with (args.output / 'report.json').open('x') as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2) + '\n')
    print(json.dumps(report, sort_keys=True))

if __name__ == '__main__':
    main()
