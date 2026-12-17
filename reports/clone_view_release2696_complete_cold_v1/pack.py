#!/usr/bin/env python3
"""Package every exact2696 paired cold product and full original source; restore every byte independently."""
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
ROOT = Path('/data/heptatorch-26f138-clone-view-release2696-candidate01')
NATIVE = Path('/data/heptatorch-26f138-clone-view-release2696-native-v1')
SOURCE_SHA = '2d4c1bc3e5625eceef39f07e37349c5d2cb8ecc1934be05de29ba33e0e32377a'
NATIVE_SHA = '3091037b375bf81ec65bf96112b720bcac6f6fae0ee52a612e7621ccad86afd0'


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
    roles = dict(build=str(ROOT / 'paired-v1/report.json'),
                 reader=str(NATIVE / 'mixed40-v1/build-before.json'),
                 admission=str(ROOT / 'paired-v1/composed/source-admission.json'))
    documents = {key: json.loads(whole(path)) for key, path in roles.items()}
    top, proof, admission = (documents[key] for key in ('build', 'reader', 'admission'))
    need(top['status'] == 'PASS_CLONE_VIEW_RELEASE_PAIRED_COLD_BUILD_ONLY' and top['functions'] == 2696
         and top['source']['sha256'] == SOURCE_SHA and top['native_sha256'] == NATIVE_SHA
         and top['complete_products_identical'] and top['paired_artifacts'] == 166,
         'all actual paired cold products of exact2696 build')
    need(proof['source_sha256'] == SOURCE_SHA and proof['native_sha256'] == NATIVE_SHA
         and proof['source_inverse_regenerated']
         and proof['counts'] == dict(native_products=332, native_processes=108, coordinator_processes=4),
         'complete original independent build reader with every actual product')
    roots = [ROOT / 'source', ROOT / 'paired-v1', HERE]
    trees = {str(root): inventory(root) for root in roots}
    originals = {str(Path(root) / relative): value
                 for root, rows in trees.items() for relative, value in rows.items()}
    for path in [Path(value) for value in roles.values()] + [ROOT / ('paired-v1.' + suffix)
            for suffix in ('terminal.json', 'stdout', 'stderr')]:
        originals[str(path)] = pin(whole(path))
    for path, expected in top['inputs'].items():
        need(pin(whole(path)) == expected, 'every entire pinned build input unchanged')
        originals[path] = expected
    parent = top['parent']
    need(pin(whole(parent['path'])) == {key: parent[key] for key in ('bytes', 'sha256')}
         and parent['sha256'] == '549ddc0f1296e69e09c80df52c396213e4f0b0c20c659b6e5066d808bc326d4b',
         'every complete fixed2670 source byte used for inverse')
    originals[parent['path']] = {key: parent[key] for key in ('bytes', 'sha256')}
    for label in ('native-first', 'native-second'):
        build = top['builds'][label]
        need(build['units'] == 53 and len(build['artifacts']) == 166,
             'exact original full cold product population')
        for name, expected in build['artifacts'].items():
            path = str(Path(build['path']) / name)
            need(path in originals and originals[path] == expected, 'each actual cold product fully included')
    collection = dict(schema='heptatorch.clone2696.complete-cold-original-census.v1',
        status='COMPLETE_EXACT2696_PAIRED_COLD_ORIGINALS_CENSUS', trees=trees,
        complete_originals=originals, complete_original_files=len(originals),
        complete_original_bytes=sum(value['bytes'] for value in originals.values()), roles=roles,
        units_each=53, products_each=166, functions=2696, parent_functions=2670,
        source_sha256=SOURCE_SHA, native_sha256=NATIVE_SHA,
        complete_product_trees_archived=True, full_source_inverse_preserved=True,
        every_independent_original_product_read_in_full=True,
        native_executed=False, actual_torch_executed=False,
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
    index = dict(schema='heptatorch.clone2696.complete-cold-originals.archive.v1',
        archive=pin(compressed), manifest=pin(manifest), parts=parts, originals=rows, roles=roles,
        complete_original_files=len(rows), complete_original_bytes=sum(row['bytes'] for row in rows),
        all_paired_cold_products_archived=True, original_source_inverse_preserved=True,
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
    destination = 'reports/clone_view_release2696_complete_cold_v1/'
    for path in sorted(output.iterdir()):
        if path.is_file() and path.name != 'complete-originals.tar.xz':
            publication.append(dict(local_path=str(path), path=destination + path.name, **pin(whole(path))))
    config = dict(output=str(output / 'git-publication'), files=publication)
    save(output / 'upload-plan.json', config)
    print(json.dumps(dict(stage='all-originals-restored-and-compared', files=len(rows),
                         original_bytes=index['complete_original_bytes'], archive_bytes=len(compressed),
                         parts=len(parts), publication_files=len(publication), complete_paired_cold_products_archived=True),
                     sort_keys=True), flush=True)
    print(json.dumps(dict(status='PASS_FULL_COLD_ORIGINALS_PREPARED_FOR_IMMUTABLE_PUBLICATION', upload_plan=str(output / 'upload-plan.json')), sort_keys=True), flush=True)



if __name__ == '__main__':
    main()
