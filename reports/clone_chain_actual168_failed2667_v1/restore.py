#!/usr/bin/env python3
"""Restore every original reference and failed native capture, including raw CAS files."""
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
    need(index['schema'] == 'heptatorch.clone-reference-and-failed2667.full-originals.archive.v1',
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
    collection, reference, failed = (roles[key] for key in ('collection', 'reference168', 'failed_native168'))
    need(collection['status'] == 'COMPLETE_ORIGINAL_REFERENCE_AND_FAILED2667_CAPTURE_CENSUS'
         and collection['raw_native_owner_cas_archived'] is True
         and not collection['runtime_numerical_qualified'] and not collection['full_pytorch_rewrite_complete'],
         'precise complete raw capture scope without a numerical PASS claim')
    need(reference['status'] == 'PASS_COMPLETE_PRIVATE_ACTUAL_CLONE_CHAIN_GATE'
         and reference['private_before'] == reference['private_after']
         and reference['private_before']['installation_files'] == 17482
         and reference['private_before']['wheel_members'] == 12567
         and reference['actual_reference']['counts'] == reference['complete_reference_readback']['counts']
         and reference['actual_reference']['counts'] == dict(cases=168, view_success=144, view_error=0,
              construction_success=540, construction_error=0, backward_success=672, backward_error=0),
         'whole actual168 reference and original private installation custody preserved')
    need(failed['status'] == 'OPEN_COMPLETE_NATIVE_CLONE_CHAIN_DIFFERENTIAL'
         and failed['image'] == 'clonechain2667' and failed['kind'] == 'chain168'
         and failed['counts']['cases_attempted'] == 168 and failed['counts']['cases_completed'] == 16
         and failed['counts']['capture_failures'] == len(failed['failures']) == 152
         and not failed['runtime_numerical_qualified']
         and failed['population_sha256'] == reference['population_sha256']
         and failed['build']['source_sha256'] == '5462728450f13f7a12ba596a58953d9367985d9140b337f3479c39998ac1cc13'
         and failed['build']['native_sha256'] == '8d99b7f2af3e34e7ec06b24b82bbff5f7e966a38530d6af5c989c0ee8f524925',
         'all original failed168 outcomes and exact image remain failed')
    need(roles['probe_native_v1_failed']['counts']['capture_failures'] == 2
         and roles['probe_native_v1_failed']['status'] == 'OPEN_COMPLETE_NATIVE_CLONE_CHAIN_DIFFERENTIAL'
         and roles['probe_native_v2']['status'] == 'PASS_COMPLETE_NATIVE_CLONE_CHAIN_DIFFERENTIAL'
         and roles['probe_pure_v2']['status'] == 'PASS_COMPLETE_CLONE_CHAIN_RAW_READBACK'
         and roles['probe_native_v2']['counts'] == roles['probe_pure_v2']['counts']
         and roles['probe_native_v2']['counts']['full_agreements'] == 2,
         'original observer failure and subsequent two-case result both retained')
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
    report = dict(schema='heptatorch.clone-reference-failed2667.full-archive-readback.v1',
        status='COMPLETE_REFERENCE_AND_FAILED2667_ORIGINAL_BYTES_RESTORED',
        archive=index['archive'], archive_index=pin(index_raw), originals=restored,
        complete_original_files=len(restored), complete_original_bytes=index['complete_original_bytes'],
        actual_reference_cases=168, failed_native_cases=168, original_capture_failures=152,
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
