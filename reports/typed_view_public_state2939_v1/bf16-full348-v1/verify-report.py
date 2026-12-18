#!/usr/bin/env python3
"""Read all saved BF16 result fields against the complete fixed reference reports.

This consumes existing results. It never starts a native process or Torch, and
does not substitute for the separate complete archive/Owner payload readback.
"""
import argparse, collections, gzip, hashlib, itertools, json, struct, zipfile
from pathlib import Path

PINS = {
    'runtime': (84594, '697064198a2d73cf1437383422ee64adee7f48785af658759ad9d0a0398b1834'),
    'report_gzip': (131114, '8b46310ce9cafbf5684b9f491a3180b958069a93b5fac81b6918e6d0c0678058'),
    'report': (7787274, 'e6d98f631b524de4196dcbd60f6042cd81f9b76005c7dd049f446f2dd927787e'),
    '228': (1376346, '021f97ed26243a0af2bf11f58c80c6934ea265df2bdcfe7f19f61ff0c22cdf4f'),
    '120': (2720361, 'a3f65a62a1c13db1ab55b349e93128d5a2c523a3c020f81bb0ee08ac8eda3a97'),
}

def need(value, message):
    if not value:
        raise AssertionError(message)

def check(raw, key):
    n, h = PINS[key]
    need(len(raw) == n and hashlib.sha256(raw).hexdigest() == h, ('complete fixed bytes', key))

def same(a, b):
    return json.dumps(a, sort_keys=True, separators=(',', ':'), allow_nan=False) == json.dumps(b, sort_keys=True, separators=(',', ':'), allow_nan=False)

def hex_words(words):
    need(all(type(x) is int and 0 <= x <= 65535 for x in words), 'exact u16 words')
    return struct.pack('<' + 'H' * len(words), *words).hex()

def physical(words, shape, strides):
    out = [None] * len(words)
    for coordinate, word in zip(itertools.product(*(range(n) for n in shape)), words, strict=True):
        at = sum(i * s for i, s in zip(coordinate, strides, strict=True))
        need(0 <= at < len(out) and out[at] is None, 'complete injective dense gradient addresses')
        out[at] = word
    need(all(x is not None for x in out), 'all physical words covered')
    return hex_words(out)

def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    for key in ('runtime', 'report-gzip', 'bound', 'output'):
        p.add_argument('--' + key, type=Path, required=True)
    a = p.parse_args()
    source = a.runtime.read_bytes(); check(source, 'runtime')
    compressed = a.report_gzip.read_bytes(); check(compressed, 'report_gzip')
    raw = gzip.decompress(compressed); check(raw, 'report')
    report = json.loads(raw); bound = json.loads(a.bound.read_bytes())
    need(report['status'] == 'PASS_FULL348_EXACT_REFERENCE_NATIVE_AND_COMPLETE_OWNER_LIFECYCLE', 'actual native finite gate')
    need(report['cases'] == report['planned_cases'] == len(report['results']) == 348 and report['planned_backward_calls'] == 696 and report['failures'] == [], 'full population')
    need(report['Torch_executed'] is False and report['original876_or_joint35_qualification_granted'] is False, 'scope')
    need(bound['status'] == 'PASS_BOUND_FULL348_NATIVE_REFERENCE_GATE' and bound['whole_binding_equal'] is True and same(bound['binding_before'], bound['binding_after']), 'entire binding equality')
    need(same(bound['native'], report['native']) and bound['report'] == {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}, 'complete inner result identity')
    originals = {}
    with zipfile.ZipFile(a.runtime) as z:
        for population in (228, 120):
            suffix = 'references/reference%d.json' % population
            names = [n for n in z.namelist() if n.endswith(suffix)]
            need(len(names) == 1, 'one complete fixed reference')
            body = z.read(names[0]); check(body, str(population))
            ref = json.loads(body)
            need(ref['cases_count'] == len(ref['cases']) == population, 'all original reference cases')
            for i, row in enumerate(ref['cases']):
                originals['reference%d-row%03d' % (population, i)] = (population, i, row)
    need([r['id'] for r in report['results']] == list(originals), 'original complete ordered population')
    versions = collections.Counter(); logical = physical_count = 0
    for row in report['results']:
        population, index, expected = originals[row['id']]
        need(row['population'] == population and type(row['original_reference_row']) is int and row['original_reference_row'] == index and same(row['reference'], expected), 'all complete original reference fields')
        need(row['status'] == 'PASS_EMPTY_VIEW_EXACT_REFERENCE_NATIVE_AND_LIFECYCLE' and row['actual_native_executed'] is True and row['all_public_and_autograd_objects_released'] is True, 'original actual case result')
        shape = expected['layout']['shape']; strides = expected['first_grad_geometry']['stride']
        for actual, words, version, wanted_strides in ((row['first'], expected['first_backward_words'], expected['first_version'], strides), (row['second'], expected['second_backward_words'], expected['second_version'], expected['second_grad_strides'])):
            need(actual['hex'] == hex_words(words) and type(actual['version']) is int and actual['version'] == version, 'every exact logical word and original Version')
            need(same(actual['shape'], shape) and same(actual['strides'], wanted_strides) and actual['physical_offset'] == 0 and actual['full_storage_hex'] == physical(words, shape, strides), 'every physical byte and full actual geometry')
            logical += len(words); physical_count += len(words)
        keys = ('hex', 'version', 'shape', 'strides', 'physical_offset', 'full_storage_hex')
        need(all(same(row['held_alias_after'][k], row['second'][k]) for k in keys), 'held first gradient aliases all second gradient fields')
        need(row['second']['version'] == row['first']['version'] + 1, 'one actual version increment')
        versions[str(row['first']['version']) + '->' + str(row['second']['version'])] += 1
        pages = row['final_descriptor_arena_pages']
        need(set(row['final_live_object_counts']) == {str(k) for k in range(1, 9)}, 'eight full final object tables')
        need(row['final_live_object_counts'] == {str(k): len(pages) if k in (2, 6) else 0 for k in range(1, 9)}, 'only precisely owned descriptor arena pages remain')
        need(row['frames'] == 19, 'complete case wire count')
    need(sum(r['frames'] for r in report['results']) == report['frames'] == 6612, 'all frame population')
    need(same(report['reference_populations'], {'228': 228, '120': 120}), 'both complete reference populations')
    result = dict(status='PASS_COMPLETE_BF16_348_SAVED_REPORT_REFERENCE_READBACK',
        source_report={'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()},
        cases=348, backward_calls=696, frames=report['frames'], owner_snapshots=report['owner_snapshots'],
        unique_owner_payloads=report['complete_owner_files'], logical_words_compared=logical,
        physical_words_compared=physical_count, actual_version_populations=dict(sorted(versions.items())),
        full_reference_fields_and_population_equal=True, new_native_or_Torch_execution=False,
        complete_raw_Owner_archive_readback_in_this_process=False)
    with a.output.open('x') as f: json.dump(result, f, sort_keys=True, indent=2); f.write('\n')
    print(json.dumps(result, sort_keys=True))

if __name__ == '__main__': main()
