#!/usr/bin/env python3
"""Independently restore complete original native/pure/reference bytes without either execution engine."""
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
    need(index['schema'] == 'heptatorch.clone2696.typed8-complete-originals.archive.v1', 'explicit archive format')
    chunks = []
    for item in index['parts']:
        need(Path(item['name']).name == item['name'], 'bounded archive part')
        path = package / item['name']
        need(path.is_file() and not path.is_symlink(), 'ordinary complete archive part')
        raw = path.read_bytes()
        need(pin(raw) == {key: item[key] for key in ('bytes', 'sha256')}, 'every ordered part byte')
        chunks.append(raw)
    compressed = base64.b64decode(b''.join(chunks), validate=True)
    need(pin(compressed) == index['archive'], 'entire original compressed archive')
    decoder = lzma.LZMADecompressor()
    tar_bytes = decoder.decompress(compressed)
    need(decoder.eof and not decoder.unused_data, 'whole unique XZ stream at EOF')
    output.mkdir(parents=True, exist_ok=False)
    (output / 'originals').mkdir()
    restored, documents = {}, {}
    with tarfile.open(fileobj=io.BytesIO(tar_bytes), mode='r:') as archive:
        members = archive.getmembers()
        expected = ['manifest.json'] + [row['member'] for row in index['originals']]
        need([member.name for member in members] == expected and len(set(expected)) == len(expected)
             and all(member.isfile() for member in members), 'all ordinary members once with no additions')
        manifest = archive.extractfile(members[0]).read()
        need(pin(manifest) == index['manifest'] and json.loads(manifest) == index['originals'], 'full original manifest')
        for member, row in zip(members[1:], index['originals']):
            need(row['member'] == 'originals/%06d.bin' % len(restored), 'bounded ordered restore destination')
            raw = archive.extractfile(member).read()
            need(len(raw) == member.size and pin(raw) == {key: row[key] for key in ('bytes', 'sha256')},
                 'entire original extent and content')
            path = output / row['member']
            with path.open('xb') as stream:
                stream.write(raw)
            need(path.read_bytes() == raw, 'entire restored file on disk')
            restored[row['original_path']] = dict(path=str(path), **pin(raw))
            if row['original_path'] in index['roles'].values():
                documents[row['original_path']] = json.loads(raw)
    roles = {key: documents[path] for key, path in index['roles'].items()}
    collection, native, pure = (roles[key] for key in ('collection', 'native', 'pure'))
    config = collection['config']
    source = '2d4c1bc3e5625eceef39f07e37349c5d2cb8ecc1934be05de29ba33e0e32377a'
    binary = '3091037b375bf81ec65bf96112b720bcac6f6fae0ee52a612e7621ccad86afd0'
    need(native['status'] == 'COMPLETE_ACTUAL_FAMILY_CLEAR_AND_NONCLONE_RELEASE'
         and len(native['results']) == len(native['sessions']) == 8 and not native['failures']
         and native['exact_image'] == native['exact_image_after']
         and native['exact_image']['source']['sha256'] == source
         and native['exact_image']['native']['sha256'] == binary, 'whole legal native8 on exact2696 HIA and ELF')
    need(pure['status'] == 'PASS_COMPLETE_TYPED2696_FAMILY8_NATIVE_AND_ACTUAL_READBACK'
         and pure['cases'] == 8 and pure['actual_differences'] == []
         and pure['build'] == pure['post_execution_build']
         and pure['build']['source_sha256'] == source and pure['build']['native_sha256'] == binary
         and pure['native_executed'] is False and pure['actual_torch_executed'] is False,
         'whole typed8 actual comparison and complete process-free readback on exact2696')
    for old in ('probe_v1', 'probe_v2', 'probe_v3'):
        failed = roles[old]
        need(failed['status'] == 'OPEN_ACTUAL_FAMILY_LIFECYCLE_DIAGNOSTIC'
             and len(failed['failures']) == len(failed['sessions']) == 8 and failed['results'] == [],
             'all original wrong-probe outcomes retained without relabelling')
    native_path = index['roles']['native']
    need(pure['original_report']['path'] == native_path
         and {key: pure['original_report'][key] for key in ('bytes', 'sha256')}
             == {key: restored[native_path][key] for key in ('bytes', 'sha256')},
         'complete replay binds the exact whole native report')
    for relative, expected in pure['files'].items():
        path = str(Path(native_path).parent / relative)
        need(path in restored and {key: restored[path][key] for key in ('bytes', 'sha256')} == expected,
             'every original replay input and raw CAS file completely restored')
    need(len(pure['files']) == pure['complete_files_read'] == 185
         and pure['frames'] == sum(s['frames'] for s in native['sessions']) == 80
         and pure['owner_observations'] == sum(s['owner_observations'] for s in native['sessions']) == 56
         and pure['rollback_frames'] == 0 and pure['complete_owner_logical_bytes'] == 39145344,
         'complete native and pure typed8 denominators')
    for number, session in enumerate(native['sessions']):
        need(session['directory'] == 'case-%04d' % number and session['exit_code'] == 0
             and session['stdout_EOF'] and session['stderr_EOF'], 'every actual child complete terminal')
        prefix = str(Path(native_path).parent / session['directory']) + '/owner-cas/'
        need(any(path.startswith(prefix + 'blocks/') for path in restored)
             and any(path.startswith(prefix + 'owners/') for path in restored), 'all original Owner CAS recovered')
    actual = roles['actual']
    need(actual['status'] == 'PASS_COMPLETE_PRIVATE_ACTUAL_TYPED_FAMILY_LIFECYCLE'
         and actual['private_before'] == actual['private_after']
         and actual['actual_reference']['counts'] == actual['complete_reference_readback']['counts']
         and actual['actual_reference']['counts']['cases'] == 8, 'whole private actual typed8 with complete custody')
    actual_path = index['roles']['actual']
    need(pure['actual_reference']['path'] == actual_path
         and {key: pure['actual_reference'][key] for key in ('bytes','sha256')}
             == {key: restored[actual_path][key] for key in ('bytes','sha256')}, 'exact original actual typed8 report')
    for relative, expected in pure['actual_reference_files'].items():
        path = str(Path(actual_path).parent / relative)
        need(path in restored and {key: restored[path][key] for key in ('bytes','sha256')} == expected,
             'every full original actual8 input, result, process and custody member restored')
    for document in roles.values():
        for field in ('sources', 'reader_sources', 'inputs'):
            for path, expected in document.get(field, {}).items():
                if not Path(path).is_absolute():
                    continue
                need(path in restored and {key: restored[path][key] for key in ('bytes', 'sha256')} == expected,
                     'every original producer and reference input recovered')
    for tree, expected in collection['trees'].items():
        actual = {path[len(tree) + 1:]: {key: row[key] for key in ('bytes', 'sha256')}
                  for path, row in restored.items() if path.startswith(tree + '/')}
        need(actual == expected, 'every original tree has every exact byte and no added file')
    for path, expected in collection['complete_originals'].items():
        need(path in restored and {key: restored[path][key] for key in ('bytes', 'sha256')} == expected,
             'all original collection members completely restored')
    need(len(restored) == index['complete_original_files']
         and sum(row['bytes'] for row in restored.values()) == index['complete_original_bytes'], 'full restored denominator')
    report = dict(schema='heptatorch.clone2696.complete-native-archive-readback.v1',
        status='PASS_ALL_COMPLETE_FIXED2696_NATIVE_PURE_AND_REFERENCE_BYTES_RESTORED',
        archive=index['archive'], archive_index=pin(index_raw), originals=restored,
        kind=config['kind'], cases=config['cases'], complete_original_files=len(restored),
        complete_original_bytes=index['complete_original_bytes'], current_native_cases=len(native['results']),
        current_pure_full_files=pure['complete_files_read'], current_pure_logical_owner_bytes=pure['complete_owner_logical_bytes'],
        source_sha256=source, native_sha256=binary, all_current_raw_native_cas_restored=True,
        native_executed=False, actual_torch_executed=False, full_pytorch_rewrite_complete=False)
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
    print(json.dumps({key: report[key] for key in ('status', 'kind', 'cases', 'complete_original_files',
        'complete_original_bytes')}, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
