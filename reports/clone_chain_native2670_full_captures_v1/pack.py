#!/usr/bin/env python3
"""Package complete actual2670 native168 and collector controls, then independently restore all raw captures."""
import argparse
import base64
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import stat
import subprocess
import sys
import tarfile
import time

HERE = Path(__file__).resolve().parent
NATIVE = Path('/data/heptatorch-26f138-clone-chain2670-native-v1')
CONTROL = Path('/data/heptatorch-26f138-clone2670-collector-controls-v1')
FAILED = Path('/data/heptatorch-26f138-clone-chain2667-failed-readback-v1')
PROBE = Path('/data/heptatorch-26f138-clone2670-collector-probe-v1')
QUEUE = Path('/data/heptatorch-26f138-clone2670-collector-queue-probe-v1')


def need(value, rule):
    if not value:
        raise ValueError(rule)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def whole(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), 'complete ordinary original')
    raw = path.read_bytes()
    after = path.lstat()
    fields = ('st_dev', 'st_ino', 'st_mode', 'st_size', 'st_mtime_ns', 'st_ctime_ns')
    need(all(getattr(before, key) == getattr(after, key) for key in fields) and len(raw) == before.st_size,
         'stable full original read')
    return raw


def inventory(root):
    result = {}
    for path in sorted(root.rglob('*')):
        need(not path.is_symlink(), 'no original capture symlinks')
        if path.is_file():
            result[path.relative_to(root).as_posix()] = pin(whole(path))
        else:
            need(path.is_dir(), 'only ordinary original capture entries')
    return result


def save(path, value):
    with path.open('x') as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2) + '\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'isolated complete original-byte archive producer')
    output = args.output
    output.mkdir(parents=True, exist_ok=False)
    roles = dict(native168=str(NATIVE / 'chain168-v1/report.json'),
                 guard_native8=str(CONTROL / 'native8-v1/report.json'),
                 guard_pure8=str(CONTROL / 'pure8-v1/report.json'),
                 failed2667_pure168=str(FAILED / 'pure168-v1/report.json'),
                 scan_probe=str(PROBE / 'report.json'), queue_probe=str(QUEUE / 'report.json'))
    documents = {key: json.loads(whole(path)) for key, path in roles.items()}
    native, guard = documents['native168'], documents['guard_native8']
    need(native['status'] == 'PASS_COMPLETE_NATIVE_CLONE_CHAIN_DIFFERENTIAL'
         and native['counts']['full_agreements'] == 168 and native['failures'] == [],
         'all actual2670 native168 original comparisons completed')
    need(guard['status'] == 'PASS_ACTUAL2670_COLLECTOR_CORRUPTION_AND_RECOVERY'
         and guard['actual_error9_controls'] == 8 and guard['failures'] == [],
         'all eight real native corruption controls completed')
    roots = [NATIVE, CONTROL, FAILED, PROBE, QUEUE, HERE]
    trees = {str(root): inventory(root) for root in roots}
    originals = {str(Path(root) / relative): value
                 for root, rows in trees.items() for relative, value in rows.items()}
    for role in ('native168', 'guard_native8', 'failed2667_pure168'):
        for path, expected in documents[role]['sources'].items():
            need(pin(whole(path)) == expected, 'every full immutable native or failed-replay producer')
            originals[path] = expected
    for role, subdirectory in (('native168', NATIVE / 'chain168-v1'), ('guard_native8', CONTROL / 'native8-v1')):
        for index, session in enumerate(documents[role]['sessions']):
            need(session['directory'] == 'case-%04d' % index and session['exit_code'] == 0
                 and session['stdout_EOF'] and session['stderr_EOF'], 'every whole native child terminal')
            need((subdirectory / session['directory'] / 'owner-cas/blocks').is_dir()
                 and (subdirectory / session['directory'] / 'owner-cas/owners').is_dir(),
                 'every native session includes complete original raw Owner CAS')
    collection = dict(schema='heptatorch.native2670-and-collector.full-original-census.v1',
        status='COMPLETE_NATIVE2670_AND_COLLECTOR_ORIGINALS_CENSUS', trees=trees,
        complete_originals=originals, complete_original_files=len(originals),
        complete_original_bytes=sum(value['bytes'] for value in originals.values()), roles=roles,
        native168_counts=native['counts'], actual_collector_error9_controls=8,
        raw_native_owner_cas_archived=True, complete_native_capture_trees_archived=True,
        old2667_failures_reproduced_and_preserved=152, queue_probe_error7_not_guard_coverage=True,
        original_official_wheel_bytes_archived=False, native_executed=False, actual_torch_executed=False,
        pure168_and_fullcorpus_negative_qualification_pending=True, legacy217_220_qualification_pending=True,
        runtime_numerical_qualified=False, full_pytorch_rewrite_complete=False)
    save(output / 'collection-original.json', collection)
    roles['collection'] = str(output / 'collection-original.json')
    originals[roles['collection']] = pin(whole(roles['collection']))
    rows = [dict(original_path=path, member='originals/%06d.bin' % index, **expected)
            for index, (path, expected) in enumerate(sorted(originals.items()))]
    manifest = (json.dumps(rows, sort_keys=True, indent=2) + '\n').encode()
    archive_path = output / 'complete-originals.tar.xz'
    with tarfile.open(archive_path, 'x:xz', preset=6) as archive:
        info = tarfile.TarInfo('manifest.json')
        info.size, info.mode, info.mtime = len(manifest), 0o644, 0
        archive.addfile(info, io.BytesIO(manifest))
        for row in rows:
            raw = whole(row['original_path'])
            need(pin(raw) == {key: row[key] for key in ('bytes', 'sha256')}, 'every complete original remains exact')
            info = tarfile.TarInfo(row['member'])
            info.size, info.mode, info.mtime = len(raw), 0o644, 0
            archive.addfile(info, io.BytesIO(raw))
    compressed = whole(archive_path)
    encoded = base64.b64encode(compressed)
    parts = []
    for offset in range(0, len(encoded), 786432):
        raw = encoded[offset:offset + 786432]
        name = 'complete-originals.tar.xz.base64-part%03d' % len(parts)
        (output / name).write_bytes(raw)
        parts.append(dict(name=name, **pin(raw)))
    index = dict(schema='heptatorch.native2670-and-collector.full-originals.archive.v1',
        archive=pin(compressed), manifest=pin(manifest), parts=parts, originals=rows, roles=roles,
        complete_original_files=len(rows), complete_original_bytes=sum(row['bytes'] for row in rows),
        raw_native_owner_cas_archived=True, original_failed_outcomes_preserved=True,
        official_wheel_raw_bytes_archived=False, runtime_numerical_qualified=False,
        full_pytorch_rewrite_complete=False)
    save(output / 'archive-index.json', index)
    argv = [sys.executable, '-I', '-S', '-B', str(HERE / 'restore.py'),
            '--package', str(output), '--output', str(output / 'full-restoration')]
    started = time.monotonic()
    child = subprocess.run(argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    (output / 'reader-stdout.bin').write_bytes(child.stdout)
    (output / 'reader-stderr.bin').write_bytes(child.stderr)
    save(output / 'reader-process.json', dict(argv=argv, exit_code=child.returncode,
         stdout_EOF=True, stderr_EOF=True, stdout=pin(child.stdout), stderr=pin(child.stderr),
         elapsed_seconds=time.monotonic() - started))
    need(child.returncode == 0 and not child.stderr, 'entire independent restoration terminal exit0')
    restoration = json.loads(whole(output / 'full-restoration/report.json'))
    for path, restored in restoration['originals'].items():
        need(whole(path) == whole(restored['path']), 'every independently restored byte equals its current original')
    need(all(inventory(Path(root)) == expected for root, expected in trees.items()),
         'every complete source and capture tree remains unchanged after archive restoration')
    (output / 'archive-readback-original.json').write_bytes(whole(output / 'full-restoration/report.json'))
    for path in sorted(HERE.iterdir()):
        if path.is_file():
            (output / path.name).write_bytes(whole(path))
    publication = []
    destination = 'reports/clone_chain_native2670_full_captures_v1/'
    for path in sorted(output.iterdir()):
        if path.is_file() and path.name != 'complete-originals.tar.xz':
            publication.append(dict(local_path=str(path), path=destination + path.name, **pin(whole(path))))
    for path in sorted((CONTROL / 'source').iterdir()):
        if path.is_file():
            publication.append(dict(local_path=str(path), path='tests/clone2670_collector_corruption_v1/' + path.name, **pin(whole(path))))
    config = dict(output=str(output / 'git-publication'), files=publication)
    save(output / 'upload-plan.json', config)
    print(json.dumps(dict(stage='all-originals-restored-and-compared', files=len(rows),
                         original_bytes=index['complete_original_bytes'], archive_bytes=len(compressed),
                         parts=len(parts), publication_files=len(publication), raw_native_owner_cas_archived=True),
                     sort_keys=True), flush=True)
    spec = importlib.util.spec_from_file_location('complete_original_immutable_upload', HERE / 'upload.py')
    uploader = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(uploader)
    uploader.upload(config)


if __name__ == '__main__':
    main()
