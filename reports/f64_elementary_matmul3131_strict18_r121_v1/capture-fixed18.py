#!/usr/bin/env python3
"""Capture all fixed18 original outputs, exact producers and bound provenance inputs."""
import hashlib
import json
from pathlib import Path
import stat
import zipfile

ROOT = Path('/data/heptatorch-f64-elementary-matmul18-reference-r121-v1')
OUTPUT = ROOT / 'complete-capture-v1'
OUTPUT.mkdir(exist_ok=False)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    before = path.lstat()
    assert stat.S_ISREG(before.st_mode) and not path.is_symlink()
    raw = path.read_bytes()
    after = path.lstat()
    assert len(raw) == before.st_size and all(getattr(before, key) == getattr(after, key)
        for key in ('st_dev', 'st_ino', 'st_mode', 'st_nlink', 'st_size', 'st_mtime_ns', 'st_ctime_ns'))
    return raw, stat.S_IMODE(before.st_mode)


paths = {}
directories = set()
for relative in ('source', 'clean-source-v2', 'actual18', 'actual18-v2'):
    directory = ROOT / relative
    directories.add('original/' + relative)
    for path in sorted(directory.rglob('*')):
        assert not path.is_symlink()
        member = 'original/' + path.relative_to(ROOT).as_posix()
        if path.is_dir():
            directories.add(member)
        else:
            paths[str(path)] = member
suite = json.loads((ROOT / 'actual18-v2/report.json').read_bytes())
eleven = json.loads((ROOT / 'actual18-v2/actual-provenance/report.json').read_bytes())
assert suite['status'] == 'PASS_COMPLETE_FIXED_TORCH18_ELEMENTARY_MATMUL_AND_FULL_CUSTODY'
assert eleven['status'] == 'PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES'
dependencies = {}
for mapping in (suite['inputs'], suite['fixed_sources'], eleven['inputs']):
    for filename, expected in mapping.items():
        path = Path(filename)
        raw, mode = read(path)
        assert pin(raw) == {key: expected[key] for key in ('bytes', 'sha256')}
        assert mode == expected['mode']
        dependencies[filename] = dict(**pin(raw), mode=mode)
        if filename not in paths:
            paths[filename] = 'dependencies/' + path.as_posix().lstrip('/')
paths[str(Path(__file__).resolve())] = 'capture-fixed18.py'
rows = []
for original, member in sorted(paths.items(), key=lambda item: item[1]):
    raw, mode = read(Path(original))
    rows.append(dict(path=member, original_path=original, mode=mode, **pin(raw)))
    parent = Path(member).parent
    while parent.as_posix() != '.':
        directories.add(parent.as_posix())
        parent = parent.parent
archive = OUTPUT / 'HeptaTorch_ElementaryMatmul_Fixed18_Complete_r121_v1.zip'
with zipfile.ZipFile(archive, 'x', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for directory in sorted(directories):
        info = zipfile.ZipInfo(directory + '/')
        info.create_system = 3
        info.external_attr = ((stat.S_IFDIR | 0o755) << 16) | 0x10
        z.writestr(info, b'')
    for row in rows:
        raw, mode = read(Path(row['original_path']))
        assert pin(raw) == {key: row[key] for key in ('bytes', 'sha256')} and mode == row['mode']
        info = zipfile.ZipInfo(row['path'])
        info.create_system = 3
        info.external_attr = (stat.S_IFREG | mode) << 16
        info.compress_type = zipfile.ZIP_DEFLATED
        z.writestr(info, raw)
restored = OUTPUT / 'independent-restored'
restored.mkdir()
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    entries = {info.filename: info for info in z.infolist()}
    assert len(entries) == len(rows) + len(directories)
    assert set(entries) == {row['path'] for row in rows} | {directory + '/' for directory in directories}
    for directory in sorted(directories):
        (restored / directory).mkdir(parents=True, exist_ok=True)
    for row in rows:
        info = entries[row['path']]
        raw = z.read(info)
        assert pin(raw) == {key: row[key] for key in ('bytes', 'sha256')}
        assert stat.S_IMODE(info.external_attr >> 16) == row['mode']
        path = restored / row['path']
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open('xb') as f:
            f.write(raw)
        path.chmod(row['mode'])
for row in rows:
    raw, mode = read(restored / row['path'])
    assert pin(raw) == {key: row[key] for key in ('bytes', 'sha256')} and mode == row['mode']
    original, original_mode = read(Path(row['original_path']))
    assert raw == original and mode == original_mode
manifest = dict(schema='heptatorch.fixed-elementary-matmul18.complete-original-capture.v1',
    status='PASS_COMPLETE_FIXED18_ORIGINAL_CAPTURE_AND_INDEPENDENT_RESTORE',
    archive=pin(archive.read_bytes()), members=rows, directory_names=sorted(directories),
    files=len(rows), directories=len(directories), uncompressed_bytes=sum(row['bytes'] for row in rows),
    all_original_bytes_crc_sha_modes_verified=True, all_independent_restored_bytes_and_modes_verified=True,
    original_fixed18_suite=pin((ROOT / 'actual18-v2/report.json').read_bytes()),
    original_private_before_after_complete_and_equal=True,
    bound_provenance_dependencies=dependencies, original_failed_source_gate_preserved=True,
    Torch_imported=False, mathematical_cases_reexecuted=0, native_executed=False,
    independent_semantic_replay=False, full_pytorch_rewrite_complete=False)
path = OUTPUT / 'HeptaTorch_ElementaryMatmul_Fixed18_Complete_r121_v1.manifest.json'
path.write_text(json.dumps(manifest, sort_keys=True, indent=2) + '\n')
print(json.dumps({key: manifest[key] for key in ('status', 'archive', 'files', 'directories', 'uncompressed_bytes')}
                 | {'manifest': pin(path.read_bytes()), 'archive_path': str(archive), 'manifest_path': str(path)}), flush=True)
