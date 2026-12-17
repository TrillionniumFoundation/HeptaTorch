#!/usr/bin/env python3
"""Restore every exact2696 mixed40 capture and complete actual/failed predecessor original byte."""
import argparse
import base64
import hashlib
import io
import json
import lzma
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
    need(index['schema'] == 'heptatorch.clone2696.mixed40-complete-originals.archive.v1',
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
    decoder = lzma.LZMADecompressor()
    tar_bytes = decoder.decompress(compressed)
    need(decoder.eof and not decoder.unused_data, 'entire only XZ stream to EOF without trailing bytes')
    with tarfile.open(fileobj=io.BytesIO(tar_bytes), mode='r:') as archive:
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
    collection, native, pure, actual = (roles[key] for key in ('collection', 'native40', 'pure40', 'actual40'))
    source = '2d4c1bc3e5625eceef39f07e37349c5d2cb8ecc1934be05de29ba33e0e32377a'
    binary = '3091037b375bf81ec65bf96112b720bcac6f6fae0ee52a612e7621ccad86afd0'
    need(native['status'] == 'PASS_COMPLETE_NATIVE_CLONE_CHAIN_DIFFERENTIAL'
         and native['image'] == 'clonerelease2696' and native['kind'] == 'mixed40'
         and native['counts']['full_agreements'] == 40 and native['failures'] == []
         and native['build']['source_sha256'] == source and native['build']['native_sha256'] == binary
         and native['build'] == native['post_execution_build'], 'entire actual native40 result on exact2696 image')
    need(pure['status'] == 'PASS_COMPLETE_CLONE_CHAIN_RAW_READBACK'
         and pure['counts'] == native['counts'] and pure['build'] == native['build']
         and pure['post_execution_build'] == pure['build'] and pure['native_executed'] is False
         and pure['actual_torch_executed'] is False, 'entire completed process-free native40 readback')
    need(actual['status'] == 'PASS_COMPLETE_PRIVATE_ACTUAL_CLONE_VIEW_CLONE_GATE'
         and actual['private_before'] == actual['private_after']
         and actual['actual_reference']['counts'] == actual['complete_reference_readback']['counts']
         and actual['actual_reference']['counts']['cases'] == 40,
         'entire independent actual40 original result and complete official private custody')
    pairs = [('native40', 'pure40')]
    for image in ('2670', '2691', '2692'):
        failed, readback = roles['failed_native' + image], roles['failed_pure' + image]
        need(failed['status'] == 'OPEN_COMPLETE_NATIVE_CLONE_CHAIN_DIFFERENTIAL'
             and failed['counts']['cases_attempted'] == failed['counts']['capture_failures'] == 40
             and readback['status'] == 'COMPLETE_ORIGINAL_FAILED_NATIVE_EVIDENCE_REPRODUCED'
             and readback['counts'] == failed['counts'], 'every old original failure and complete failure readback retained')
        pairs.append(('failed_native' + image, 'failed_pure' + image))
    for native_role, pure_role in pairs:
        n, p = roles[native_role], roles[pure_role]
        native_path = index['roles'][native_role]
        need(p['original_report']['path'] == native_path
             and {key: p['original_report'][key] for key in ('bytes','sha256')}
                 == {key: restored[native_path][key] for key in ('bytes','sha256')},
             'full pure report binds entire original native report')
        for relative, expected in p['files'].items():
            path = str(Path(native_path).parent / relative)
            need(path in restored and {key: restored[path][key] for key in ('bytes','sha256')} == expected,
                 'every actual raw native input completely recovered')
        need(len(p['files']) == p['complete_files_read']
             and p['frames'] == n['frames'] and p['owner_observations'] == n['owner_observations']
             and p['rollback_frames'] == n['rollback_frames'], 'all exact native and pure denominators preserved')
        for number, session in enumerate(n['sessions']):
            need(session['directory'] == 'case-%04d' % number and session['exit_code'] == 0
                 and session['stdout_EOF'] and session['stderr_EOF'], 'each complete actual child terminal')
            prefix = str(Path(native_path).parent / session['directory']) + '/owner-cas/'
            need(any(path.startswith(prefix + 'blocks/') for path in restored)
                 and any(path.startswith(prefix + 'owners/') for path in restored),
                 'each actual child has fully restored original Owner CAS blocks and owner indexes')
    for document in roles.values():
        for field in ('sources', 'reader_sources', 'inputs'):
            for path, expected in document.get(field, {}).items():
                need(path in restored and {key: restored[path][key] for key in ('bytes','sha256')} == expected,
                     'every entire source and reference input restored with its original bytes')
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
    report = dict(schema='heptatorch.clone2696.mixed40-complete-archive-readback.v1',
        status='PASS_ALL_COMPLETE2696_MIXED40_AND_FAILED_ORIGINAL_BYTES_RESTORED', archive=index['archive'],
        archive_index=pin(index_raw), originals=restored, complete_original_files=len(restored),
        complete_original_bytes=index['complete_original_bytes'], native_cases=40,
        current_native_counts=native['counts'], current_pure_full_files=pure['complete_files_read'],
        current_pure_logical_owner_bytes=pure['complete_owner_logical_bytes'],
        complete_failed_original_cases=120, all_original_raw_native_captures_restored=True,
        source_sha256=source, native_sha256=binary, native_executed=False,
        actual_torch_executed=False, full_pytorch_rewrite_complete=False)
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
        'complete_original_bytes', 'native_cases', 'complete_failed_original_cases')}, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
