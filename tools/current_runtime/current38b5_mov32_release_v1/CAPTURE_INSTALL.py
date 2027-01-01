#!/usr/bin/env python3
"""Retain complete original installation records without rerunning an application."""
import base64
import hashlib
import json
from pathlib import Path
import resource
import signal
import stat
import time

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / 'integration38b5-mov32-v1'
OUT = BASE / 'delivery-v1'


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest(),
            'git_blob_sha': hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()}


def read(path, watched):
    assert not any(p.is_symlink() for p in (path, *path.parents))
    before = path.stat()
    assert stat.S_ISREG(before.st_mode)
    raw = path.read_bytes()
    after = path.stat()
    attrs = ('st_dev', 'st_ino', 'st_mode', 'st_nlink', 'st_size', 'st_mtime_ns', 'st_ctime_ns')
    physical = tuple(getattr(before, key) for key in attrs)
    assert physical == tuple(getattr(after, key) for key in attrs)
    watched.append((path, physical, pin(raw)))
    return raw


def put(name, value):
    raw = (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()
    path = OUT / name
    with path.open('xb') as stream:
        assert stream.write(raw) == len(raw)
    assert path.read_bytes() == raw
    return path, pin(raw)


def main():
    cpu, wall = time.process_time(), time.monotonic()
    resource.setrlimit(resource.RLIMIT_CPU, (30, 30))
    resource.setrlimit(resource.RLIMIT_AS, (512 << 20, 512 << 20))
    signal.alarm(60)
    assert not OUT.exists()
    OUT.mkdir()
    watched = []
    originals = sorted(p for p in (BASE / 'executor-original').rglob('*') if p.is_file())
    originals += sorted(p for p in (BASE / 'actual-installed-smoke-v1').rglob('*') if p.is_file())
    originals.append(BASE / 'installed-v1' / 'INSTALLATION.json')
    assert len(originals) == 32 and len(set(originals)) == 32
    rows = []
    for path in originals:
        raw = read(path, watched)
        rows.append({'path': path.relative_to(BASE).as_posix(), **pin(raw),
                     'base64': base64.b64encode(raw).decode('ascii')})
    capsule = {'schema': 'heptatorch.install.complete-original-files.v1',
               'file_count': len(rows), 'decoded_bytes': sum(row['bytes'] for row in rows), 'files': rows}
    carrier_path, carrier_pin = put('ORIGINAL_FILES.json', capsule)
    restored = json.loads(carrier_path.read_bytes())
    assert len(restored['files']) == 32
    for row, path in zip(restored['files'], originals):
        raw = base64.b64decode(row['base64'], validate=True)
        assert pin(raw) == {k: row[k] for k in ('bytes', 'sha256', 'git_blob_sha')}
        assert raw == path.read_bytes() and row['path'] == path.relative_to(BASE).as_posix()
    release = BASE / 'release-v1'
    manifest = json.loads(read(release / 'MANIFEST.json', watched))
    smoke = json.loads(read(BASE / 'actual-installed-smoke-v1/result/REPORT.json', watched))
    terminal = json.loads(read(BASE / 'actual-installed-smoke-v1/TERMINAL.json', watched))
    assert smoke['status'] == 'PASS_COMPLETE_INSTALL_AND_TWO_PUBLIC_NATIVE_CASES'
    assert smoke['all_complete_inputs_unchanged'] and len(smoke['cases']) == 2
    assert terminal['exit_code'] == 0 and terminal['stdout_eof'] and terminal['stderr_eof']
    assert terminal['child_reaped'] and terminal['process_group_gone'] and not terminal['timed_out']
    assert manifest['file_count'] == 130 and manifest['decoded_bytes'] == 50370719
    report = {'schema': 'heptatorch.install.complete-original-capture.v1',
              'status': 'PASS_COMPLETE32_ORIGINAL_FILES', 'carrier': carrier_pin,
              'original_files': 32, 'original_bytes': capsule['decoded_bytes'],
              'complete_lossless_base64_roundtrip': True,
              'release_archive': manifest['archive'], 'release_files': 130,
              'release_decoded_bytes': manifest['decoded_bytes'],
              'smoke_report': pin((BASE / 'actual-installed-smoke-v1/result/REPORT.json').read_bytes()),
              'observed_smoke_CPU_seconds': terminal['actual_child_CPU_seconds'],
              'observed_smoke_wall_seconds': terminal['elapsed_seconds'],
              'complete_installed_source_check': smoke['complete_original_source_check']['status'],
              'native_cases': [{k: case[k] for k in ('name', 'shape', 'status', 'frames', 'native_updates', 'expected_version')}
                               for case in smoke['cases']],
              'standalone_source_cli_executed': False,
              'complete_source_result_is_separate_smoke_identity': True,
              'native_or_Torch_or_VM_or_compiler_reexecuted': False,
              'full_PyTorch': False, 'default_qualification_changed': False}
    publications = []
    release_files = sorted(p for p in release.rglob('*') if p.is_file() and p.suffix != '.zip')
    assert len(release_files) == 52
    for path in release_files:
        raw = read(path, watched)
        raw.decode('utf-8')
        publications.append({'path': 'runtime/current38b5_mov32_release_v1/' + path.relative_to(release).as_posix(),
                             'local_path': str(path), **pin(raw)})
    for name in ('BUILD_RELEASE.py', 'INSTALL_TEMPLATE.py', 'CHECK_INSTALL.py', 'CAPTURE_INSTALL.py', 'REQUEST_INSTALLED_SMOKE.json', 'REQUEST_INSTALLED_SMOKE.v2.json', 'DERIVE_RELEASE_CONTROLS.py', 'DERIVE_RELEASE_CONTROLS.v2.py', 'FIX_CLIENT_RECORD_ROLE_COUNT.py', 'COMPLETE_DERIVER_ROLE_COUNT_INVERSE.json', 'COMPLETE_RELEASE_BUILDER_RELATION.json', 'VALIDATED_CLIENT14_BINDING.json', 'DERIVE_SMOKE_CONTROLS.py', 'COMPLETE_SMOKE_RELATION.json', 'BIND_ORIGINAL_SMOKE_REQUEST.py', 'COMPLETE_SMOKE_REQUEST_ROLE_RELATION.json', 'DERIVE_CAPTURE_CONTROLS.py', 'COMPLETE_CAPTURE_RELATION.json', 'basis/ENTRY.py'):
        path = BASE / name
        publications.append({'path': 'tools/current_runtime/current38b5_mov32_release_v1/' + name,
                             'local_path': str(path), **pin(read(path, watched))})
    outer = BASE / 'RUN_NATIVE_API_ONCE.py'
    publications.append({'path': 'tools/current_runtime/current38b5_mov32_release_v1/RUN_NATIVE_API_ONCE.py',
                         'local_path': str(outer), **pin(read(outer, watched))})
    for local, target in [('PREPARE_COMPACT_RUNTIME.py', 'PREPARE_COMPACT_RUNTIME.py'), ('RUN_COMPACT_NATIVE65_ONCE.py', 'RUN_COMPACT_NATIVE65_ONCE.py'), ('COMPLETE_COMPILER_BINDING_INVERSE.json', 'COMPLETE_COMPILER_BINDING_INVERSE.json'), ('PREPARATION_REPORT.json', 'PREPARATION_REPORT.json'), ('package/PROFILE.json', 'package/PROFILE.json'), ('native38b5a8b2-mov32-local-v1/REPORT.json', 'native65/REPORT.json'), ('native38b5a8b2-mov32-local-v1/cold/build.json', 'native65/build.json')]:
        path = BASE / local
        raw = read(path, watched)
        raw.decode('utf-8')
        publications.append({'path': 'tools/current_runtime/current38b5_mov32_build_v1/' + target, 'local_path': str(path), **pin(raw)})
    attrs = ('st_dev', 'st_ino', 'st_mode', 'st_nlink', 'st_size', 'st_mtime_ns', 'st_ctime_ns')
    for path, physical, expected in watched:
        before = path.stat()
        assert tuple(getattr(before, key) for key in attrs) == physical
        assert pin(path.read_bytes()) == expected
        assert tuple(getattr(path.stat(), key) for key in attrs) == physical
    report.update(all_complete_original_inputs_unchanged=True,
                  CPU_seconds=time.process_time() - cpu, wall_seconds=time.monotonic() - wall,
                  limits={'CPU_seconds': 30, 'wall_seconds': 60, 'AS_bytes': 512 << 20})
    report_path, report_pin = put('CAPTURE_REPORT.json', report)
    for path, identity in ((carrier_path, carrier_pin), (report_path, report_pin)):
        publications.append({'path': 'reports/current38b5-mov32-release-install-v1/' + path.name,
                             'local_path': str(path), **identity})
    put('PUBLICATION_ROWS.json', {'schema': 'heptatorch.release.publication-rows.v1',
                                'files': publications, 'file_count': len(publications),
                                'payload_bytes': sum(row['bytes'] for row in publications)})
    print(json.dumps(report, sort_keys=True), flush=True)
    signal.alarm(0)


if __name__ == '__main__':
    main()
