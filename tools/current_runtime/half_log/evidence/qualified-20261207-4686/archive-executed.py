#!/usr/bin/env python3
"""Preserve the complete standalone Half log run and independently read every archive byte."""
import hashlib
import importlib.util
import json
import lzma
from pathlib import Path
import shutil
import stat
import tarfile

ROOT = Path('/workspace/scratch/4686c79e6ecf')
REPOSITORY = ROOT / 'HeptaTorch'
RUN = Path('/tmp/heptatorch-4686-half-log-v1')
OUTPUT = REPOSITORY / 'tools/current_runtime/half_log/evidence/qualified-20261207-4686'
spec = importlib.util.spec_from_file_location('archive_primitives', REPOSITORY / 'tools/current_runtime/native_integration/archive.py')
archive = importlib.util.module_from_spec(spec)
spec.loader.exec_module(archive)
archive.PART_BYTES = 2 << 20
ci = json.loads((RUN / 'ci.json').read_bytes())
assert ci['status'] == 'PASS' and ci['case_count'] == 976 and ci['different_cases'] == 0
readback_path = ROOT / 'half_log_independent_readback.json'
readback = json.loads(readback_path.read_bytes())
assert readback['status'] == 'PASS_SCOPED_PHYSICAL_READBACK'
assert readback['native_sha256'] == ci['native_sha256']
assert readback['qualification_sha256'] == ci['qualification_sha256']
sources = {}
for path in sorted(RUN.rglob('*')):
    assert not path.is_symlink()
    if path.is_file():
        sources['run/' + path.relative_to(RUN).as_posix()] = path
for absolute, digest in ci['source_inputs'].items():
    path = Path(absolute)
    assert path.is_file() and not path.is_symlink() and archive.digest(path) == digest
    name = ('executed-source/' + path.relative_to(REPOSITORY).as_posix()
            if path.is_relative_to(REPOSITORY) else 'fixed-inputs/' + path.relative_to(path.anchor).as_posix())
    sources[name] = path
for path in (ROOT / 'audit_half_log_readback.py', readback_path, Path(__file__)):
    sources['independent-readback/' + path.name] = path
files = []
for name, path in sorted(sources.items()):
    st = path.stat()
    files.append({'path': name, 'bytes': st.st_size, 'mode': stat.S_IMODE(st.st_mode),
                  'sha256': archive.digest(path), 'original_path': str(path)})
OUTPUT.mkdir(parents=True, exist_ok=False)
parts = archive.Parts(OUTPUT)
try:
    filters = [{'id': lzma.FILTER_LZMA2, 'preset': 3, 'dict_size': 64 << 20}]
    with lzma.LZMAFile(parts, 'wb', format=lzma.FORMAT_XZ, filters=filters) as compressed:
        with tarfile.open(fileobj=compressed, mode='w|', format=tarfile.PAX_FORMAT) as tar:
            for row in files:
                info = tarfile.TarInfo(row['path'])
                info.size = row['bytes']; info.mode = row['mode']; info.mtime = 0
                info.uid = info.gid = 0
                with sources[row['path']].open('rb') as stream:
                    tar.addfile(info, stream)
finally:
    parts.close()
for row in files:
    path = sources[row['path']]
    assert path.stat().st_size == row['bytes'] and archive.digest(path) == row['sha256']
    assert stat.S_IMODE(path.stat().st_mode) == row['mode']
manifest = {'schema': 'heptatorch.half-log-full-archive.v1',
            'native_run_status': ci['status'], 'source_sha256': ci['source_sha256'],
            'native_sha256': ci['native_sha256'], 'case_count': ci['case_count'],
            'ci_sha256': archive.digest(RUN / 'ci.json'), 'archive_bytes': parts.bytes,
            'archive_sha256': parts.sha.hexdigest(), 'compression': 'xz',
            'lzma2_dictionary_bytes': 64 << 20, 'part_maximum_bytes': archive.PART_BYTES,
            'parts': [{'path': p.name, 'bytes': p.stat().st_size, 'sha256': archive.digest(p)} for p in parts.paths],
            'files': files, 'all_original_inputs_unchanged_after_archive': True,
            'canonical_credit': False, 'full_pytorch_rewrite_complete': False}
archive.save(OUTPUT / 'manifest.json', manifest)
receipt = archive.verify(OUTPUT, manifest)
archive.save(OUTPUT / 'verification.json', receipt)
for source, name in ((RUN / 'ci.json', 'ci.json'), (RUN / 'source-controls.json', 'source-controls.json'),
                     (readback_path, 'independent-readback.json'),
                     (ROOT / 'audit_half_log_readback.py', 'independent-readback.py'),
                     (Path(__file__), 'archive-executed.py')):
    shutil.copyfile(source, OUTPUT / name)
print(json.dumps(receipt, sort_keys=True))
