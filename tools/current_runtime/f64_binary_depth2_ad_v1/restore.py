"""Restore complete bounded F64 source/build/test originals with new physical identities."""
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


def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def save(path, raw, mode=0o644):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as f:
        f.write(raw); f.flush(); os.fsync(f.fileno())
    path.chmod(mode)


def identity(path):
    s = path.lstat()
    assert stat.S_ISREG(s.st_mode) and not path.is_symlink() and s.st_nlink == 1
    return {'physical': [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size,
                         s.st_mtime_ns, s.st_ctime_ns], **pin(path.read_bytes())}


def relative(name):
    path = PurePosixPath(name)
    assert name and not path.is_absolute() and str(path) == name
    assert all(item not in ('', '.', '..') for item in path.parts)
    return path


def decode(rows, expected, target, inputs):
    assert rows and len({row['path'] for row in rows}) == len(rows)
    digest, size = hashlib.sha256(), 0
    with target.open('xb') as f:
        for number, row in enumerate(rows):
            assert row['index'] == number
            path = HERE / relative(row['path']); inputs[str(path)] = identity(path)
            raw = path.read_bytes(); assert pin(raw) == row['encoded'] and raw.endswith(b'\n')
            value = base64.b64decode(raw[:-1], validate=True)
            assert base64.b64encode(value) + b'\n' == raw and pin(value) == row['decoded']
            f.write(value); digest.update(value); size += len(value)
        f.flush(); os.fsync(f.fileno())
    assert {'bytes': size, 'sha256': digest.hexdigest()} == expected


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--compare-originals', action='store_true')
    a = p.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    output = a.output.resolve(); output.mkdir(parents=True, exist_ok=False)
    manifest_path = HERE / 'manifest.json'; raw = manifest_path.read_bytes(); manifest = json.loads(raw)
    assert manifest['schema'] == 'heptatorch.f64-depth2.archive.v1'
    inputs = {str(manifest_path): identity(manifest_path), str(Path(__file__).resolve()): identity(Path(__file__).resolve())}
    decode(manifest['index_parts'], manifest['compressed_index'], output / 'original-index.json.xz', inputs)
    index_raw = lzma.decompress((output / 'original-index.json.xz').read_bytes())
    assert pin(index_raw) == manifest['index']
    index = json.loads(index_raw); assert index['schema'] == 'heptatorch.f64-depth2.original-index.v1'
    rows = index['files']; assert len(rows) == manifest['files']
    assert sum(row['bytes'] for row in rows) == manifest['bytes']
    assert len({row['path'] for row in rows}) == len({row['original_path'] for row in rows}) == len(rows)
    by_sha = {}
    for row in rows:
        relative(row['path']); assert not Path(row['path']).name.startswith('.hepta-lock-')
        by_sha.setdefault(row['sha256'], []).append(row)
    assert len(by_sha) == manifest['objects']
    assert sum(group[0]['bytes'] for group in by_sha.values()) == manifest['object_bytes']
    decode(manifest['parts'], manifest['archive'], output / 'originals.cas.tar.xz', inputs)
    originals = output / 'originals'; originals.mkdir()
    seen, mapped, compared = set(), {}, []
    with lzma.open(output / 'originals.cas.tar.xz', 'rb') as compressed:
        with tarfile.open(fileobj=compressed, mode='r|') as archive:
            for member in archive:
                assert member.isfile() and member.name.startswith('objects/') and member.mode == 0o644
                digest = member.name[8:]; assert len(digest) == 64 and digest in by_sha and digest not in seen
                payload = archive.extractfile(member); assert payload is not None
                raw = payload.read(); assert pin(raw) == {'bytes': member.size, 'sha256': digest}
                for row in by_sha[digest]:
                    assert row['bytes'] == len(raw)
                    target = originals / relative(row['path']); save(target, raw, row['mode'])
                    mapped[row['original_path']] = {'path': str(target), 'logical': row['path'],
                        'original_physical': row['physical'], 'restored': identity(target)}
                    if a.compare_originals:
                        original = Path(row['original_path']); before = identity(original)
                        assert original.read_bytes() == raw and stat.S_IMODE(original.stat().st_mode) == row['mode']
                        assert before['physical'] == row['physical'] and before == identity(original)
                        compared.append({'original': row['original_path'], 'identity': before})
                seen.add(digest)
        assert compressed.read() == b''
    assert seen == set(by_sha) and len(mapped) == len(rows)
    assert inputs == {name: identity(Path(name)) for name in inputs}
    save(output / 'path-map.json', enc(mapped))
    save(output / 'input-identities.json', enc(inputs))
    if a.compare_originals:
        save(output / 'whole-original-comparison.json', enc(compared))
    report = {'status': 'PASS_COMPLETE_F64_DEPTH2_ORIGINALS_RESTORED',
              'files': len(rows), 'bytes': manifest['bytes'], 'objects': len(seen),
              'archive': manifest['archive'], 'index': manifest['index'],
              'all_bytes_and_modes_verified': True, 'public_inputs_physically_unchanged': True,
              'new_physical_identities_recorded': True, 'original_physical_identities_not_transferred': True,
              'whole_originals_compared': len(compared), 'native_executed': False, 'Torch_executed': False,
              'source33_qualified': False, 'original35_qualified': False, 'default_promoted': False}
    save(output / 'report.json', enc(report)); print(json.dumps(report, sort_keys=True))


if __name__ == '__main__':
    main()
