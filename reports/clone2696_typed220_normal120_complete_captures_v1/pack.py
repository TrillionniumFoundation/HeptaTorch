#!/usr/bin/env python3
"""Archive every original byte of one fully completed fixed2696 native/pure gate."""
import argparse
import base64
import hashlib
import io
import json
from pathlib import Path
import stat
import subprocess
import sys
import tarfile
import time

HERE = Path(__file__).resolve().parent


def need(value, rule):
    if not value:
        raise ValueError(rule)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def whole(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), 'ordinary complete original')
    raw = path.read_bytes()
    after = path.lstat()
    fields = ('st_dev', 'st_ino', 'st_mode', 'st_size', 'st_mtime_ns', 'st_ctime_ns')
    need(len(raw) == before.st_size and all(getattr(before, k) == getattr(after, k) for k in fields),
         'whole unchanged original read')
    return raw


def inventory(root):
    need(root.is_dir() and not root.is_symlink(), 'entire original directory')
    result = {}
    for path in sorted(root.rglob('*')):
        need(not path.is_symlink(), 'no original capture symlink')
        if path.is_file():
            result[path.relative_to(root).as_posix()] = pin(whole(path))
        else:
            need(path.is_dir(), 'only original regular files and directories')
    return result


def save(path, value):
    with path.open('x') as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2) + '\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--config', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'isolated complete original archive producer')
    config_raw = whole(args.config)
    config = json.loads(config_raw)
    output = args.output
    output.mkdir(parents=True, exist_ok=False)
    roles = dict(config['roles'])
    documents = {key: json.loads(whole(path)) for key, path in roles.items()}
    native, pure = documents['native'], documents['pure']
    need(native['status'] == 'PASS_COMPLETE_FIXED2696_TYPED220_NORMAL120_NATIVE'
         and native['normal_cases_attempted'] == native['normal_cases_completed'] == len(native['children']) == 120
         and not native['failures'] and native['build'] == native['post_execution_build'],
         'all original120 normal typed220 native cases completed')
    need(pure['status'] == 'PASS_COMPLETE_FIXED2696_TYPED220_NORMAL120_RAW_REPLAY'
         and pure['children'] == 120 and pure['actual_counts'] == native['actual_counts'] == native['expected_counts']
         and pure['build'] == pure['post_execution_build'] == native['build']
         and pure['native_executed'] is False and pure['actual_torch_executed'] is False,
         'every complete original normal120 native frame and Owner replayed')
    need(native['original_controls_executed'] is False and pure['original_controls_executed'] is False
         and native['original_refused_cases_not_executed'] == pure['original_refused_cases_not_executed'] == 16,
         'normal120 scope never relabels the original16 unexecuted controls')
    roots = [Path(value) for value in config['roots']] + [HERE]
    trees = {str(root): inventory(root) for root in roots}
    originals = {str(Path(root) / relative): value
                 for root, rows in trees.items() for relative, value in rows.items()}
    for document in documents.values():
        for field in ('sources', 'reader_sources', 'inputs', 'adapter_sources', 'coordinator_files'):
            for path, expected in document.get(field, {}).items():
                need(pin(whole(path)) == expected, 'every original producer and reference input complete')
                need(path not in originals or originals[path] == expected, 'one original file has one identity')
                originals[path] = expected
    actual = documents['actual']
    actual_root = Path(roles['actual']).parent
    installation = json.loads(whole(actual_root / 'processes/installation-before/runner.json'))
    argv = installation['argv']
    copied_path = argv[argv.index('--copied-manifest') + 1]
    need(pin(whole(copied_path)) == actual['copied_manifest'], 'whole original copied-installation manifest')
    originals[copied_path] = actual['copied_manifest']
    for relative, expected in native['files'].items():
        path = str(Path(roles['native']).parent / relative)
        need(path in originals and originals[path] == {key: expected[key] for key in ('bytes', 'sha256')},
             'every original native transport, raw Owner and exact reference file is included')
    originals[str(args.config)] = pin(config_raw)
    for number, child in enumerate(native['children']):
        need(child['path'] == 'case-%06d' % number and child['geometry_index'] == number
             and child['exit_code'] == 0 and child['native_sha256'] == native['native_sha256'],
             'all120 original child process terminals bind the fixed exact2696 image')
        folder = Path(roles['native']).parent / child['path']
        need((folder / 'owners').is_dir() and (folder / 'owner-objects.json').is_file(),
             'each complete child contains every original raw Owner object')
    collection = dict(schema='heptatorch.clone2696.typed220normal120-complete-original-census.v1',
        status='COMPLETE_FIXED2696_NATIVE_PURE_AND_REFERENCE_ORIGINAL_CENSUS', config=config,
        trees=trees, complete_originals=originals, complete_original_files=len(originals),
        complete_original_bytes=sum(row['bytes'] for row in originals.values()), roles=roles,
        current_native_cases=len(native['children']), current_pure_complete=True,
        all_current_native_raw_cas_included=True, native_executed=False, actual_torch_executed=False,
        official_wheel_bytes_archived=False, old_failure_archive_map=config['old_failure_archive_map'],
        full_pytorch_rewrite_complete=False)
    save(output / 'collection-original.json', collection)
    roles['collection'] = str(output / 'collection-original.json')
    originals[roles['collection']] = pin(whole(roles['collection']))
    rows = [dict(original_path=path, member='originals/%06d.bin' % number, **expected)
            for number, (path, expected) in enumerate(sorted(originals.items()))]
    manifest = (json.dumps(rows, sort_keys=True, indent=2) + '\n').encode()
    archive_path = output / 'complete-originals.tar.xz'
    with tarfile.open(archive_path, 'x:xz', preset=6) as archive:
        info = tarfile.TarInfo('manifest.json')
        info.size, info.mode, info.mtime = len(manifest), 0o644, 0
        archive.addfile(info, io.BytesIO(manifest))
        for row in rows:
            raw = whole(row['original_path'])
            need(pin(raw) == {key: row[key] for key in ('bytes', 'sha256')}, 'complete original unchanged')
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
    index = dict(schema='heptatorch.clone2696.typed220normal120-complete-originals.archive.v1',
        archive=pin(compressed), manifest=pin(manifest), parts=parts, originals=rows, roles=roles,
        complete_original_files=len(rows), complete_original_bytes=sum(row['bytes'] for row in rows),
        all_current_native_raw_cas_included=True, official_wheel_bytes_archived=False,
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
    need(child.returncode == 0 and not child.stderr, 'complete independent archive restoration succeeds')
    restoration = json.loads(whole(output / 'full-restoration/report.json'))
    for path, restored in restoration['originals'].items():
        need(whole(path) == whole(restored['path']), 'every restored byte equals its full original')
    need(all(inventory(Path(root)) == expected for root, expected in trees.items()),
         'whole original directory populations unchanged after independent restoration')
    (output / 'archive-readback-original.json').write_bytes(whole(output / 'full-restoration/report.json'))
    for path in sorted(HERE.iterdir()):
        if path.is_file():
            (output / path.name).write_bytes(whole(path))
    publication = [dict(local_path=str(path), path=config['destination'] + path.name, **pin(whole(path)))
                   for path in sorted(output.iterdir())
                   if path.is_file() and path.name != 'complete-originals.tar.xz']
    save(output / 'upload-plan.json', dict(output=str(output / 'git-publication'), files=publication))
    print(json.dumps(dict(status='PASS_COMPLETE_FIXED2696_NATIVE_PURE_ARCHIVE_PREPARED',
        kind=config['kind'], cases=config['cases'], files=len(rows),
        original_bytes=index['complete_original_bytes'], archive_bytes=len(compressed), parts=len(parts),
        publication_files=len(publication), upload_plan=str(output / 'upload-plan.json')), sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
