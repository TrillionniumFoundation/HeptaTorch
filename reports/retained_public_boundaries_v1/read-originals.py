#!/usr/bin/env python3
"""Restore all nine original reports; verify complete report joins, without rerunning HIA."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import sys
import zlib

PINNED = {
    'qualification.json': (283581, '4beff5f1e80833bd185ad8d4c789fb481ebfe30cc26358a931b78c151d4c4973'),
    'native-report.json': (6338822, 'ece40e84abf99ff1fba16540d4efc8f3b2f97a1ad64e422f0194d6f1c80db107'),
    'pure-report.json': (6480906, '9ce1b36995ddb2b3065ce126523b496ab9156058745f91927b54830da3bcbfc8'),
    'native-process.json': (658, '70121055946d4ee991176d8426758414332f1fd108c2d6ae877ebb505d6f7d88'),
    'pure-process.json': (753, '2319e1227f8ce58eed18f2be2191f205d5bab139781db8e35cc95d3344558cd7'),
    'qualification-process.json': (702, '2aadf9e912a50c623ffeeee568122883be5b12c16ec12a7f0447d031225fcb8a'),
    'qualification-producer.py': (9386, 'ec6a3f45a7915edeae467f783de75b5904d7035bdf096aafb5c4208815c79ba1'),
    'final-build.json': (87939, '8d51aaf133ea8f7c189d81b164a735e2b5263a866947adf719d9248738fa2afd'),
    'source-manifest.json': (1162, '8a8706ae1a7c839a638e211ce5b29608bac2a7adb50a1cf259989be9cb0328b5'),
}
PUBLISHED = {
    'qualification.json': ('local-qualification.json', 'literal'),
    'qualification-producer.py': ('result-producer.py', 'literal'),
    'native-report.json': ('native-report.original.json', 'gzip+base64'),
    'pure-report.json': ('pure-report.original.json', 'gzip+base64'),
    **{n: (n, 'literal') for n in ('native-process.json', 'pure-process.json',
                                 'qualification-process.json', 'final-build.json', 'source-manifest.json')},
}


def need(value, rule):
    if not value:
        raise ValueError(rule)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def unique(pairs):
    value = {}
    for key, item in pairs:
        need(key not in value, 'unique JSON object keys')
        value[key] = item
    return value


def parse(raw):
    return json.loads(raw.decode('utf-8'), object_pairs_hook=unique)


def restore(root):
    manifest = parse((root / 'originals-manifest.json').read_bytes())
    need(manifest['schema'] == 'heptatorch.retained-public-boundaries16.originals.v1'
         and set(manifest['originals']) == set(PINNED), 'complete nine-original manifest')
    result, published = {}, {}
    for name, (size, sha) in PINNED.items():
        target, encoding = PUBLISHED[name]
        declared = manifest['originals'][name]
        need(declared['original'] == dict(bytes=size, sha256=sha)
             and declared['file'] == target and declared['encoding'] == encoding, 'exact original identity and representation')
        encoded = (root / target).read_bytes()
        need(pin(encoded) == declared['published'], 'complete published file bytes')
        published[target] = pin(encoded)
        if encoding == 'literal':
            raw = encoded
        else:
            envelope = parse(encoded)
            need(set(envelope) == {'schema', 'encoding', 'original', 'compressed', 'payload'}
                 and envelope['schema'] == 'heptatorch.lossless-complete-original.v1'
                 and envelope['encoding'] == 'gzip+base64'
                 and envelope['original'] == dict(name=name, bytes=size, sha256=sha), 'exact complete lossless envelope')
            compressed = base64.b64decode(envelope['payload'], validate=True)
            need(pin(compressed) == envelope['compressed'], 'complete compressed payload identity')
            decoder = zlib.decompressobj(31)
            raw = decoder.decompress(compressed, size + 1)
            need(len(raw) == size and decoder.eof and not decoder.unused_data
                 and not decoder.unconsumed_tail and decoder.flush() == b'',
                 'one complete gzip member with CRC, exact size and no trailing bytes')
        need(pin(raw) == dict(bytes=size, sha256=sha), 'every complete original byte restored')
        result[name] = raw
    return result, published


def verify_reports(raw):
    q, n, p = (parse(raw[name]) for name in ('qualification.json', 'native-report.json', 'pure-report.json'))
    need(q['status'] == 'PASS_COMPLETE_OLD2504_PUBLIC_BOUNDARIES16_QUALIFICATION'
         and n['status'] == 'PASS_RETAINED_PUBLIC_BOUNDARIES16'
         and p['status'] == 'PASS_COMPLETE_RETAINED_PUBLIC_BOUNDARIES16_RAW_REPLAY', 'all original terminal statuses')
    need(n['failures'] == p['failures'] == [] and n['results'] == p['results'] and len(n['results']) == 16,
         'all complete independently reconstructed observations identical')
    for key in ('build', 'source_proof', 'sources', 'reference'):
        need(n[key] == p[key] == q[key], 'entire original reference/source/build join: ' + key)
    need(n['post_execution_build'] == p['post_execution_build'] == q['build'], 'complete same-image post-execution proofs')
    need(parse(raw['final-build.json']) == q['build']['complete_build_recheck'], 'complete final build original')
    build = q['build']['complete_build_recheck']
    need(build['complete_files_rechecked'] == 378 and build['complete_reports_rechecked'] == 9,
         'entire exact2504 build population')
    need(q['source_sha256'] == n['build']['source_sha256'] ==
         'f552260a09c83d650f238cba820913db1219b0fab50f2fb6c847922e9e1d370b'
         and q['native_sha256'] == n['build']['native_sha256'] ==
         'f89333f1401a157f4fba33255eae9202096dcddce50376d26705be0f108ec386', 'exact old2504 image only')
    need(q['route_constants'] == {'retained': 60018, 'layout': 60017}
         and q['old2504_only'] is True and q['unified60024_native_qualified'] is False
         and q['internally_inconsistent_row_or_stored_version_qualified'] is False,
         'public boundary scope is not internal row or successor qualification')
    need(n['source_proof']['complete_original_control_inverse'] is True
         and n['source_proof']['numerical_predicates_changed'] is False
         and n['source_proof']['original_population_changed'] is False, 'unchanged original semantic controls')
    profiles, statuses = {}, {}
    numerical = private = backwards = errors = queries = 0
    for case in n['results']:
        observation = case['observation']; profile = case['profile']
        need(case['status'] == 'PASS' and observation['all_owners_reclaimed'] is True, 'every original case fully reclaimed')
        profiles[profile] = profiles.get(profile, 0) + 1
        need(len(observation['backward']) == 4, 'all four backwards per original case')
        backwards += 4
        if profile == 'private-intermediate':
            need(observation['private_branch_is_native_lifetime_control'] is True, 'native-only lifetime control')
            private += 4
        else:
            need(observation['actual_differences'] == [], 'unchanged actual Torch comparison results')
            numerical += 4
        if profile == 'public-protocol-boundaries':
            boundary = observation['boundaries']; rows = boundary['refusals']
            need(len(rows) == observation['public_request_errors'] == 74, 'whole fixed request population')
            need(boundary['internal_corrupt_rows_injected'] is False
                 and boundary['malformed_stored_version_claimed'] is False, 'no internal storage-corruption claim')
            for first, second in zip(rows[::2], rows[1::2]):
                need(first['name'] == second['name'] and first['request'] == second['request']
                     and first['mutating_clear_prefix'] is False and second['mutating_clear_prefix'] is True,
                     'identical error requests after real clears and alone')
            for row in rows:
                need(row['expected_status'] == row['actual_status'] in (1, 7) and row['replies'] == 0
                     and row['before'] == row['after'] and row['all_owner_bytes_equal'] is True,
                     'every original exact error and complete rollback observation')
                key = str(row['actual_status']); statuses[key] = statuses.get(key, 0) + 1
            for row in boundary['queries']:
                need(row['before'] == row['after'] and row['all_owner_bytes_equal'] is True, 'complete readonly query preservation')
            need(len(boundary['queries']) == 3, 'all readonly query observations')
            errors += len(rows); queries += len(boundary['queries'])
    need(profiles == q['profile_counts'] == {'held-public-gradient': 8, 'private-intermediate': 4,
         'public-protocol-boundaries': 4}, 'fixed16 profiles')
    need(backwards == q['backwards'] == 64 and numerical == q['actual_torch_comparison_backwards'] == 48
         and private == q['native_lifetime_only_backwards'] == 16
         and errors == q['new_public_error_rollbacks'] == 296
         and queries == q['successful_readonly_query_frames'] == 12
         and statuses == q['exact_public_status_counts'] == {'1': 200, '7': 96}, 'all separate denominators rebuilt')
    for report in (n, p):
        need(report['cases'] == 16 and report['original_lifecycle_cases'] == 12
             and report['public_protocol_cases'] == 4 and report['backward_calls'] == 64
             and report['expected_new_public_error_rollbacks'] == 296
             and report['successful_readonly_query_frames'] == 12, 'all original report denominators')
        need(len(report['sessions']) == 16, 'all original transport sessions')
        for key, total in (('frames', 856), ('owner_observations', 1892), ('rollback_frames', 488)):
            need(sum(s[key] for s in report['sessions']) == report[key] == q[key] == total,
                 'all original transport observations: ' + key)
    need(all(s['exit_code'] == 0 and s['stdout_EOF'] is True and s['stderr_EOF'] is True for s in n['sessions']),
         'all native children terminated successfully')
    need(q['originals']['native_report'] == pin(raw['native-report.json'])
         and q['originals']['pure_report'] == pin(raw['pure-report.json']), 'whole original reports bound by original qualifier')
    need(p['original_inventory'] == q['originals']['native_files']
         and p['complete_original_files'] == q['complete_native_files'] == 723
         and p['complete_original_bytes'] == q['complete_native_bytes'] == 13885300,
         'complete original native file census join')
    need(len(q['originals']['pure_files']) == q['complete_pure_files'] == 27
         and sum(x['bytes'] for x in q['originals']['pure_files'].values()) == q['complete_pure_bytes'] == 12500256,
         'complete original pure file census join')
    need(sum(s['complete_owner_bytes_read'] for s in p['sessions']) == p['complete_owner_bytes_read']
         == q['complete_owner_bytes_read'] == 1322553408, 'complete original logical Owner-byte count')
    for name in ('native', 'pure', 'qualification'):
        process = parse(raw[name + '-process.json'])
        need(process['exit_code'] == 0 and process['stdout_EOF'] is True and process['stderr_EOF'] is True
             and process['stderr']['bytes'] == 0, 'actual outer process terminal state: ' + name)
        if name != 'qualification':
            need(q['processes'][name] == dict(report=pin(raw[name + '-process.json']), **process),
                 'entire original process record join')
    sources = parse(raw['source-manifest.json'])
    need(len(sources) == 7, 'all seven frozen new gate sources')
    base = '/data/heptatorch-26f138-native-retained-public-boundaries2504-v1/'
    need(all(q['sources'][base + relative] == entry for relative, entry in sources.items()), 'full frozen source identity join')
    return dict(cases=16, actual_torch_comparison_backwards=48, native_lifetime_only_backwards=16,
                frames=856, owner_observations=1892, rollback_frames=488,
                new_public_error_rollbacks=296, successful_readonly_query_frames=12,
                original_native_files=723, original_pure_files=27,
                original_logical_owner_bytes=1322553408)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--restore', type=Path)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode, 'isolated complete reader')
    originals, published = restore(args.root)
    counts = verify_reports(originals)
    if args.restore:
        args.restore.mkdir(parents=True, exist_ok=False)
        for name, raw in originals.items():
            (args.restore / name).write_bytes(raw)
        need(all((args.restore / name).read_bytes() == raw for name, raw in originals.items()), 'complete restored-file reread')
    report = dict(status='PASS_COMPLETE_PUBLIC_BOUNDARIES16_ORIGINAL_REPORT_RESTORATION',
        schema='heptatorch.retained-public-boundaries16.original-report-readback.v1', counts=counts,
        originals={n: pin(raw) for n, raw in originals.items()}, original_files=len(originals),
        original_bytes=sum(len(raw) for raw in originals.values()), published=published,
        source=pin(Path(__file__).read_bytes()), all_original_fields_preserved=True,
        actual_torch_executed=False, native_executed=False, raw_owner_reexecution=False,
        old2504_only=True, unified60024_native_qualified=False,
        internally_inconsistent_row_or_stored_version_qualified=False)
    with args.output.open('x') as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2) + '\n')
    print(json.dumps(dict(status=report['status'], original_files=report['original_files'],
                         original_bytes=report['original_bytes'], counts=counts), sort_keys=True))


if __name__ == '__main__':
    main()
