#!/usr/bin/env python3
"""Package all current mixed40 native/pure captures and all three complete original failed predecessor populations."""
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
NATIVE = Path('/data/heptatorch-26f138-clone-view-release2696-native-v1')
PURE = Path('/data/heptatorch-26f138-clone2696-mixed40-pure-v1')
ACTUAL = Path('/data/heptatorch-26f138-clone-view-clone40-reference-v1')
DIAGNOSTIC = Path('/data/heptatorch-26f138-clone-view-release2696-diagnostic-v1')
OLD = {
 '2670': (Path('/data/heptatorch-26f138-clone-view-clone40-native2670-v1'), Path('/data/heptatorch-26f138-clone-view-clone40-failed2670-readback-v1')),
 '2691': (Path('/data/heptatorch-26f138-clone-view-mix2691-native-v1'), Path('/data/heptatorch-26f138-clone-view-mix40-failed2691-readback-v1')),
 '2692': (Path('/data/heptatorch-26f138-clone-view-base2692-native-v2'), Path('/data/heptatorch-26f138-clone-view-base40-failed2692-readback-v2')),
}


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
    roles = dict(native40=str(NATIVE / 'mixed40-v1/report.json'),
                 pure40=str(PURE / 'mixed40-pure-v1/report.json'),
                 actual40=str(ACTUAL / 'actual-private-v1/report.json'),
                 diagnostic8=str(DIAGNOSTIC / 'diagnostic8-v1/report.json'))
    for image, (native, pure) in OLD.items():
        roles['failed_native' + image] = str(native / 'mixed40-v1/report.json')
        roles['failed_pure' + image] = str(pure / 'pure40-v1/report.json')
    documents = {key: json.loads(whole(path)) for key, path in roles.items()}
    native, pure = documents['native40'], documents['pure40']
    need(native['status'] == 'PASS_COMPLETE_NATIVE_CLONE_CHAIN_DIFFERENTIAL'
         and native['image'] == 'clonerelease2696' and native['kind'] == 'mixed40'
         and native['counts']['full_agreements'] == 40 and native['failures'] == []
         and native['build'] == native['post_execution_build'], 'complete actual fixed2696 mixed40 native gate')
    need(pure['status'] == 'PASS_COMPLETE_CLONE_CHAIN_RAW_READBACK'
         and pure['counts'] == native['counts'] and pure['build'] == native['build']
         and pure['post_execution_build'] == pure['build'] and pure['native_executed'] is False
         and pure['actual_torch_executed'] is False, 'entire native40 pure reconstruction completed on exact same image')
    for image in OLD:
        failed, readback = documents['failed_native' + image], documents['failed_pure' + image]
        need(failed['status'] == 'OPEN_COMPLETE_NATIVE_CLONE_CHAIN_DIFFERENTIAL'
             and failed['counts']['cases_attempted'] == failed['counts']['capture_failures'] == 40,
             'all three actual failed predecessor populations remain original failures')
        need(readback['status'] == 'COMPLETE_ORIGINAL_FAILED_NATIVE_EVIDENCE_REPRODUCED'
             and readback['counts'] == failed['counts'], 'every complete failed original population independently reproduced')
    roots = [NATIVE, PURE, ACTUAL, DIAGNOSTIC, HERE]
    roots += [root for pair in OLD.values() for root in pair]
    roots += [Path('/data/heptatorch-26f138-clone-view-base40-failed2692-readback-v1')]
    trees = {str(root): inventory(root) for root in roots}
    originals = {str(Path(root) / relative): value
                 for root, rows in trees.items() for relative, value in rows.items()}
    for document in documents.values():
        for field in ('sources', 'reader_sources', 'inputs'):
            for path, expected in document.get(field, {}).items():
                need(pin(whole(path)) == expected, 'each whole original producer and independent reference input')
                need(path not in originals or originals[path] == expected, 'same original file has one fixed identity')
                originals[path] = expected
    for role in ('native40', 'failed_native2670', 'failed_native2691', 'failed_native2692'):
        document = documents[role]
        directory = Path(roles[role]).parent
        for index, session in enumerate(document['sessions']):
            need(session['directory'] == 'case-%04d' % index and session['exit_code'] == 0
                 and session['stdout_EOF'] and session['stderr_EOF'], 'every entire actual child terminal')
            need((directory / session['directory'] / 'owner-cas/blocks').is_dir()
                 and (directory / session['directory'] / 'owner-cas/owners').is_dir(),
                 'every actual child includes original complete raw Owner CAS')
    collection = dict(schema='heptatorch.clone2696.mixed40-complete-original-census.v1',
        status='COMPLETE_NATIVE40_PURE40_AND_THREE_FAILED_PREDECESSOR_CENSUS', trees=trees,
        complete_originals=originals, complete_original_files=len(originals),
        complete_original_bytes=sum(value['bytes'] for value in originals.values()), roles=roles,
        native40_counts=native['counts'], pure40_complete=True,
        original_failed_predecessor_cases=120, original_failed_predecessors=['2670','2691','2692'],
        every_complete_native_capture_tree_included=True, raw_native_owner_cas_archived=True,
        native_executed=False, actual_torch_executed=False, official_wheel_raw_bytes_archived=False,
        every_other_historical_diagnostic_archived_here=False,
        full_pytorch_rewrite_complete=False)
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
    index = dict(schema='heptatorch.clone2696.mixed40-complete-originals.archive.v1',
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
    destination = 'reports/clone_view_release2696_mixed40_complete_captures_v1/'
    for path in sorted(output.iterdir()):
        if path.is_file() and path.name != 'complete-originals.tar.xz':
            publication.append(dict(local_path=str(path), path=destination + path.name, **pin(whole(path))))
    config = dict(output=str(output / 'git-publication'), files=publication)
    save(output / 'upload-plan.json', config)
    print(json.dumps(dict(stage='all-originals-restored-and-compared', files=len(rows),
                         original_bytes=index['complete_original_bytes'], archive_bytes=len(compressed),
                         parts=len(parts), publication_files=len(publication), raw_native_owner_cas_archived=True),
                     sort_keys=True), flush=True)
    print(json.dumps(dict(status='PASS_ALL_MIXED40_ORIGINALS_PREPARED_FOR_IMMUTABLE_PUBLICATION', upload_plan=str(output / 'upload-plan.json')), sort_keys=True), flush=True)



if __name__ == '__main__':
    main()
