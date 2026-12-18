import hashlib, json, os, stat, zipfile
from pathlib import Path

WORK = Path('/workspace/scratch/c10d27f434b9/final3485-entry-profile-bridge-c10d-v1')
REPO = WORK / 'repository'
PACKAGE = 'tools/current_runtime/f64_factory3485_entry_profile_v1'
TESTS = 'tests/f64_factory3485_entry_profile_v1'
REPORTS = 'reports/f64_factory3485_entry_profile_v1/partition-and-interpreter-v1'
OUT = REPO / REPORTS
PARTITION = Path('/dev/shm/heptatorch-entry3485-dense-partition-c10d-v1')
INTERPRETER = Path('/dev/shm/heptatorch-entry3485-source-interpreter-controls-c10d-v1')
SOURCE = Path('/dev/shm/heptatorch-f64-factory3485-entry-parameters-c10d-v1/draft-source.hepta')
ARCHIVE = Path('/dev/shm/heptatorch-entry3485-partition-interpreter-c10d-v1.zip')
FIELDS = ('st_dev', 'st_ino', 'st_mode', 'st_nlink', 'st_size', 'st_mtime_ns', 'st_ctime_ns')

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True) + '\n').encode()

def snapshot(path):
    before = path.lstat()
    physical = {k: getattr(before, k) for k in FIELDS}
    if stat.S_ISREG(before.st_mode):
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
        try:
            assert {k: getattr(os.fstat(fd), k) for k in FIELDS} == physical
            with os.fdopen(fd, 'rb', closefd=False) as stream:
                raw = stream.read()
        finally:
            os.close(fd)
        kind = 'file'
    elif stat.S_ISDIR(before.st_mode):
        kind, raw = 'directory', b''
    elif stat.S_ISLNK(before.st_mode):
        kind, raw = 'symlink', os.readlink(path).encode()
    else:
        raise AssertionError(('unsupported input', str(path)))
    assert {k: getattr(path.lstat(), k) for k in FIELDS} == physical
    return dict(kind=kind, bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(before.st_mode), physical=physical), raw

partition = json.loads((PARTITION / 'partition/report.json').read_bytes())
interpreter = json.loads((INTERPRETER / 'controls/report.json').read_bytes())
assert partition['functions'] == partition['complete_core_bodies_matched'] == 3485 and partition['units'] == 30
assert partition['prefix'] == 'hiafactory3485entry' and partition['all_unit_sources_reconstructed_byte_exact']
assert interpreter['accepted'] == 1 and interpreter['rejected'] == 16 and interpreter['complete_shared_inputs_unchanged']
assert not partition['actual_cold_build_admitted'] and not interpreter['actual_two_cold_admitted']
assert len(SOURCE.read_bytes()) == 11582524 and sha(SOURCE.read_bytes()) == 'bf03720529a4afca0dc18f7294f4b60e8335ec8c4c4ba3c87697a0dab3f262e8'
for table in (partition['whole_inputs_after'], interpreter['complete_shared_input_records']):
    for path, expected in table.items():
        actual, raw = snapshot(Path(path))
        assert actual['bytes'] == expected['bytes'] and actual['sha256'] == expected['sha256']
        assert actual['physical'] == expected.get('physical', expected.get('physical_identity'))
for root in (PARTITION, INTERPRETER):
    process = json.loads((root / 'complete-process.json').read_bytes())
    assert process['exit_code'] == 0 and process['stdout_EOF'] and process['stderr_EOF']
    assert not process['timed_out'] and process['spawn_or_cleanup_error'] is None

OUT.mkdir(parents=True, exist_ok=False)
(OUT / 'actual-tool-records.json').write_bytes((WORK / 'partition-interpreter-actual-tools.json').read_bytes())
(OUT / 'preserve-partition-interpreter.py').write_bytes(Path(__file__).read_bytes())
for label, root, report_name in [('partition', PARTITION, 'partition/report.json'), ('interpreter', INTERPRETER, 'controls/report.json')]:
    directory = OUT / label
    directory.mkdir()
    (directory / 'report.json').write_bytes((root / report_name).read_bytes())
    (directory / 'complete-process.json').write_bytes((root / 'complete-process.json').read_bytes())
    for name in ('request.json', 'terminal.json', 'stdout', 'stderr'):
        (directory / name).write_bytes((root / 'process' / name).read_bytes())

paths = []
def tree(root, prefix):
    paths.append((prefix, root))
    for parent, dirs, files in os.walk(root, followlinks=False):
        dirs.sort(); files.sort()
        for name in dirs + files:
            path = Path(parent) / name
            paths.append((prefix + '/' + path.relative_to(root).as_posix(), path))
tree(PARTITION, 'actual-partition')
tree(INTERPRETER, 'actual-interpreter-controls')
tree(REPO / PACKAGE, 'repository/' + PACKAGE)
tree(REPO / TESTS, 'repository/' + TESTS)
paths += [('candidate/entry3485.hepta', SOURCE), ('actual-tool-records.json', WORK / 'partition-interpreter-actual-tools.json'), ('preserve-partition-interpreter.py', Path(__file__))]
assert len(paths) == len(set(name for name, path in paths))
entries = []
with zipfile.ZipFile(ARCHIVE, 'x', compression=zipfile.ZIP_DEFLATED, compresslevel=6, allowZip64=True) as archive:
    for name, path in sorted(paths):
        row, raw = snapshot(path)
        row.update(name=name, original_path=str(path))
        entries.append(row)
        info = zipfile.ZipInfo(name + ('/' if row['kind'] == 'directory' else ''))
        info.create_system = 3
        info.compress_type = zipfile.ZIP_DEFLATED
        info.external_attr = ((stat.S_IFDIR if row['kind'] == 'directory' else stat.S_IFREG) | row['mode']) << 16
        archive.writestr(info, raw)
    manifest = encode(dict(schema='heptatorch.entry3485.partition-interpreter-complete-archive.v1', entries=entries,
        symlink_storage='Original symlink target text is stored as a regular member. Its original kind, mode and physical identity remain explicit in this manifest.'))
    archive.writestr('archive-manifest.json', manifest)
with zipfile.ZipFile(ARCHIVE, 'r') as archive:
    names = archive.namelist()
    assert names == [r['name'] + ('/' if r['kind'] == 'directory' else '') for r in entries] + ['archive-manifest.json']
    assert len(names) == len(set(names))
    for row, name in zip(entries, names):
        raw = archive.read(name)
        assert len(raw) == row['bytes'] and sha(raw) == row['sha256']
        assert stat.S_IMODE(archive.getinfo(name).external_attr >> 16) == row['mode']
    assert archive.read('archive-manifest.json') == manifest
for row in entries:
    actual, raw = snapshot(Path(row['original_path']))
    assert all(actual[k] == row[k] for k in actual), ('input changed', row['name'])
packed = ARCHIVE.read_bytes()
assert packed[-22:-18] == b'PK\x05\x06' and packed[-2:] == b'\0\0'
parts = []
for index, offset in enumerate(range(0, len(packed), 196608)):
    raw = packed[offset:offset + 196608]
    name = 'complete-evidence.zip.part%03d' % index
    (OUT / name).write_bytes(raw)
    parts.append(dict(path=name, offset=offset, bytes=len(raw), sha256=sha(raw)))
assert b''.join((OUT / p['path']).read_bytes() for p in parts) == packed
result = dict(schema='heptatorch.entry3485.partition-interpreter-preservation.v1',
    status='PASS_COMPLETE_DENSE30_AND_ORIGINAL_INTERPRETER_SELECTOR_CONTROLS_ONLY',
    archive_bytes=len(packed), archive_sha256=sha(packed), entries=len(entries),
    original_payload_bytes=sum(r['bytes'] for r in entries), parts=parts,
    complete_every_member_CRC_and_whole_bytes_checked=True, exact_end_of_archive_checked=True,
    original_inputs_unchanged=True, dense_functions=3485, dense_units=30, selector_accepted=1, selector_rejected=16,
    actual_two_cold_admitted=False, native_executed=False, Torch_executed=False,
    original35_numerically_qualified=False, full_pytorch_rewrite_complete=False)
(OUT / 'index.json').write_bytes(encode(result))
print(json.dumps({k: result[k] for k in ('status', 'archive_bytes', 'archive_sha256', 'entries', 'original_payload_bytes')}, sort_keys=True))
