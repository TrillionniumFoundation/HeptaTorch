#!/usr/bin/env python3
"""Restore every complete archived original byte without executing tensors."""
import argparse
import base64
import hashlib
import io
import json
from pathlib import Path
import tarfile
import sys


def need(value, rule):
    if not value:
        raise ValueError(rule)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(package, output):
    package = package.resolve(strict=True)
    index_raw = (package / 'archive-index.json').read_bytes()
    index = json.loads(index_raw)
    need(index['schema'] == 'heptatorch.clone720.complete-originals.archive.v1', 'explicit complete archive format')
    chunks = []
    for item in index['parts']:
        need(Path(item['name']).name == item['name'], 'flat ordinary archive part name')
        path = package / item['name']
        need(path.is_file() and not path.is_symlink(), 'ordinary entire archive part')
        raw = path.read_bytes()
        need(pin(raw) == {key: item[key] for key in ('bytes', 'sha256')}, 'whole ordered archive part')
        chunks.append(raw)
    compressed = base64.b64decode(b''.join(chunks), validate=True)
    need(pin(compressed) == index['archive'], 'entire reconstructed XZ archive')
    output.mkdir(parents=True, exist_ok=False)
    (output / 'originals').mkdir()
    restored, complete = {}, {}
    with tarfile.open(fileobj=io.BytesIO(compressed), mode='r:xz') as archive:
        members = archive.getmembers()
        expected = ['manifest.json'] + [row['member'] for row in index['originals']]
        need([item.name for item in members] == expected
             and len(set(expected)) == len(expected) and all(item.isfile() for item in members),
             'every exact original member once and no unlisted archive entry')
        manifest_raw = archive.extractfile(members[0]).read()
        need(pin(manifest_raw) == index['manifest'] and json.loads(manifest_raw) == index['originals'],
             'complete original census independently recovered')
        for item, row in zip(members[1:], index['originals']):
            need(row['member'] == 'originals/%06d.bin' % len(restored), 'bounded ordered output path')
            raw = archive.extractfile(item).read()
            need(len(raw) == item.size and pin(raw) == {key: row[key] for key in ('bytes', 'sha256')},
                 'every original byte and extent independently restored')
            destination = output / row['member']
            with destination.open('xb') as stream:
                stream.write(raw)
            need(pin(destination.read_bytes()) == pin(raw), 'complete restored bytes on disk')
            restored[row['original_path']] = dict(path=str(destination), **pin(raw))
            if row['original_path'] in index['roles'].values():
                complete[row['original_path']] = json.loads(raw)
    documents = {key: complete[path] for key, path in index['roles'].items()}
    q, native, pure = (documents[name] for name in ('qualification', 'native', 'pure'))
    need(q['status'] == 'PASS_COMPLETE_CLONE720_NATIVE_PURE_AND_READER_NEGATIVES'
         and native['status'] == 'PASS_COMPLETE_NATIVE_CLONE720_RETAINED_DIFFERENTIAL'
         and pure['status'] == 'PASS_COMPLETE_CLONE720_RAW_READBACK'
         and q['counts'] == native['counts'] == pure['counts']
         and q['counts']['full_agreements'] == 720
         and q['counts']['backward_success'] == q['counts']['retention_success'] == 2880
         and q['counts']['actual_mismatches'] == q['counts']['capture_failures'] == 0,
         'all complete original qualification and full numerical reports agree')
    need(q['source_sha256'] == native['build']['source_sha256'] == pure['build']['source_sha256']
         and q['native_sha256'] == native['build']['native_sha256'] == pure['build']['native_sha256']
         and q['source_sha256'] == '4a1e3106ad1b8d2af2850f69b21826a9158c1d4ac8bd5157c84613bb93fac30d'
         and q['native_sha256'] == '311d92482d0831b4443be781e590b2baf0ce18f3d1c83a6ae5a29b550c4335e0'
         and q['retained_route'] == 60024 and not q['common_image_qualified']
         and not q['full_pytorch_rewrite_complete'] and not q['owner_cas_raw_bytes_archived'],
         'exact-image qualification and precise archive scope')
    need(documents['baseline']['counts'] == documents['baseline_pure']['counts'] == q['original_baseline']['counts']
         and documents['baseline']['counts']['actual_mismatches'] == 21600
         and not documents['baseline']['runtime_numerical_qualified'], 'whole old baseline differences preserved')
    for name in ('negative_count', 'negative_owner'):
        need(documents[name]['status'] == 'PASS_CHANGED_CLONE720_EVIDENCE_REJECTED'
             and documents[name]['original_files'] == pure['files']
             and documents[name]['complete_original_files'] == 53631
             and len(documents[name]['exact_changed_files']) == 1,
             'complete original negative corpus and its one changed file')
    for path, expected in q['complete_originals'].items():
        need(path in restored and {key: restored[path][key] for key in ('bytes', 'sha256')} == expected,
             'every qualification input exists as complete archived bytes')
    need(len(restored) == index['complete_original_files']
         and sum(row['bytes'] for row in restored.values()) == index['complete_original_bytes'],
         'entire original archive denominator')
    report = dict(status='PASS_COMPLETE_CLONE720_ARCHIVE_RESTORATION',
        archive=index['archive'], archive_index=pin(index_raw), originals=restored,
        complete_original_files=len(restored), complete_original_bytes=index['complete_original_bytes'],
        qualification=restored[index['roles']['qualification']], full_corpus_reader_negatives=2,
        exact_source_sha256=q['source_sha256'], exact_native_sha256=q['native_sha256'],
        raw_owner_cas_archived=False, complete_owner_file_census_restored=True,
        native_executed=False, actual_torch_executed=False, full_pytorch_rewrite_complete=False)
    (output / 'report.json').write_text(json.dumps(report, sort_keys=True, indent=2) + '\n')
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--package', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'isolated unoptimized archive restore')
    report = read(args.package, args.output)
    print(json.dumps({key: report[key] for key in ('status', 'complete_original_files', 'complete_original_bytes')},
                     sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
