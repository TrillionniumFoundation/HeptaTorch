#!/usr/bin/env python3
"""Package every actual168 and original failed2667 capture byte, then independently restore it."""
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
REFERENCE = Path('/data/heptatorch-26f138-clone-chain168-reference-v1')
V1 = Path('/data/heptatorch-26f138-clone-chain2667-native-v1')
V2 = Path('/data/heptatorch-26f138-clone-chain2667-native-v2')
PURE = Path('/data/heptatorch-26f138-clone-chain2667-pure-v1')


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
    roles = dict(reference168=str(REFERENCE / 'actual-private-v1/report.json'),
                 failed_native168=str(V2 / 'chain168-v1/report.json'),
                 probe_native_v1_failed=str(V1 / 'probe2-v1/report.json'),
                 probe_native_v2=str(V2 / 'probe2-v1/report.json'),
                 probe_pure_v2=str(PURE / 'probe2-pure-v1/report.json'))
    documents = {key: json.loads(whole(path)) for key, path in roles.items()}
    reference, failed = documents['reference168'], documents['failed_native168']
    need(reference['status'] == 'PASS_COMPLETE_PRIVATE_ACTUAL_CLONE_CHAIN_GATE'
         and reference['actual_reference']['counts']['cases'] == 168
         and reference['actual_reference']['counts']['backward_success'] == 672,
         'complete actual168 reference exists before packaging')
    need(failed['status'] == 'OPEN_COMPLETE_NATIVE_CLONE_CHAIN_DIFFERENTIAL'
         and failed['counts']['cases_attempted'] == 168 and failed['counts']['cases_completed'] == 16
         and failed['counts']['capture_failures'] == len(failed['failures']) == 152
         and not failed['runtime_numerical_qualified'], 'the original failed population remains failed')
    roots = [REFERENCE / 'source', REFERENCE / 'actual-private-v1',
             V1 / 'source', V1 / 'probe2-v1', V2 / 'source', V2 / 'probe2-v1', V2 / 'chain168-v1',
             PURE / 'source', PURE / 'probe2-pure-v1', HERE]
    trees = {str(root): inventory(root) for root in roots}
    originals = {str(Path(root) / relative): value
                 for root, rows in trees.items() for relative, value in rows.items()}
    for path, expected in reference['inputs'].items():
        need(pin(whole(path)) == expected, 'whole original actual-reference source and custody input')
        originals[path] = expected
    for role in ('failed_native168', 'probe_native_v1_failed', 'probe_native_v2'):
        for path, expected in documents[role]['sources'].items():
            need(pin(whole(path)) == expected, 'entire unchanged original native producer')
            originals[path] = expected
    for role in ('failed_native168', 'probe_native_v1_failed', 'probe_native_v2'):
        root = Path(roles[role]).parent
        doc = documents[role]
        need(len(doc['sessions']) == doc['counts']['cases_attempted'], 'every original attempted native child')
        for index, session in enumerate(doc['sessions']):
            need(session['directory'] == 'case-%04d' % index and session['exit_code'] == 0
                 and session['stdout_EOF'] and session['stderr_EOF'], 'original child terminal and ordered identity')
            need((root / session['directory'] / 'owner-cas/blocks').is_dir()
                 and (root / session['directory'] / 'owner-cas/owners').is_dir(), 'every child retains its full raw CAS')
    collection = dict(schema='heptatorch.clone-reference-failed2667.full-original-census.v1',
        status='COMPLETE_ORIGINAL_REFERENCE_AND_FAILED2667_CAPTURE_CENSUS', trees=trees,
        complete_originals=originals, complete_original_files=len(originals),
        complete_original_bytes=sum(value['bytes'] for value in originals.values()),
        roles=roles, actual_reference_cases=168, original_failed_native_counts=failed['counts'],
        raw_native_owner_cas_archived=True, complete_native_capture_trees_archived=True,
        original_failures_preserved=True, original_official_wheel_bytes_archived=False,
        original_private_installation_inventory_archived=True, native_executed=False,
        actual_torch_executed=False, runtime_numerical_qualified=False, full_pytorch_rewrite_complete=False)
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
    index = dict(schema='heptatorch.clone-reference-and-failed2667.full-originals.archive.v1',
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
    destination = 'reports/clone_chain_actual168_failed2667_v1/'
    for path in sorted(output.iterdir()):
        if path.is_file() and path.name != 'complete-originals.tar.xz':
            publication.append(dict(local_path=str(path), path=destination + path.name, **pin(whole(path))))
    for relative, expected in trees[str(REFERENCE / 'source')].items():
        path = REFERENCE / 'source' / relative
        publication.append(dict(local_path=str(path), path=relative, **expected))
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
