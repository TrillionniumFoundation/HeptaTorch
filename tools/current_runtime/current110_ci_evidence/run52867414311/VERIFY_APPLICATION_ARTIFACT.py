#!/usr/bin/env python3
"""Verify every archived application output and replay both original comparators."""
from pathlib import Path
import hashlib
import json
import lzma
import subprocess
import sys
import time

ROOT = Path('/tmp/heptatorch-r55-applications-52867414311')
REPO = Path('/tmp/heptatorch-r55-verify-qobxn2pf/repo')
ORIGIN = '/home/runner/work/_temp/heptatorch-current110-52867414311-1/'
HEAD = 'c6a2d3d08789d910a992d8993f14ee7a1cb6f20b'
NATIVE = {'bytes': 16756736, 'sha256': '8f898d43946becbf2f8b0627621cc6d36c3e29645ff16cca84411cf52e0f263d'}

def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}

def read(name):
    return json.loads((ROOT / name).read_bytes())

def check(path, expected):
    raw = path.read_bytes()
    assert pin(raw) == {k: expected[k] for k in ('bytes', 'sha256')}, str(path)
    return raw

def local(path):
    assert path.startswith(ORIGIN)
    return ROOT / path[len(ORIGIN):]

started = time.monotonic()
check(ROOT / 'native/result/cold/heptatorch', NATIVE)
for family in ('api112', 'copy112', 'fixed208'):
    outer = read(family + '/REPORT.json')
    assert outer['head'] == HEAD and outer['status'].startswith('PASS_')
    assert outer['all_watched_inputs_unchanged'] is True
    assert outer['process']['exit_code'] == 0 and outer['process']['all_child_processes_terminated'] is True

api = read('api112/result/probe/REPORT.json')
assert api['status'] == 'PASS_112_DEFAULT_OUTPUT_API_CASES' and api['passed'] == api['planned_cases'] == 112
assert len(api['cases']) == len(api['actual_children']) == len(api['anonymous_session_pipes']) == 112
assert len({r['case']['id'] for r in api['cases']}) == 112
assert sum(r['case']['dtype'].startswith('complex') for r in api['cases']) == 18
for case in api['cases']:
    assert case['status'] == 'PASS_DEFAULT_OUTPUT_CASE'
    expected = case['case']
    assert {r['entry'] for r in case['outputs']} == {'method', 'function'}
    for result in case['outputs']:
        assert result['dtype'] == 'bool' and result['is_leaf'] is True and result['requires_grad'] is False
        assert result['shape'] == expected['expected_shape'] and result['values_hex'] == expected['expected_hex']
    transport = case['transport']
    assert transport['exit_code'] == 0 and transport['clean_eof'] is True and transport['process_stopped'] is True
    assert transport['cleanup_errors'] == [] and transport['error'] is None
    assert transport['binary_before'] == transport['binary_after'] == NATIVE
    assert transport['attempted_frames'] == transport['completed_frames']
for name, row in api['complete_output_inventory'].items():
    check(ROOT / 'api112/result/probe' / name, row)
refusals = read('api112/result/REFUSAL_CHECKS.json')
assert len(refusals) == 14 and all(r['status'] == 'PASS_EXPECTED_REFUSAL' for r in refusals)
records = {'api112': {'cases': 112, 'method_and_function_results': 224, 'complex_cases': 18,
                       'complete_output_files_checked': len(api['complete_output_inventory']),
                       'complete_admission_refusals': len(refusals)}}
owners = 0
for family, count, script, script_pin, refname in (
    ('copy112', 112, 'COPY112_COMPARE.py', (3350, 'aa1f1b08538e7f95a55cb05b3aa0dbdd4af64548dbf01eb70fff4295b7b5b83f'), 'copy112_torch'),
    ('fixed208', 208, 'FIXED208_COMPARE.py', (2499, 'd53794bd0b626a341c16e8cc8dc726096698f977bd3deac583f4ec82f7af8f81'), 'fixed208_torch'),
):
    folder = ROOT / family / 'result'
    report = read(family + '/result/REPORT.json')
    actual = read(family + '/result/actual/REPORT.json')
    comparison = read(family + '/result/COMPARISON.json')
    assert report['case_count'] == report['comparison_passed'] == count
    assert actual['observed'] == actual['native_sessions'] == len(actual['cases']) == count
    assert actual['native_imported_oracle_modules'] == []
    assert report['actual_observation']['all_original_Owner_cleanups'] is True
    assert report['actual_observation']['all_original_wire_replays'] is True
    for case in actual['cases']:
        assert case['audit'] is True and case['status'] == 'PASS_OBSERVATION'
        assert case['ownership']['all_eight_tables_checked'] is True
        assert case['ownership']['only_descriptor_pages_remain'] is True
        assert case['replay']['all_wire_bytes_equal'] is True
        if family == 'copy112':
            assert len(case['raw_version_refusals']) == 4
            for refused in case['raw_version_refusals']:
                assert refused['status'] == 7 and refused['all_owner_bytes_and_pointer_unchanged'] is True
                assert refused['owner_before']['sha256'] == refused['owner_after']['sha256']
                assert refused['owner_before']['pointer'] == refused['owner_after']['pointer']
    inventory = read(family + '/result/COMPLETE_OUTPUT_INVENTORY.json')
    for name, row in inventory.items():
        check(local(name), row)
    for path in sorted((folder / 'actual').rglob('*.owner.xz')):
        packed = path.read_bytes()
        decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ, memlimit=134217728)
        raw = decoder.decompress(packed, max_length=16777217)
        assert len(raw) <= 16777216 and decoder.eof and not decoder.unused_data
        assert hashlib.sha256(raw).hexdigest() == path.name[:-len('.owner.xz')]
        owners += 1
    comparator = REPO / 'tests/current110_copy_fixed/original' / script
    check(comparator, {'bytes': script_pin[0], 'sha256': script_pin[1]})
    reference = REPO / 'tools/current_runtime/r54_page_stack_probe_chain_v1/actual_complete' / refname / 'ACTUAL_REPORT.json'
    check(reference, comparison['reference'])
    output = ROOT / ('ROOT_REPLAY_' + family + '.json')
    command = [sys.executable, '-I', '-S', '-B', str(comparator), '--reference', str(reference),
               '--actual', str(folder / 'actual/REPORT.json'), '--plan', str(folder / 'EXECUTED_PLAN.json'),
               '--output', str(output)]
    with (ROOT / ('ROOT_REPLAY_' + family + '.stdout')).open('xb') as out, (ROOT / ('ROOT_REPLAY_' + family + '.stderr')).open('xb') as err:
        process = subprocess.run(command, stdout=out, stderr=err, timeout=30)
    assert process.returncode == 0
    replay = json.loads(output.read_bytes())
    for role in ('reference', 'actual', 'plan'):
        assert {k: replay[role][k] for k in ('bytes', 'sha256')} == {k: comparison[role][k] for k in ('bytes', 'sha256')}
    assert {k: v for k, v in replay.items() if k not in ('reference', 'actual', 'plan')} == {k: v for k, v in comparison.items() if k not in ('reference', 'actual', 'plan')}
    assert replay['passed'] == replay['count'] == count and all(r['pass'] is True and r['differences'] == [] for r in replay['cases'])
    records[family] = {'cases': count, 'comparison_passed': count, 'complete_output_files_checked': len(inventory),
                       'whole_original_comparator_replayed': True, 'all_result_fields_equal': True,
                       'only_actual_local_input_paths_differ': True, 'Torch_or_native_reexecuted': False}
assert read('copy112/result/actual/REPORT.json')['raw_refusals'] == 448
record = {'schema': 'heptatorch.root.complete432-application-readback.v1',
          'status': 'PASS_COMPLETE432_ORIGINAL_OUTPUTS_AND_COMPARATORS', 'run_id': 52867414311,
          'head': HEAD, 'native': NATIVE, 'cases': 432, 'families': records,
          'copy112_raw_refusals': 448, 'all_owner_xz_streams_fully_decoded_SHA256_verified': owners,
          'original_numeric_JSON_reserialized': False, 'original_artifact_files_modified': False,
          'elapsed_seconds': time.monotonic() - started, 'full_pytorch_rewrite_complete': False}
(ROOT / 'ROOT_COMPLETE_APPLICATION_READBACK.json').write_text(json.dumps(record, sort_keys=True, indent=2) + '\n')
print(json.dumps(record, sort_keys=True))
