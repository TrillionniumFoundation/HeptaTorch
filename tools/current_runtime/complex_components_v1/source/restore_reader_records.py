"""Restore the complete first public replay records with distinct fresh physical identities."""
import argparse, base64, hashlib, json, lzma, os, stat, tarfile
from pathlib import Path, PurePosixPath

ATTRS = ('st_dev', 'st_ino', 'st_mode', 'st_nlink', 'st_size', 'st_mtime_ns', 'st_ctime_ns')
def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}
def enc(obj):
    return (json.dumps(obj, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()
def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--output', type=Path, required=True)
    a = parser.parse_args()
    a.output.mkdir(parents=True, exist_ok=False)
    U = Path(__file__).resolve().parent.parent
    meta = json.loads((U / 'reader-records.json').read_bytes())
    compressed = a.output / 'records.tar.xz'
    h, size = hashlib.sha256(), 0
    with compressed.open('xb') as out:
        for item in meta['parts']:
            raw = (U / item['path']).read_bytes()
            assert pin(raw) == {k: item[k] for k in ('bytes', 'sha256')}
            decoded = base64.b64decode(raw.strip(), validate=True)
            assert pin(decoded) == item['decoded']
            assert out.write(decoded) == len(decoded)
            h.update(decoded)
            size += len(decoded)
    assert {'bytes': size, 'sha256': h.hexdigest()} == meta['archive']
    decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
    tarpath = a.output / 'records.tar'
    with compressed.open('rb') as src, tarpath.open('xb') as dst:
        for incoming in iter(lambda: src.read(65536), b''):
            assert not decoder.eof
            raw = decoder.decompress(incoming, max_length=1048576)
            while True:
                assert dst.write(raw) == len(raw)
                if decoder.eof or decoder.needs_input:
                    break
                raw = decoder.decompress(b'', max_length=1048576)
            assert not decoder.unused_data
    assert decoder.eof and decoder.check == lzma.CHECK_CRC64 and not decoder.unused_data
    fresh, total, seen = [], 0, set()
    restored = a.output / 'records'
    with tarfile.open(tarpath, 'r:') as archive:
        members = iter(archive)
        first = next(members)
        assert first.name == 'index.json' and first.isfile()
        raw = archive.extractfile(first).read()
        assert pin(raw) == meta['index']
        index = json.loads(raw)
        rows = {r['path']: r for r in index['files']}
        assert len(rows) == index['count'] == meta['files']
        for member in members:
            assert member.isfile() and member.name in rows and member.name not in seen
            rel = PurePosixPath(member.name)
            assert not rel.is_absolute() and '..' not in rel.parts and rel.as_posix() == member.name
            raw = archive.extractfile(member).read()
            row = rows[member.name]
            assert pin(raw) == {k: row[k] for k in ('bytes', 'sha256')} and member.mode == row['mode']
            path = restored / member.name
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open('xb') as f:
                assert f.write(raw) == len(raw)
            path.chmod(member.mode)
            s = path.lstat()
            assert stat.S_ISREG(s.st_mode) and stat.S_IMODE(s.st_mode) == row['mode']
            assert pin(path.read_bytes()) == pin(raw)
            fresh.append({'path': member.name, **pin(raw), 'mode': member.mode,
                          'physical': {k: getattr(s, k) for k in ATTRS}})
            total += len(raw)
            seen.add(member.name)
        assert seen == set(rows) and total == index['bytes'] == meta['original_bytes']
    for row in fresh:
        path = restored / row['path']
        assert {k: getattr(path.lstat(), k) for k in ATTRS} == row['physical']
        assert pin(path.read_bytes()) == {k: row[k] for k in ('bytes', 'sha256')}
    for name, obj in [('fresh-physical.json', fresh), ('original-index.json', index),
                      ('report.json', {'status': 'PASS', 'files': len(fresh), 'bytes': total,
                                       'new_physical_identities': True, 'native_executed': False,
                                       'torch_executed': False, 'source33_qualified': False})]:
        with (a.output / name).open('xb') as f:
            raw = enc(obj)
            assert f.write(raw) == len(raw)
            f.flush()
            os.fsync(f.fileno())
    print(json.dumps({'status': 'PASS', 'files': len(fresh), 'bytes': total}))
if __name__ == '__main__':
    main()
