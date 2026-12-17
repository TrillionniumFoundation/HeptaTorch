#!/usr/bin/env python3
"""Independently restore complete original native/pure/reference bytes without either execution engine."""
import argparse
import base64
import hashlib
import io
import json
import lzma
import zlib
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
    need(index['schema'] == 'heptatorch.clone2696.typed217normal120-complete-originals.archive.v1', 'explicit archive format')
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
    need(native['status'] == 'PASS_COMPLETE_FIXED2696_TYPED217_NORMAL120_NATIVE'
         and native['normal_cases_attempted'] == native['normal_cases_completed'] == len(native['children']) == 120
         and not native['failures'] and native['build'] == native['post_execution_build']
         and native['source_sha256'] == source and native['native_sha256'] == binary,
         'all complete normal120 native cases on exact2696 HIA and ELF')
    need(pure['status'] == 'PASS_COMPLETE_FIXED2696_TYPED217_NORMAL120_RAW_REPLAY'
         and pure['children'] == 120 and pure['actual_counts'] == native['actual_counts'] == native['expected_counts']
         and pure['build'] == pure['post_execution_build'] == native['build']
         and pure['build']['source_sha256'] == source and pure['build']['native_sha256'] == binary
         and pure['native_executed'] is False and pure['actual_torch_executed'] is False,
         'whole normal120 numerical and lifecycle replay on the same exact2696 image')
    counts = pure['actual_counts']
    need(counts['backwards'] == 460 and counts['clears'] == 40 and counts['private_leaf_backwards'] == 60
         and counts['gradients_created'] == 160 and counts['tensors_retired'] == 520
         and counts['late_rollbacks'] == counts['domain_refusals'] == counts['format_refusals'] == 0,
         'every original normal numerical and release denominator')
    need(native['original_controls_executed'] is False and pure['original_controls_executed'] is False
         and native['original_refused_cases_not_executed'] == pure['original_refused_cases_not_executed'] == 16,
         'normal-only execution never claims the original16 declared refusal cases')
    need(native['original217_corpus_found'] is False and pure['original217_corpus_found'] is False
         and native['actual_reference_original_family'] == pure['actual_reference_original_family'] == 220
         and pure['actual_family'] == 217 and native['public_reference_pairs'] == pure['public_reference_pairs'] == 240
         and sum(row['final']['public_reference_acquire_release_pairs'] for row in native['children']) == 240,
         'all240 actual217 acquire/release pairs and honest original220 actual reference scope')
    native_path = index['roles']['native']
    need(pure['native_record']['path'] == native_path
         and {key: pure['native_record'][key] for key in ('bytes', 'sha256')}
             == {key: restored[native_path][key] for key in ('bytes', 'sha256')},
         'complete pure replay binds the exact whole native report')
    need(pure['files'] == native['files'] and len(pure['files']) == pure['files_consumed'],
         'every native evidence file is consumed by original full replay')
    for relative, expected_file in pure['files'].items():
        path = str(Path(native_path).parent / relative)
        need(path in restored and {key: restored[path][key] for key in ('bytes', 'sha256')}
             == {key: expected_file[key] for key in ('bytes', 'sha256')},
             'every complete original replay input and raw Owner file restored')
    logical_owner_bytes = owner_observations = owner_objects = 0
    for number, child in enumerate(native['children']):
        need(child['path'] == 'case-%06d' % number and child['geometry_index'] == number
             and child['exit_code'] == 0 and child['native_sha256'] == binary,
             'every complete actual normal child terminal')
        folder = Path(native_path).parent / child['path']
        def captured(relative):
            key = str(folder / relative)
            need(key in restored, 'entire original named child capture exists in the archive')
            return Path(restored[key]['path']).read_bytes()
        objects = json.loads(captured('owner-objects.json'))
        observations = json.loads(captured('observations.json'))
        events = json.loads(captured('events.json'))
        need(len(objects) == child['owner_objects'] and len(observations['owners']) == child['owner_observations']
             and len(observations['frames']) == child['frames'] and len(events) == child['final']['ordered_events'],
             'all captured Owner objects, observations, frames and ordered events retained')
        for digest, object_record in objects.items():
            compressed_owner = captured(object_record['file'])
            need(pin(compressed_owner) == dict(bytes=object_record['compressed_bytes'],
                 sha256=object_record['compressed_sha256']), 'whole original compressed Owner bytes')
            decoder = zlib.decompressobj(31)
            owner = decoder.decompress(compressed_owner) + decoder.flush()
            need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
                 and pin(owner) == dict(bytes=object_record['bytes'], sha256=digest)
                 and digest == object_record['sha256'], 'entire unique original gzip Owner at EOF')
            owner_objects += 1
        for observation in observations['owners']:
            item = objects[observation['sha256']]
            need(item['file'] == observation['file'] and item['bytes'] == observation['length']
                 and observation['live'] == 1, 'every complete original Owner observation binds its exact raw bytes')
            logical_owner_bytes += observation['length']
            owner_observations += 1
    need(owner_observations == native['owner_observations'] == pure['owner_observations']
         and native['frames'] == pure['frames'] == sum(row['frames'] for row in native['children'])
         and native['ordered_events'] == pure['ordered_events']
         and native['fields'] == pure['fields'] == 17 * counts['snapshots'],
         'all whole normal120 raw capture denominators')
    actual = roles['actual']
    actual_path = index['roles']['actual']
    need(actual['status'] == 'PASS_COMPLETE_PRIVATE_REFERENCE_COLLECTION'
         and actual['reference']['counts'] == native['reference']['counts']
         and actual['reference']['counts'] == dict(cases=136,supported=120,unsupported=16,
             torch_success=134,torch_errors=2,snapshots=3440,fields=58480)
         and actual['wheel_members'] == 12567 and actual['complete_installation_verified_before_and_after'],
         'complete original actual136 reference and installation custody are retained')
    need(native['reference']['report'] == {key: restored[actual_path][key] for key in ('bytes','sha256')},
         'current2696 normal120 binds the exact full original actual reference')
    for relative, expected_file in native['reference']['files'].items():
        path = str(Path(actual_path).parent / relative)
        need(path in restored and {key: restored[path][key] for key in ('bytes','sha256')} == expected_file,
             'every original actual reference and custody file restored')
    before_path = str(Path(actual_path).parent / 'installation-before.json')
    after_path = str(Path(actual_path).parent / 'installation-after.json')
    need(Path(restored[before_path]['path']).read_bytes() == Path(restored[after_path]['path']).read_bytes(),
         'whole original before/after private installation manifest bytes agree')
    installation_path = str(Path(actual_path).parent / 'processes/installation-before/runner.json')
    installation = json.loads(Path(restored[installation_path]['path']).read_bytes())
    copied_path = installation['argv'][installation['argv'].index('--copied-manifest') + 1]
    need(copied_path in restored and {key: restored[copied_path][key] for key in ('bytes','sha256')}
         == actual['copied_manifest'], 'complete original copied-installation manifest restored')
    for relative, expected_file in native['original_sources']['files'].items():
        path = str(Path(native['original_package']) / 'original' / relative)
        need(path in restored and {key: restored[path][key] for key in ('bytes','sha256')}
             == {key: expected_file[key] for key in ('bytes','sha256')},
             'whole original Owner, transport and numerical gate source population restored')
        raw = Path(restored[path]['path']).read_bytes()
        need(hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
             == expected_file['git_blob_sha1'], 'original full source Git blob identities recovered')
    for document in roles.values():
        for field in ('sources', 'reader_sources', 'inputs', 'adapter_sources', 'coordinator_files'):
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
        complete_original_bytes=index['complete_original_bytes'], current_native_cases=len(native['children']),
        current_pure_full_files=pure['files_consumed'], current_pure_logical_owner_bytes=logical_owner_bytes,
        complete_raw_owner_objects=owner_objects, complete_owner_observations=owner_observations,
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
