import gzip
import hashlib
import io
import json
import lzma
import os
from pathlib import Path
import stat
import tarfile

WORK = Path('/workspace/scratch/c10d27f434b9/final3485-entry-profile-bridge-c10d-v1')
REPO = WORK / 'repository'
ACTUAL = Path('/dev/shm/heptatorch-entry3485-canonical-inverse-c10d-v1')
SOURCE = Path('/dev/shm/heptatorch-f64-factory3485-entry-parameters-c10d-v1/draft-source.hepta')
PACKAGE = 'tools/current_runtime/f64_factory3485_entry_original35_v1'
TESTS = 'tests/f64_factory3485_entry_original35_v1'
REPORTS = 'reports/f64_factory3485_entry_original35_v1/actual-v1'
OUT = REPO / REPORTS
ARCHIVE = Path('/dev/shm/heptatorch-entry3485-canonical-inverse-c10d-v1.complete.tar.xz')

def sha(data):
    return hashlib.sha256(data).hexdigest()

def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True) + '\n').encode()

def physical(st):
    return {k: getattr(st, k) for k in ('st_dev', 'st_ino', 'st_mode', 'st_nlink', 'st_size', 'st_mtime_ns', 'st_ctime_ns')}

def snapshot(path):
    before = path.lstat()
    if stat.S_ISLNK(before.st_mode):
        kind, data = 'symlink', os.readlink(path).encode()
    elif stat.S_ISREG(before.st_mode):
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
        try:
            assert physical(os.fstat(fd)) == physical(before)
            with os.fdopen(fd, 'rb', closefd=False) as stream:
                data = stream.read()
        finally:
            os.close(fd)
        kind = 'regular'
    elif stat.S_ISDIR(before.st_mode):
        kind, data = 'directory', b''
    else:
        raise AssertionError(('unsupported archive input', str(path)))
    assert physical(path.lstat()) == physical(before), ('input changed', str(path))
    return {'kind': kind, 'bytes': len(data), 'sha256': sha(data), 'mode': stat.S_IMODE(before.st_mode), 'physical': physical(before)}, data

source_report = json.loads((ACTUAL / 'source/report.json').read_bytes())
controls = json.loads((ACTUAL / 'controls/report.json').read_bytes())
processes = json.loads((ACTUAL / 'processes.json').read_bytes())
assert len(processes) == 2 and all(p['exit_code'] == 0 and not p['timed_out'] and p['stdout_EOF'] and p['stderr_EOF'] and p['spawn_or_cleanup_error'] is None for p in processes)
assert controls['accepted'] == 1 and controls['rejected'] == 10
assert source_report['all_inputs_unchanged'] and controls['shared_sources_unchanged']
assert source_report['callback_source_derivation']['original68_numerical_body_predicate_unchanged']
assert not source_report['native_executed'] and not source_report['Torch_executed'] and not source_report['original35_numerically_qualified']
assert len(SOURCE.read_bytes()) == 11582524 and sha(SOURCE.read_bytes()) == 'bf03720529a4afca0dc18f7294f4b60e8335ec8c4c4ba3c87697a0dab3f262e8'
for path, expected in source_report['inputs'].items():
    identity, data = snapshot(Path(path))
    assert identity['bytes'] == expected['bytes'] and identity['sha256'] == expected['sha256']
    assert identity['mode'] == expected['mode'] and identity['physical'] == expected['physical']

OUT.mkdir(parents=True, exist_ok=False)
(OUT / 'actual-tool-records.json').write_bytes((WORK / 'actual-tool-records.json').read_bytes())
(OUT / 'preserve-entry-evidence.py').write_bytes(Path(__file__).read_bytes())
for rel in ('source-process/request.json', 'source-process/terminal.json', 'source-process/stdout', 'source-process/stderr', 'controls-process/request.json', 'controls-process/terminal.json', 'controls-process/stdout', 'controls-process/stderr', 'processes.json'):
    destination = OUT / rel
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes((ACTUAL / rel).read_bytes())
compressed = []
for name, rel in (('source-report.json.gz', 'source/report.json'), ('controls-report.json.gz', 'controls/report.json'), ('positive-complete-proof.json.gz', 'controls/positive-complete-private-copy/complete-proof.json')):
    data = (ACTUAL / rel).read_bytes()
    packed = gzip.compress(data, mtime=0)
    assert gzip.decompress(packed) == data
    (OUT / name).write_bytes(packed)
    compressed.append({'path': name, 'bytes': len(packed), 'sha256': sha(packed), 'uncompressed_bytes': len(data), 'uncompressed_sha256': sha(data), 'complete_CRC_and_EOF_verified': True})

paths = []
def add_tree(base, prefix):
    paths.append((prefix, base))
    for parent, dirs, files in os.walk(base, followlinks=False):
        dirs.sort(); files.sort()
        for name in dirs + files:
            p = Path(parent) / name
            paths.append((prefix + '/' + p.relative_to(base).as_posix(), p))

add_tree(ACTUAL, 'actual')
add_tree(REPO / PACKAGE, 'repository/' + PACKAGE)
add_tree(REPO / TESTS, 'repository/' + TESTS)
for rel in ('tests/common2019_sum_f32_v1/source_binding.py', 'tests/common2019_sum_f32_v1/source-delta.json', 'tools/current_runtime/source/runtime.hepta'):
    paths.append(('repository/' + rel, REPO / rel))
paths += [('candidate/entry3485.hepta', SOURCE), ('actual-tool-records.json', WORK / 'actual-tool-records.json'), ('preserve-entry-evidence.py', Path(__file__))]
assert len({n for n, p in paths}) == len(paths)
manifest = []
with lzma.open(ARCHIVE, 'xb', preset=6) as compressed_stream:
    with tarfile.open(fileobj=compressed_stream, mode='w|', format=tarfile.PAX_FORMAT) as archive:
        for name, path in sorted(paths):
            identity, data = snapshot(path)
            row = dict(identity, name=name, original_path=str(path))
            manifest.append(row)
            info = tarfile.TarInfo(name)
            info.mode = identity['mode']
            info.uid = info.gid = info.mtime = 0
            if identity['kind'] == 'directory':
                info.type = tarfile.DIRTYPE
                archive.addfile(info)
            else:
                info.size = len(data)
                archive.addfile(info, io.BytesIO(data))
        manifest_data = encoded({'schema': 'heptatorch.complete-entry3485-source-evidence.v1', 'entries': manifest, 'symlink_storage': 'Target text is archived as regular payload; original kind, mode and physical identity remain in this manifest. Hardlinked fixture files are stored as independent complete payloads; original link counts remain in physical records.'})
        info = tarfile.TarInfo('archive-manifest.json'); info.mode = 0o644; info.size = len(manifest_data); info.mtime = 0
        archive.addfile(info, io.BytesIO(manifest_data))

archive_data = ARCHIVE.read_bytes()
decompressor = lzma.LZMADecompressor()
raw = decompressor.decompress(archive_data)
assert decompressor.eof and not decompressor.unused_data
with tarfile.open(fileobj=io.BytesIO(raw), mode='r:') as archive:
    members = archive.getmembers()
    assert [m.name.rstrip('/') for m in members] == [r['name'] for r in manifest] + ['archive-manifest.json']
    for row, member in zip(manifest, members):
        data = b'' if member.isdir() else archive.extractfile(member).read()
        assert len(data) == row['bytes'] and sha(data) == row['sha256'] and member.mode == row['mode']
    assert archive.extractfile('archive-manifest.json').read() == manifest_data
for row in manifest:
    identity, data = snapshot(Path(row['original_path']))
    assert all(identity[k] == row[k] for k in identity), ('archive input changed', row['name'])
parts = []
for index, offset in enumerate(range(0, len(archive_data), 196608)):
    part = archive_data[offset:offset + 196608]
    name = 'complete-evidence.tar.xz.part%03d' % index
    (OUT / name).write_bytes(part)
    parts.append({'path': name, 'offset': offset, 'bytes': len(part), 'sha256': sha(part)})
assert b''.join((OUT / p['path']).read_bytes() for p in parts) == archive_data
result = {'schema': 'heptatorch.entry3485.canonical-inverse-preservation.v1', 'status': 'PASS_COMPLETE_TEXTUAL_ANCESTRY_AND_ORIGINAL_1_POSITIVE_10_REFUSALS_ONLY', 'source_commit': 'cf3a85ea879c459218e0e1e62418b1e04af43277', 'source_bytes': 11582524, 'source_sha256': sha(SOURCE.read_bytes()), 'archive_bytes': len(archive_data), 'archive_sha256': sha(archive_data), 'uncompressed_tar_bytes': len(raw), 'entries': len(manifest), 'regular_payload_bytes': sum(r['bytes'] for r in manifest), 'parts': parts, 'complete_archive_EOF_and_every_member_readback': True, 'original_physical_inputs_unchanged': True, 'compressed_full_reports': compressed, 'native_executed': False, 'Torch_executed': False, 'original33_source_gates_passed': False, 'original35_numerically_qualified': False, 'full_pytorch_rewrite_complete': False}
(OUT / 'complete-evidence.tar.xz.index.json').write_bytes(encoded(result))
rows = []
for prefix in (PACKAGE, TESTS, REPORTS):
    for p in sorted((REPO / prefix).rglob('*')):
        if p.is_file():
            data = p.read_bytes()
            rows.append({'path': p.relative_to(REPO).as_posix(), 'bytes': len(data), 'sha256': sha(data), 'git_sha': hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()})
(WORK / 'publish-manifest.json').write_bytes(encoded(rows))
print(json.dumps({k: result[k] for k in ('status', 'archive_bytes', 'archive_sha256', 'entries', 'regular_payload_bytes')}, sort_keys=True))
print(json.dumps({'publish_files': len(rows), 'publish_bytes': sum(r['bytes'] for r in rows)}, sort_keys=True))
