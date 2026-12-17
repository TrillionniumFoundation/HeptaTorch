#!/usr/bin/env python3
"""Preserve and read every original file and mode in this small source-control result."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import stat
import struct
import zipfile


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def verify(path, expected_sha256):
    raw = path.read_bytes()
    assert pin(raw)['sha256'] == expected_sha256
    assert raw[-22:-18] == b'PK\x05\x06' and raw[-2:] == b'\0\0'
    original_bytes = 0
    with zipfile.ZipFile(path) as archive:
        entries = archive.infolist()
        assert len({x.filename for x in entries}) == len(entries)
        manifest = json.loads(archive.read('manifest.json'))
        expected_names = {'manifest.json'} | set(manifest['entries'])
        assert {x.filename for x in entries} == expected_names
        for item in entries:
            name = PurePosixPath(item.filename)
            assert not name.is_absolute() and '..' not in name.parts
            payload = archive.read(item)
            if item.filename == 'manifest.json':
                assert stat.S_IFMT(item.external_attr >> 16) == stat.S_IFREG
                continue
            expected = manifest['entries'][item.filename]
            assert stat.S_IMODE(item.external_attr >> 16) == expected['mode']
            assert pin(payload) == {k: expected[k] for k in ('bytes', 'sha256')}
            assert item.is_dir() == (expected['type'] == 'directory')
            original_bytes += len(payload)
        assert archive.testzip() is None
    return dict(status='PASS_EVERY_ORIGINAL_FILE_MODE_ZIP_CRC_AND_EXACT_EOF', archive=pin(raw),
        entries=len(entries), original_files=sum(v['type'] == 'file' for v in manifest['entries'].values()),
        original_directories=sum(v['type'] == 'directory' for v in manifest['entries'].values()),
        original_bytes=original_bytes, all_members_read=True, exact_ZIP_EOF=True)


def pack(root, path):
    assert not path.exists() and not path.is_relative_to(root)
    manifest = dict(schema='heptatorch.complete-original-files-zip.v1', entries={})
    payloads = []
    for source in sorted(root.rglob('*')):
        meta = source.lstat()
        assert not source.is_symlink() and (stat.S_ISDIR(meta.st_mode) or stat.S_ISREG(meta.st_mode))
        name = source.relative_to(root).as_posix() + ('/' if source.is_dir() else '')
        raw = b'' if source.is_dir() else source.read_bytes()
        row = dict(type='directory' if source.is_dir() else 'file', mode=stat.S_IMODE(meta.st_mode), **pin(raw))
        manifest['entries'][name] = row
        payloads.append((name, raw, meta.st_mode))
    with zipfile.ZipFile(path, 'x', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for name, raw, mode in payloads:
            item = zipfile.ZipInfo(name)
            item.create_system = 3
            item.external_attr = mode << 16
            item.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(item, raw)
        item = zipfile.ZipInfo('manifest.json')
        item.create_system = 3
        item.external_attr = (stat.S_IFREG | 0o644) << 16
        item.compress_type = zipfile.ZIP_DEFLATED
        archive.writestr(item, (json.dumps(manifest, indent=2, sort_keys=True) + '\n').encode())
    result = verify(path, pin(path.read_bytes())['sha256'])
    for source in sorted(root.rglob('*')):
        name = source.relative_to(root).as_posix() + ('/' if source.is_dir() else '')
        row = manifest['entries'][name]
        assert stat.S_IMODE(source.lstat().st_mode) == row['mode']
        assert pin(b'' if source.is_dir() else source.read_bytes()) == {k: row[k] for k in ('bytes', 'sha256')}
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--root', type=Path)
    parser.add_argument('--archive', type=Path, required=True)
    parser.add_argument('--sha256')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    assert not args.output.exists()
    result = pack(args.root, args.archive) if args.root else verify(args.archive, args.sha256)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + '\n')
    print(json.dumps(result, sort_keys=True))
