#!/usr/bin/env python3
"""Restore every original current2670 native and collector capture, including raw CAS."""
import argparse
import base64
import hashlib
import io
import json
from pathlib import Path
import sys
import tarfile


def need(value, rule):
    if not value:
        raise ValueError(rule)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def restore(package, output):
    index_raw = (package / 'archive-index.json').read_bytes()
    index = json.loads(index_raw)
    need(index['schema'] == 'heptatorch.native2670-and-collector.full-originals.archive.v1',
         'explicit complete original archive schema')
    chunks = []
    for item in index['parts']:
        need(Path(item['name']).name == item['name'], 'bounded ordinary archive part')
        path = package / item['name']
        need(path.is_file() and not path.is_symlink(), 'entire regular archive part')
        raw = path.read_bytes()
        need(pin(raw) == {key: item[key] for key in ('bytes', 'sha256')}, 'complete ordered part identity')
        chunks.append(raw)
    compressed = base64.b64decode(b''.join(chunks), validate=True)
    need(pin(compressed) == index['archive'], 'entire original XZ byte stream')
    output.mkdir(parents=True, exist_ok=False)
    (output / 'originals').mkdir()
    restored, documents = {}, {}
    with tarfile.open(fileobj=io.BytesIO(compressed), mode='r:xz') as archive:
        members = archive.getmembers()
        expected = ['manifest.json'] + [row['member'] for row in index['originals']]
        need([member.name for member in members] == expected and len(set(expected)) == len(expected)
             and all(member.isfile() for member in members), 'every exact original member once and no extra entry')
        manifest = archive.extractfile(members[0]).read()
        need(pin(manifest) == index['manifest'] and json.loads(manifest) == index['originals'],
             'entire original file census independently recovered')
        for item, row in zip(members[1:], index['originals']):
            need(row['member'] == 'originals/%06d.bin' % len(restored), 'bounded ordered restoration path')
            raw = archive.extractfile(item).read()
            need(len(raw) == item.size and pin(raw) == {key: row[key] for key in ('bytes', 'sha256')},
                 'every full original member byte and extent')
            destination = output / row['member']
            with destination.open('xb') as stream:
                stream.write(raw)
            need(destination.read_bytes() == raw, 'every restored byte on disk')
            restored[row['original_path']] = dict(path=str(destination), **pin(raw))
            if row['original_path'] in index['roles'].values():
                documents[row['original_path']] = json.loads(raw)
    roles = {key: documents[path] for key, path in index['roles'].items()}
    collection, native, guard, pure, failed = (roles[key] for key in
        ('collection', 'native168', 'guard_native8', 'guard_pure8', 'failed2667_pure168'))
    need(collection['status'] == 'COMPLETE_NATIVE2670_AND_COLLECTOR_ORIGINALS_CENSUS'
         and collection['raw_native_owner_cas_archived'] and not collection['full_pytorch_rewrite_complete'],
         'exact complete original current native capture scope')
    need(native['status'] == 'PASS_COMPLETE_NATIVE_CLONE_CHAIN_DIFFERENTIAL'
         and native['image'] == 'clonechain2670' and native['kind'] == 'chain168'
         and native['counts']['cases_attempted'] == native['counts']['cases_completed'] == native['counts']['full_agreements'] == 168
         and native['counts']['actual_mismatches'] == native['counts']['capture_failures'] == 0
         and native['counts']['clone_constructions'] == 540 and native['counts']['view_constructions'] == 144
         and native['counts']['backward_success'] == 672 and native['counts']['retention_success'] == 852
         and native['frames'] == 23136 and native['owner_observations'] == 36900 and native['rollback_frames'] == 7308
         and native['build'] == native['post_execution_build']
         and native['build']['source_sha256'] == '549ddc0f1296e69e09c80df52c396213e4f0b0c20c659b6e5066d808bc326d4b'
         and native['build']['native_sha256'] == 'ae0511f7470be6b8dafe9221f52675d54abe2fe5c550ce3a64f43b74ff38e90b',
         'every original actual2670 native168 result and exact image remains intact')
    need(guard['status'] == 'PASS_ACTUAL2670_COLLECTOR_CORRUPTION_AND_RECOVERY'
         and pure['status'] == 'PASS_COMPLETE2670_COLLECTOR_CORRUPTION_RAW_READBACK'
         and guard['results'] == pure['results'] and len(guard['results']) == 8
         and guard['sessions'] == pure['sessions'] and guard['failures'] == pure['failures'] == []
         and guard['actual_error9_controls'] == pure['actual_error9_controls'] == 8
         and guard['frames'] == pure['frames'] == 112
         and guard['owner_observations'] == pure['owner_observations'] == 192
         and guard['rollback_frames'] == pure['rollback_frames'] == 40
         and pure['complete_owner_logical_bytes'] == 134212608
         and guard['build'] == guard['post_execution_build'] == pure['build'] == pure['post_execution_build']
         and guard['build']['source_sha256'] == native['build']['source_sha256']
         and guard['build']['native_sha256'] == native['build']['native_sha256']
         and all(row['native_error'] == 9 and row['exact_whole_owner_rollback']
                 and row['unchanged_request_success'] == 0 and row['full_normal_recovery_and_all_owners_reclaimed']
                 and not row['binary_or_executable_memory_modified'] for row in guard['results']),
         'all eight native error9 full-Owner rollbacks and exact independent raw replays restored')
    need(failed['status'] == 'COMPLETE_ORIGINAL_FAILED_NATIVE_EVIDENCE_REPRODUCED'
         and failed['original_native_status'] == 'OPEN_COMPLETE_NATIVE_CLONE_CHAIN_DIFFERENTIAL'
         and failed['counts']['capture_failures'] == 152 and failed['frames'] == 8788
         and failed['owner_observations'] == 13782 and failed['complete_files_read'] == 10559,
         'original2667 complete failed evidence independently reproduced and not relabeled PASS')
    need(all(row['status'] == 9 and row['owner_rollback'] and row['normal_recovery']
             for row in roles['scan_probe']['results'])
         and all(row['status'] == 7 and row['owner_rollback'] for row in roles['queue_probe']['results'])
         and not guard['queue_guard_fault_injection_coverage'] and not guard['legacy217_220_coverage'],
         'real scan controls and separate early queue refusals retain their exact distinct scope')
    for tree, inventory in collection['trees'].items():
        actual = {path[len(tree) + 1:]: {key: row[key] for key in ('bytes', 'sha256')}
                  for path, row in restored.items() if path.startswith(tree + '/')}
        need(actual == inventory, 'every file of every declared original tree restored, including all raw CAS')
    for path, expected in collection['complete_originals'].items():
        need(path in restored and {key: restored[path][key] for key in ('bytes', 'sha256')} == expected,
             'each original collection input present as complete original bytes')
    need(len(restored) == index['complete_original_files']
         and sum(row['bytes'] for row in restored.values()) == index['complete_original_bytes'],
         'complete archive denominator')
    report = dict(schema='heptatorch.native2670-and-collector.full-archive-readback.v1',
        status='COMPLETE_NATIVE2670_AND_COLLECTOR_ORIGINAL_BYTES_RESTORED',
        archive=index['archive'], archive_index=pin(index_raw), originals=restored,
        complete_original_files=len(restored), complete_original_bytes=index['complete_original_bytes'],
        actual_native_cases=168, collector_native_controls=8, preserved_old2667_capture_failures=152,
        raw_native_owner_cas_archived=True, failed_outcomes_preserved=True,
        native_executed=False, actual_torch_executed=False, runtime_numerical_qualified=False,
        full_pytorch_rewrite_complete=False)
    (output / 'report.json').write_text(json.dumps(report, sort_keys=True, indent=2) + '\n')
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--package', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'isolated whole original restoration')
    report = restore(args.package.resolve(strict=True), args.output)
    print(json.dumps({key: report[key] for key in ('status', 'complete_original_files',
        'complete_original_bytes', 'raw_native_owner_cas_archived')}, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
