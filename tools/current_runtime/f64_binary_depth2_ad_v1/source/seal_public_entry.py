"""Preserve every public-entry output using exact references to the base archive."""
import base64
import hashlib
import io
import json
import lzma
import os
from pathlib import Path
import stat
import tarfile

P = Path(__file__).resolve().parent
Q = P / 'repository/tools/current_runtime/f64_binary_depth2_ad_v1'
E = Path('/tmp/HeptaTorch-f64-depth2-public-entry-v1')


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2) + '\n').encode()


def put(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as f:
        f.write(raw); f.flush(); os.fsync(f.fileno())


def physical(path):
    s = path.lstat(); assert stat.S_ISREG(s.st_mode) and not path.is_symlink() and s.st_nlink == 1
    return [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns]


def main():
    original_index = json.loads(lzma.decompress((P / 'original-index.json.xz').read_bytes()))
    reused = {}
    for row in original_index['files']:
        reused.setdefault(row['sha256'], {'kind': 'base-file', 'path': row['path']})
    for name, kind in [('complete-originals.cas.tar.xz', 'base-archive'), ('original-index.json.xz', 'base-index')]:
        reused[pin((P / name).read_bytes())['sha256']] = {'kind': kind}
    for path in sorted(Q.rglob('*')):
        if path.is_file():
            reused.setdefault(pin(path.read_bytes())['sha256'], {'kind': 'public-file', 'path': path.relative_to(Q).as_posix()})
    sources = [(p, 'output/' + p.relative_to(E).as_posix()) for p in sorted(E.rglob('*')) if p.is_file()]
    sources += [(p, 'controller/' + p.name) for p in sorted((P / 'public-entry-control-v1').iterdir())]
    sources += [(p, 'executed-code/' + p.relative_to(P / 'entry-v1-source').as_posix())
                for p in sorted((P / 'entry-v1-source').rglob('*')) if p.is_file()]
    rows, objects = [], {}
    for path, logical in sources:
        before = physical(path); raw = path.read_bytes(); assert before == physical(path)
        item = pin(raw); recipe = reused.get(item['sha256'])
        if recipe is None:
            recipe = {'kind': 'record-object', 'sha256': item['sha256']}
            if item['sha256'] in objects:
                assert raw == objects[item['sha256']].read_bytes()
            else:
                objects[item['sha256']] = path
        rows.append({'path': logical, 'original_path': str(path), 'physical': before,
                     'mode': stat.S_IMODE(path.stat().st_mode), **item, 'recovery': recipe})
    index = {'schema': 'heptatorch.f64-depth2.public-execution-index.v1', 'files': rows,
             'base_index': pin(lzma.decompress((P / 'original-index.json.xz').read_bytes())),
             'all_complete_outputs_recoverable': True, 'old_physical_identity_not_transferred': True}
    archive_path = P / 'public-entry-record.cas.tar.xz'
    with archive_path.open('xb') as f:
        with lzma.LZMAFile(f, 'wb', preset=1) as compressed:
            with tarfile.open(fileobj=compressed, mode='w|', format=tarfile.PAX_FORMAT) as tar:
                for digest, path in sorted(objects.items()):
                    raw = path.read_bytes(); assert pin(raw)['sha256'] == digest
                    info = tarfile.TarInfo('objects/' + digest); info.mode = 0o644; info.size = len(raw)
                    info.uid = info.gid = info.mtime = 0; info.uname = info.gname = ''
                    tar.addfile(info, io.BytesIO(raw))
        f.flush(); os.fsync(f.fileno())
    for row in rows:
        p = Path(row['original_path']); assert physical(p) == row['physical']
        assert pin(p.read_bytes()) == {k: row[k] for k in ('bytes', 'sha256')}
    index_raw = enc(index); index_xz = lzma.compress(index_raw, preset=1)
    put(P / 'public-entry-record-index.json.xz', index_xz)
    groups = []
    for path, folder in [(archive_path, 'record-parts'), (P / 'public-entry-record-index.json.xz', 'record-index-parts')]:
        parts = []
        with path.open('rb') as f:
            while raw := f.read(131072):
                b = base64.b64encode(raw) + b'\n'; name = folder + '/' + format(len(parts), '04d') + '.xz.b64'
                put(Q / name, b); parts.append({'index': len(parts), 'path': name, 'encoded': pin(b), 'decoded': pin(raw)})
        groups.append(parts)
    manifest = {'schema': 'heptatorch.f64-depth2.public-execution.v1',
                'archive': pin(archive_path.read_bytes()), 'compressed_index': pin(index_xz), 'index': pin(index_raw),
                'parts': groups[0], 'index_parts': groups[1], 'files': len(rows),
                'bytes': sum(row['bytes'] for row in rows), 'new_objects': len(objects),
                'all_source_output_bytes_and_original_physical_unchanged': True,
                'whole_base_archive_references_explicit': True,
                'entry': pin((E / 'report.json').read_bytes()), 'controller': pin((P / 'public-entry-control-v1/terminal.json').read_bytes())}
    put(Q / 'public-execution.json', enc(manifest))
    for original, name in [(E / 'report.json', 'report.json'), (P / 'public-entry-control-v1/terminal.json', 'terminal.json')]:
        put(Q / 'evidence/public-entry' / name, original.read_bytes())
    print(json.dumps({k: v for k, v in manifest.items() if k not in ('parts', 'index_parts')}, sort_keys=True))


if __name__ == '__main__':
    main()
