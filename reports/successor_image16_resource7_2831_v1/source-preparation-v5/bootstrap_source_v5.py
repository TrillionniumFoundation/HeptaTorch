#!/usr/bin/env python3
"""Restore a new exact seed and run source-only original7 preparation once."""
from pathlib import Path
import hashlib
import io
import json
import shutil
import stat
import sys
import tarfile
import types

ROOT = Path('/tmp/heptatorch-resource7-image16-c10d-v1')
TARGET = ROOT / 'source-v5'
ARCHIVE_SHA = '95666ab7c5bf748ca6d0585dcdd48bc78c3ab5947cca68a3990ebec7a90283bf'
OLD_MANIFEST_SHA = '042591d474b05249deb64c309d4ccfc0125663a77eb64642b40c04394a43b0d2'
DELTA_SHA = '7061a687b98e4528cf90647891994ed7db5fe28f0afacfdc56b9ab426b78ba20'
NEW_MANIFEST_SHA = '0bdd91ca90668bdba36efc70be59412654454af2a404db59010826e430b9c9ea'
ADMISSION = Path('/data/heptatorch-original35-root-c10d/image16-admission-desktop-v2/admitted/admission.json')
ADMISSION_SHA = '681aa0ddfff8bc73282a11eba47bed84347975697e0bc07239d39a9455bf84ab'
CHUNKS = [
    ('chunk-0.bin', 360000, '8ab85583f3e8b9b4351f27fe682e1dff0fbed88fc913798621108d8ea63253d0'),
    ('chunk-1-direct.bin', 360000, '7c2c6f14ce2dfcbcf9ed1352b987cfb14a4a932306effbc2a093a02fd6b5626c'),
    ('chunk-2.bin', 360000, '0e3685c682c243c3425ee60d94ce663a4bcb348684a984c7422296c0720b1162'),
    ('chunk-3.bin', 360000, 'f73ba4b3ac05ce779fc52d8cfd078e8f99c6ebe1656cb5c82548330841cea0e5'),
    ('chunk-4.bin', 38520, 'e28ef058d8f53e4066d1f134d2a2be2acdae0cac99cee04cc553ed7f5905d97c'),
]


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path, expected=None):
    before = path.lstat()
    assert stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink()
    raw = path.read_bytes()
    after = path.lstat()
    fields = ('st_dev', 'st_ino', 'st_mode', 'st_nlink', 'st_uid', 'st_gid', 'st_size', 'st_mtime_ns', 'st_ctime_ns')
    assert all(getattr(before, field) == getattr(after, field) for field in fields)
    assert expected is None or digest(raw) == expected
    return raw


def write(path, raw, mode=0o644):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(raw)
    path.chmod(mode)


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def members(raw):
    result = {}
    with tarfile.open(fileobj=io.BytesIO(raw), mode='r:xz') as archive:
        for item in archive:
            relative = Path(item.name)
            assert item.isfile() and not relative.is_absolute() and '..' not in relative.parts
            assert relative.as_posix() == item.name and item.name not in result
            payload = archive.extractfile(item).read()
            assert len(payload) == item.size
            result[item.name] = (payload, item.mode)
    return result


def main():
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    assert sys.version_info[:2] == (3, 12) and sys.implementation.name == 'cpython'
    assert ROOT.resolve(strict=True) == ROOT and ROOT.stat().st_dev != Path('/data').stat().st_dev
    free_before = shutil.disk_usage(ROOT).free
    assert free_before >= 22 * (1 << 30), 'original 20 GiB floor plus 2 GiB preparation reserve'
    assert not TARGET.exists(), 'new v2 source-only task never overwrites a prior attempt'
    fence = json.loads(read(ROOT / 'incoming/source-v2-fence.json', 'f944ff9dfeeeb32e96ce5a568e699ce70a6e18be9e281ecdaf4a57bf5c5b916e'))
    assert fence['state'] == 'retired_unobserved' and fence['future_original_launch_fenced'] is True
    assert fence['retirement_publication_confirmed'] is True and fence['historical_execution_outcome'] == 'unknown'
    assert fence['job_id'] == '1a28430b21c-774e-21b0'
    assert fence['request_digest'] == 'd7402d7d243a2b0a48ae9520580875f525d8ed8e87f69538c0d2d43c6ce9461a'
    chunks = []
    for name, size, expected in CHUNKS:
        raw = read(ROOT / 'incoming' / name, expected)
        assert len(raw) == size
        chunks.append(raw)
    archive = b''.join(chunks)
    assert len(archive) == 1478520 and digest(archive) == ARCHIVE_SHA
    base = members(archive)
    old_manifest_bytes = base.pop('seed-manifest.json')[0]
    assert digest(old_manifest_bytes) == OLD_MANIFEST_SHA
    old = json.loads(old_manifest_bytes)
    assert len(old['files']) == 547 and set(base) == {'repository/' + p for p in old['files']}
    for relative, row in old['files'].items():
        payload, mode = base['repository/' + relative]
        assert (len(payload), digest(payload), mode) == (row['bytes'], row['sha256'], row['mode'])
    delta_bytes = read(ROOT / 'incoming' / 'seed-v5-delta.tar.xz', DELTA_SHA)
    delta = members(delta_bytes)
    manifest_bytes = delta.pop('seed-manifest.json')[0]
    patch_bytes = delta.pop('delta-manifest.json')[0]
    assert digest(manifest_bytes) == NEW_MANIFEST_SHA
    manifest, patch = json.loads(manifest_bytes), json.loads(patch_bytes)
    assert patch['old_archive_sha256'] == ARCHIVE_SHA and patch['old_manifest_sha256'] == OLD_MANIFEST_SHA
    assert patch['new_manifest_sha256'] == NEW_MANIFEST_SHA
    assert patch['old_members'] == 547 and patch['new_members'] == 550
    assert set(delta) == {'repository/' + p for p in patch['files']}
    for relative, change in patch['files'].items():
        assert old['files'].get(relative) == change['before']
        payload, mode = delta['repository/' + relative]
        assert (len(payload), digest(payload), mode) == (change['after']['bytes'], change['after']['sha256'], change['after']['mode'])
        assert manifest['files'][relative] == change['after']
        base['repository/' + relative] = (payload, mode)
    assert len(manifest['files']) == 550 and set(base) == {'repository/' + p for p in manifest['files']}
    admission_raw = read(ADMISSION, ADMISSION_SHA)
    TARGET.mkdir()
    for relative, (payload, mode) in sorted(base.items()):
        row = manifest['files'][Path(relative).relative_to('repository').as_posix()]
        assert (len(payload), digest(payload), mode) == (row['bytes'], row['sha256'], row['mode'])
        write(TARGET / relative, payload, mode)
    write(TARGET / 'seed-manifest.json', manifest_bytes)
    write(TARGET / 'seed-delta-manifest.json', patch_bytes)
    repository = TARGET / 'repository'
    assert {p.relative_to(repository).as_posix() for p in repository.rglob('*') if p.is_file()} == set(manifest['files'])
    for relative, row in manifest['files'].items():
        path = repository / relative
        raw = read(path, row['sha256'])
        assert len(raw) == row['bytes'] and stat.S_IMODE(path.stat().st_mode) == row['mode']
    write(TARGET / 'seed-complete-readback.json', encode(dict(
        schema='heptatorch.original7.fixed-source-v2-restoration.v1',
        status='PASS_COMPLETE_FIXED550_SEED_RESTORATION_ONLY', files=550,
        bytes=sum(row['bytes'] for row in manifest['files'].values()),
        source_archive_sha256=ARCHIVE_SHA, source_delta_sha256=DELTA_SHA,
        source_manifest_sha256=NEW_MANIFEST_SHA, free_bytes_before=free_before,
        native_execution_performed=False, old_unknown_source_job='1a284210876-774e-2145',
        old_unknown_job_restarted=False, separately_fenced_source_job=fence,
        recovery_directory='source-v5', admission_sha256=digest(admission_raw))))
    supervisor_path = repository / 'tests/current_runtime_process.py'
    supervisor = types.ModuleType('resource7_original_source_supervisor')
    supervisor.__file__ = str(supervisor_path)
    sys.modules[supervisor.__name__] = supervisor
    exec(compile(read(supervisor_path, manifest['files']['tests/current_runtime_process.py']['sha256']),
                 str(supervisor_path), 'exec', dont_inherit=True), supervisor.__dict__)
    process_dir = TARGET / 'prepare-process'
    process_dir.mkdir()
    command = [sys.executable, '-I', '-S', '-B', str(repository / 'tools/current_runtime/successor_image16_v1/prepare_resource7.py'),
               '--admission', str(ADMISSION), '--expected-admission-sha256', ADMISSION_SHA,
               '--seed-manifest', str(TARGET / 'seed-manifest.json'),
               '--expected-seed-manifest-sha256', NEW_MANIFEST_SHA,
               '--output', str(ROOT / 'prepared-v5')]
    receipt = supervisor.execute(command, process_dir, 1800, cwd=repository)
    assert receipt['started'] and receipt['exit_code'] == 0 and receipt['stdout_EOF'] and receipt['stderr_EOF']
    assert receipt['stderr_bytes'] == 0 and not receipt.get('timed_out') and not receipt['forced_cleanup']
    assert not receipt['running_descendants_after_cleanup'] and not receipt['cleanup_errors']
    print(json.dumps(dict(status='PASS_SOURCE_V5_PREPARATION_ONLY', repository=str(repository),
                         prepared=str(ROOT / 'prepared-v5'), native_execution_performed=False,
                         source_manifest_sha256=NEW_MANIFEST_SHA), sort_keys=True))


if __name__ == '__main__':
    main()
