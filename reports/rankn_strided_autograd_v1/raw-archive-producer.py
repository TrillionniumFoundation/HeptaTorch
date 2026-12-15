#!/usr/bin/env python3
"""Preserve complete2394 graph backward, original2088 raw runs, negative private trees and all bound build bytes."""
import gzip
import hashlib
import io
import json
from pathlib import Path
import stat
import tarfile

BASE = Path('/workspace/scratch/26f138161a0c')
HERE = Path(__file__).resolve().parent
PREFIX = 'HeptaTorch_Strided_Autograd2394_Complete_Local_20261215'
WORK = BASE / 'native_gap/strided-autograd60015-v1'
NATIVE = WORK / 'native2394-v1'
REPLAY = WORK / 'replay2394-v1'
NEGATIVE = WORK / 'negative2394-v1'
REFERENCE = BASE / 'strided_ad_work/actual-reference-v2'
REF_ARCHIVE = BASE / 'strided_ad_work/archive-reference-v1'
REF_PREFIX = 'HeptaTorch_Strided_AD2088_Actual_Reference_20261215'
ROOTS = (WORK, REFERENCE, HERE / 'initial-preparation-history')


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), 'complete ordinary input: ' + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ('st_dev', 'st_ino', 'st_mode', 'st_size', 'st_mtime_ns', 'st_ctime_ns')
    need(len(raw) == before.st_size and all(getattr(before, key) == getattr(after, key)
         for key in fields), 'stable complete input: ' + str(path))
    return raw, stat.S_IMODE(before.st_mode)


def identity(path):
    raw, mode = read(path)
    return dict(bytes=len(raw), sha256=sha(raw), mode=mode)


def census():
    paths = {Path(__file__).resolve(), HERE / 'archive-derivation.json'}
    for root in ROOTS:
        need(root.is_dir() and not root.is_symlink(), 'explicit frozen ordinary root')
        for path in root.rglob('*'):
            need(not path.is_symlink(), 'no symlink in the complete frozen evidence')
            if path.is_file():
                paths.add(path)
            else:
                need(path.is_dir(), 'ordinary evidence entry')
    native = json.loads(read(NATIVE / 'report.json')[0])
    replay = json.loads(read(REPLAY / 'report.json')[0])
    negative = json.loads(read(NEGATIVE / 'report.json')[0])
    need(native['status'] == 'PASS_NATIVE_ACTUAL_STRIDED_AUTOGRAD2088' and
         replay['status'] == 'PASS_COMPLETE_STRIDED_AUTOGRAD2088_RAW_READBACK' and
         negative['status'] == 'PASS_STRIDED_AUTOGRAD_CHANGED_CASE_AND_COUNT_REJECTED',
         'three complete passed gates')
    need(native['build'] == native['post_execution_build'] == replay['build'] == negative['build'],
         'same whole original paired-build proof')
    need(native['reference'] == replay['reference'] == negative['reference'],
         'same complete original actual reference')
    for name, expected in native['build']['complete_build_proof']['inputs'].items():
        path = Path(name)
        value = identity(path)
        need({key: value[key] for key in ('bytes', 'sha256')} == expected, 'every exact bound input and product')
        paths.add(path)
    for name, expected in native['sources'].items():
        path = BASE / 'HeptaTorch' / name
        value = identity(path)
        need({key:value[key] for key in ('bytes','sha256')} == expected
             and read(path)[0] == read(NATIVE / 'producer' / name)[0],
             'every entire original producer and native snapshot')
        paths.add(path)
    for source_map in (replay['reader_sources'], negative['reader_sources']):
        for name, expected in source_map.items():
            path = Path(name)
            value = identity(path)
            need({key:value[key] for key in ('bytes','sha256')} == expected,
                 'complete original pure reader and negative source')
            paths.add(path)
    # The owner transport is transitively pinned by the unchanged protocol.py.
    transport = BASE / 'HeptaTorch/tests/differentiable_view_native_review/owner_client.py'
    need(identity(transport)['sha256'] == 'dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b',
         'entire original owner transport')
    paths.add(transport)
    paths.add(BASE / 'HeptaTorch/tools/current_runtime/rankn_strided_autograd_v1/PROTOCOL.md')
    paths.add(BASE / 'HeptaTorch/tests/rankn_strided_autograd_v1/REFERENCE.md')
    for name in ('library-byte-readback.json', 'library-save.json',
                 REF_PREFIX + '.manifest.json', REF_PREFIX + '.verification.json',
                 REF_PREFIX + '.independent-readback.json', 'readback.py', 'archive_local.py',
                 'selection.py', 'helper-derivation.json'):
        paths.add(REF_ARCHIVE / name)
    reference_result = json.loads(read(REFERENCE / 'report.json')[0])
    need(reference_result['status'] == 'PASS_COMPLETE2088_ACTUAL_REFERENCE_PRIVATE_ENVIRONMENT_AND_PURE_READBACK',
         'complete separate actual reference and private custody')
    for name, expected in reference_result['private_support_sources'].items():
        path = Path(name); value = identity(path)
        need({k:value[k] for k in ('bytes','sha256')} == expected, 'exact actual reference supervisor source')
        paths.add(path)
    for name in ('execute_reference.py', 'prepare_reference.py', 'population.json',
                 'actual-reference-observed-facts.json'):
        paths.add(BASE / 'strided_ad_work' / name)
    return {str(path): identity(path) for path in sorted(paths)}


def verify_archive(archive, manifest_raw, object_map):
    count = 0
    gzip_bytes = 0
    with gzip.open(archive, 'rb') as stream:
        while data := stream.read(1 << 20):
            gzip_bytes += len(data)
    found = set()
    with tarfile.open(archive, 'r:gz') as stream:
        for member in stream:
            need(member.isfile() and not member.issym() and not member.islnk(), 'ordinary complete archive member')
            need(member.name not in found, 'unique archive member')
            found.add(member.name)
            source = stream.extractfile(member)
            raw = source.read()
            need(len(raw) == member.size, 'whole archive member length')
            if member.name == PREFIX + '.manifest.json':
                need(raw == manifest_raw, 'entire exact internal manifest')
            else:
                need(member.name.startswith('objects/'), 'content-addressed archive object')
                key = member.name.removeprefix('objects/')
                need(key in object_map and sha(raw) == key and len(raw) == object_map[key]['bytes'],
                     'entire archive object hash and length')
            count += 1
    expected = {PREFIX + '.manifest.json'} | {'objects/' + key for key in object_map}
    need(found == expected, 'complete exact archive member census')
    return dict(complete_archive_members=count, complete_gzip_bytes_read=gzip_bytes,
                gzip_crc_and_trailer_read=True)


def main():
    paths = census()
    objects = {}
    for name, entry in paths.items():
        key = entry['sha256']
        need(key not in objects or objects[key]['bytes'] == entry['bytes'], 'unique whole-content identity')
        objects.setdefault(key, dict(bytes=entry['bytes'], source=name))
    manifest = dict(schema='heptatorch.complete-content-addressed-evidence.v1',
        scope='complete2394 direct-leaf2088 native, pure replay, negative controls, paired cold build and original drafts',
        roots=[str(root) for root in ROOTS], original_paths=paths,
        complete_original_paths=len(paths), complete_original_bytes=sum(x['bytes'] for x in paths.values()),
        unique_content_objects=len(objects), unique_content_bytes=sum(x['bytes'] for x in objects.values()),
        objects={key: dict(bytes=value['bytes']) for key, value in sorted(objects.items())},
        native_qualification='PASS_NATIVE_ACTUAL_STRIDED_AUTOGRAD2088',
        raw_replay_qualification='PASS_COMPLETE_STRIDED_AUTOGRAD2088_RAW_READBACK',
        negative_qualification='PASS_STRIDED_AUTOGRAD_CHANGED_CASE_AND_COUNT_REJECTED',
        private_torch_environment_embedded=False,
        private_torch_environment_is_exact_named_library_dependency=True,
        resource_and_mutated_version_gate_embedded=False,
        original2088_population_unchanged=True,
        archive_contains_every_bound_build_input_and_product=True,
        archive_contains_complete_original_actual_reference_bundle=True,
        full_pytorch_rewrite_complete=False)
    manifest_raw = (json.dumps(manifest, sort_keys=True, indent=2) + '\n').encode()
    output = HERE / 'files'
    output.mkdir(parents=True, exist_ok=False)
    manifest_path = output / (PREFIX + '.manifest.json')
    manifest_path.write_bytes(manifest_raw)
    archive = output / (PREFIX + '.tar.gz')
    with archive.open('xb') as target:
        with gzip.GzipFile(filename='', mode='wb', fileobj=target, mtime=0, compresslevel=6) as compressed:
            with tarfile.open(fileobj=compressed, mode='w|') as stream:
                def member(name, raw):
                    entry = tarfile.TarInfo(name)
                    entry.size, entry.mode, entry.mtime = len(raw), 0o644, 0
                    stream.addfile(entry, io.BytesIO(raw))
                member(PREFIX + '.manifest.json', manifest_raw)
                for key, value in sorted(objects.items()):
                    raw, _ = read(Path(value['source']))
                    need(len(raw) == value['bytes'] and sha(raw) == key, 'whole object unchanged during archive write')
                    member('objects/' + key, raw)
    checked = verify_archive(archive, manifest_raw, objects)
    need(census() == paths, 'all original file names, modes and complete bytes unchanged after full archive read')
    need(read(manifest_path)[0] == manifest_raw, 'complete external and internal manifest identical')
    need(archive.stat().st_size < 512 * 1024 * 1024, 'single saved archive size bound')
    result = dict(status='PASS_COMPLETE_STRIDED_AUTOGRAD2394_ARCHIVE_AND_ALL_ORIGINAL_PATHS',
        archive=identity(archive), manifest=identity(manifest_path), **checked,
        complete_original_paths=len(paths), complete_original_bytes=manifest['complete_original_bytes'],
        unique_objects=len(objects), native_or_torch_executed_by_archiver=False,
        original_evidence_modified=False, library_saved=False)
    verification = output / (PREFIX + '.verification.json')
    verification.write_text(json.dumps(result, sort_keys=True, indent=2) + '\n')
    print(json.dumps(result, sort_keys=True))


if __name__ == '__main__':
    main()
