"""Restore every frozen alpha/int64 original without executing tensor code."""
import argparse
import base64
import hashlib
import json
import lzma
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import tarfile

HERE = Path(__file__).resolve().parent


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2) + '\n').encode()


def save(path, raw, mode=0o644):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    path.chmod(mode)


def identity(path):
    info = path.lstat()
    assert stat.S_ISREG(info.st_mode) and not path.is_symlink()
    return {'physical': [info.st_dev, info.st_ino, info.st_mode, info.st_nlink,
                         info.st_size, info.st_mtime_ns, info.st_ctime_ns],
            **pin(path.read_bytes())}


def safe_relative(name):
    path = PurePosixPath(name)
    assert name and not path.is_absolute() and str(path) == name
    assert all(item not in ('', '.', '..') for item in path.parts)
    return path


def decode_parts(rows, expected, target, inputs):
    assert rows and len({row['path'] for row in rows}) == len(rows)
    digest, size = hashlib.sha256(), 0
    with target.open('xb') as stream:
        for number, row in enumerate(rows):
            assert row['index'] == number
            path = HERE / safe_relative(row['path'])
            inputs[str(path)] = identity(path)
            raw = path.read_bytes()
            assert pin(raw) == row['encoded']
            assert raw.endswith(b'\n')
            data = base64.b64decode(raw[:-1], validate=True)
            assert base64.b64encode(data) + b'\n' == raw
            assert pin(data) == row['decoded']
            digest.update(data)
            size += len(data)
            stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())
    assert {'bytes': size, 'sha256': digest.hexdigest()} == expected


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--compare-root', type=Path)
    args = parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    manifest_path = HERE / 'manifest.json'
    manifest = json.loads(manifest_path.read_bytes())
    assert manifest['schema'] == 'heptatorch.tensor-alpha-int64.archive.v1'
    inputs = {str(manifest_path): identity(manifest_path),
              str(Path(__file__).resolve()): identity(Path(__file__).resolve())}
    index_path = output / 'original-index.json.xz'
    decode_parts(manifest['index_parts'], manifest['compressed_index'], index_path, inputs)
    index_raw = lzma.decompress(index_path.read_bytes())
    assert pin(index_raw) == manifest['index']
    index = json.loads(index_raw)
    rows = index['files']
    assert index['schema'] == 'heptatorch.tensor-alpha-int64.original-index.v1'
    assert len(rows) == manifest['original_files']
    assert sum(row['bytes'] for row in rows) == manifest['original_bytes']
    wanted = {row['path']: row for row in rows}
    assert len(wanted) == len(rows)
    for name in wanted:
        safe_relative(name)
    archive_path = output / 'originals.tar.xz'
    decode_parts(manifest['parts'], manifest['archive'], archive_path, inputs)
    restored = output / 'originals'
    restored.mkdir()
    seen, identities, compared = set(), [], []
    with lzma.open(archive_path, 'rb') as compressed:
        with tarfile.open(fileobj=compressed, mode='r|') as archive:
            for member in archive:
                assert member.isfile() and member.name in wanted and member.name not in seen
                row = wanted[member.name]
                assert member.size == row['bytes'] and member.mode == row['mode']
                payload = archive.extractfile(member)
                assert payload is not None
                raw = payload.read()
                assert pin(raw) == {key: row[key] for key in ('bytes', 'sha256')}
                target = restored / safe_relative(member.name)
                save(target, raw, member.mode)
                identities.append({'path': member.name, 'original_physical': row['physical'],
                                   'restored': identity(target)})
                if args.compare_root is not None:
                    original = args.compare_root.resolve() / safe_relative(member.name)
                    before = identity(original)
                    assert original.read_bytes() == raw
                    assert stat.S_IMODE(original.stat().st_mode) == member.mode
                    assert identity(original) == before
                    compared.append({'path': member.name, 'identity': before})
                seen.add(member.name)
        assert compressed.read() == b''
    assert seen == set(wanted)
    assert inputs == {name: identity(Path(name)) for name in inputs}
    save(output / 'input-identities.json', encoded(inputs))
    save(output / 'restored-identities.json', encoded(identities))
    if args.compare_root is not None:
        save(output / 'whole-original-comparison.json', encoded(compared))
    report = {'status': 'PASS_COMPLETE_ORIGINALS_RESTORED', 'files': len(rows),
              'bytes': manifest['original_bytes'], 'archive': manifest['archive'],
              'index': manifest['index'], 'all_bytes_and_modes_verified': True,
              'new_physical_identities_recorded': True,
              'old_physical_identities_not_transferred': True,
              'public_inputs_physically_unchanged': True,
              'whole_originals_compared': len(compared),
              'native_executed': False, 'Torch_executed': False,
              'source33_qualified': False, 'original35_qualified': False,
              'default_promoted': False, 'full_rewrite_complete': False}
    save(output / 'report.json', encoded(report))
    print(json.dumps(report, sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
