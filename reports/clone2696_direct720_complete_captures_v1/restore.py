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
    need(index['schema'] == 'heptatorch.clone2696.complete-native-originals.archive.v1', 'explicit archive format')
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
    need(native['status'] == config['native_status'] and native['image'] == config['image']
         and native['counts']['cases_attempted'] == native['counts']['cases_completed']
             == native['counts']['full_agreements'] == config['cases']
         and native['counts']['actual_mismatches'] == native['counts']['capture_failures'] == 0
         and native['failures'] == [] and native['build'] == native['post_execution_build']
         and native['build']['source_sha256'] == source and native['build']['native_sha256'] == binary,
         'complete actual native success on the exact fixed2696 HIA and ELF')
    need(pure['status'] == config['pure_status'] and pure['counts'] == native['counts']
         and pure['build'] == pure['post_execution_build'] == native['build']
         and pure['native_executed'] is False and pure['actual_torch_executed'] is False,
         'complete matching process-free replay on the exact fixed2696 image')
    native_path = index['roles']['native']
    need(pure['original_report']['path'] == native_path
         and {key: pure['original_report'][key] for key in ('bytes', 'sha256')}
             == {key: restored[native_path][key] for key in ('bytes', 'sha256')},
         'complete replay binds the exact whole native report')
    for relative, expected in pure['files'].items():
        path = str(Path(native_path).parent / relative)
        need(path in restored and {key: restored[path][key] for key in ('bytes', 'sha256')} == expected,
             'every original replay input and raw CAS file completely restored')
    need(len(pure['files']) == pure['complete_files_read']
         and all(pure[key] == native[key] for key in ('frames', 'owner_observations', 'rollback_frames')),
         'every complete native/pure denominator identical')
    for number, session in enumerate(native['sessions']):
        need(session['directory'] == 'case-%04d' % number and session['exit_code'] == 0
             and session['stdout_EOF'] and session['stderr_EOF'], 'every actual child complete terminal')
        prefix = str(Path(native_path).parent / session['directory']) + '/owner-cas/'
        need(any(path.startswith(prefix + 'blocks/') for path in restored)
             and any(path.startswith(prefix + 'owners/') for path in restored), 'all original Owner CAS recovered')
    if config['reference_mode'] == 'private-chain':
        actual = roles['actual']
        need(actual['status'] == 'PASS_COMPLETE_PRIVATE_ACTUAL_CLONE_CHAIN_GATE'
             and actual['private_before'] == actual['private_after']
             and actual['actual_reference']['counts'] == actual['complete_reference_readback']['counts']
             and actual['actual_reference']['counts']['cases'] == config['cases'], 'whole actual chain reference and custody')
        reference_root = Path(native['reference']['root'])
        need(reference_root / 'report.json' == Path(index['roles']['actual']), 'one exact actual reference root')
        for relative, expected in native['reference']['files'].items():
            path = str(reference_root / relative)
            need(path in restored and {key: restored[path][key] for key in ('bytes', 'sha256')} == expected,
                 'every complete actual chain reference file recovered')
    elif config['reference_mode'] == 'direct720':
        actual = roles['actual']
        ref = native['reference']
        need(actual['status'] == 'PASS_ACTUAL_PINNED_TORCH_CLONE_RETAIN_GRAD_REFERENCE'
             and actual['cases'] == 720 and actual['sources_before'] == actual['sources_after'] == ref['sources'],
             'whole actual720 reference outcome and unchanged original producers')
        for relative, expected in ref['sources'].items():
            original = str(Path(config['reference_source']) / relative)
            need(original in restored and {key: restored[original][key] for key in ('bytes', 'sha256')} == expected,
                 'every full original actual720 producer recovered')
        path = index['roles']['actual']
        need({key: restored[path][key] for key in ('bytes', 'sha256')} == ref['reference_report'],
             'whole direct720 actual reference report identity')
        reference_root = Path(path).parent
        for relative, expected in ref['artifacts'].items():
            original = str(reference_root / relative)
            need(original in restored and {key: restored[original][key] for key in ('bytes', 'sha256')} == expected,
                 'every complete original direct720 actual reference artifact')
        observations = [value for path, value in restored.items()
                        if path.startswith(str(reference_root) + '/')
                        and {key: value[key] for key in ('bytes', 'sha256')} == ref['observations']]
        need(len(observations) == 1 and ref['counts']['success'] == 720
             and ref['counts']['error'] == ref['counts']['backward_error'] == 0,
             'one whole original actual720 observation and exact successful denominator')
    else:
        raise ValueError('unknown explicitly declared reference contract')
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
        complete_original_bytes=index['complete_original_bytes'], current_native_counts=native['counts'],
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
