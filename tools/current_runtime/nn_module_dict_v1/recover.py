"""Recover every complete original record with exact bytes and modes."""
import base64, hashlib, io, json, lzma, os, stat, tarfile
from pathlib import Path, PurePosixPath

ARCHIVE = {'bytes': 1238260, 'sha256': 'de74102cf35d0a78d5e53a9e449f18cf2a1879ee8fbdbad1faa13fa500840dbe'}
MANIFEST = {'bytes': 268994, 'sha256': '2d07bdd3504bc65822970818eaee5307d8d5f5bf8886e8ed8192abbe051613d1'}
def pin(raw): return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}

def recover(package, output):
    package, output = Path(package), Path(output)
    index = json.loads((package / 'archive/index.json').read_bytes())
    assert index['archive'] == ARCHIVE and index['manifest'] == MANIFEST
    blocks, offset = [], 0
    for record in index['parts']:
        name = PurePosixPath(record['path'])
        assert not name.is_absolute() and '..' not in name.parts and name.parts[0] == 'parts'
        encoded = (package / 'archive' / name).read_bytes()
        assert pin(encoded) == record['encoded'] and encoded.endswith(b'\n')
        raw = base64.b64decode(encoded[:-1], validate=True)
        assert base64.b64encode(raw) + b'\n' == encoded and pin(raw) == record['decoded']
        assert record['offset'] == offset; offset += len(raw); blocks.append(raw)
    raw = b''.join(blocks); assert pin(raw) == ARCHIVE
    decoder = lzma.LZMADecompressor(); plain = decoder.decompress(raw)
    assert decoder.eof and not decoder.unused_data
    output.mkdir(parents=True, exist_ok=False)
    with tarfile.open(fileobj=io.BytesIO(plain), mode='r:') as archive:
        members = archive.getmembers(); by_name = {m.name: m for m in members}
        assert len(members) == len(by_name)
        assert all(m.isfile() and not m.issym() and not m.islnk() and not m.mode & 0o7000 for m in members)
        manifest_raw = archive.extractfile(by_name['manifest.json']).read(); assert pin(manifest_raw) == MANIFEST
        manifest = json.loads(manifest_raw); rows = manifest['files']
        assert len(rows) == manifest['count'] == index['originals'] == 614
        assert sum(r['bytes'] for r in rows) == manifest['bytes'] == index['original_bytes'] == 8323067
        assert set(by_name) == {'manifest.json'} | {'originals/' + r['path'] for r in rows}
        restored = []
        for record in rows:
            name = PurePosixPath(record['path'])
            assert not name.is_absolute() and '..' not in name.parts
            member = by_name['originals/' + record['path']]
            raw = archive.extractfile(member).read()
            assert pin(raw) == {k: record[k] for k in ('bytes', 'sha256')} and member.mode == record['mode']
            path = output / name; path.parent.mkdir(parents=True, exist_ok=True)
            with path.open('xb') as f: f.write(raw); f.flush(); os.fsync(f.fileno())
            path.chmod(record['mode']); current = path.stat()
            assert stat.S_ISREG(current.st_mode) and current.st_nlink == 1
            assert path.read_bytes() == raw and current.st_mode & 0o777 == record['mode']
            restored.append({'path': record['path'], **pin(raw), 'mode': record['mode'],
                             'restored_dev': current.st_dev, 'restored_ino': current.st_ino})
    return {'status': 'PASS_COMPLETE_ORIGINAL_RECOVERY', 'originals': len(restored),
            'original_bytes': 8323067, 'archive': ARCHIVE, 'manifest': MANIFEST,
            'old_physical_identity_transferred': False, 'files': restored}
