"""Compare every recorded negative operation with the fixed actual Torch capture."""
import argparse
import collections
import json
import os
from pathlib import Path
import struct
import sys
import time
sys.path.insert(0, str(Path(__file__).resolve().parent))
from wire_reader import Reader, wire

def save(path, value):
    with path.open('xb') as f:
        f.write((json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode())
        f.flush()
        os.fsync(f.fileno())

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--frozen', type=Path, required=True)
    ap.add_argument('--capture', type=Path, required=True)
    ap.add_argument('--output', type=Path, required=True)
    ap.add_argument('--torch-report', type=Path, required=True)
    ap.add_argument('--policy', type=Path, required=True)
    a = ap.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    a.output.mkdir(parents=True, exist_ok=False)
    reader = Reader()
    reader.read(Path(__file__))
    reader.read(Path(__file__).with_name('wire_reader.py'))
    policy = reader.json(a.policy)
    assert policy['schema'] == 'heptatorch.complex-neg.finite-policy.v3'
    expected_positive = policy['positive_cases']
    assert expected_positive in (44, 64)
    expected_sessions = expected_positive + 12 + 2
    assert policy['native_kind'] == 60123 and policy['torch_capture_executed']
    cases = reader.json(a.frozen / 'cases.json')
    reference_raw = reader.read(a.torch_report, policy['reference_report'])
    reference_report = json.loads(reference_raw)
    assert reference_report['schema'] == policy['reference_schema']
    assert reference_report['status'] == 'PASS' and reference_report['case_count'] == reference_report['passed'] == expected_positive
    assert reference_report['all_inputs_and_environment_unchanged']
    assert not reference_report['native_or_numpy_outputs_consumed']
    environment = reference_report['environment']
    assert environment['torch_version'] == policy['torch_version'] and environment['torch_git'] == policy['torch_git']
    for name, expected in policy['environment_pins'].items():
        assert {k: environment[name][k] for k in ('bytes', 'sha256')} == expected
    folder = a.torch_report.parent
    assert reader.json(folder / 'environment-before.json') == reader.json(folder / 'environment-after.json') == environment
    assert reader.json(folder / 'inputs-before.json') == reader.json(folder / 'inputs-after.json') == reference_report['inputs']
    released = reader.json(folder / 'lock-released.json')
    assert released['released'] and {k: released['report'][k] for k in ('bytes', 'sha256')} == policy['reference_report']
    assert policy['producer_relative'] in ('source/capture_torch44.py', 'source/capture_torch64.py')
    roots = {'cases': 'inputs/cases.json', 'basis_fixture': 'inputs/basis-fixture.json',
             'capture': policy['producer_relative'], 'constructor': 'source/constructor.py'}
    for name, relative in roots.items():
        reader.read(folder.parent / relative, reference_report['inputs'][name])
    assert {k: reference_report['inputs']['cases'][k] for k in ('bytes', 'sha256')} == policy['cases']
    reader.read(a.frozen / 'cases.json', policy['cases'])
    references = {}
    for index, (reference, case) in enumerate(zip(reference_report['cases'], cases)):
        assert reference == reader.json(folder / 'cases' / ('%03d.json' % index))
        assert reference['status'] == 'PASS' and reference['id'] == case['id'] and reference['case'] == case
        assert reference['storage_pairwise_distinct'] and reference['all_constructed_python_objects_released']
        assert not any(reference['constructed_python_objects_after_release'])
        assert reference['input'] == reference['input_after_negative'] == reference['input_after']
        assert reference['negative'] == reference['negative_after_double'] == reference['negative_after_input_release']
        assert reference['double_negative'] == reference['double_after_input_release']
        assert len({reference[k]['storage_id'] for k in ('input', 'negative', 'double_negative')}) == 3
        for label in ('input', 'negative', 'double_negative'):
            assert not reference[label]['is_conj'] and not reference[label]['is_neg']
        references[case['id']] = reference
    assert len(references) == len(cases) == len(reference_report['cases']) == expected_positive
    executed = reader.json(a.capture / 'executed-cases.json')
    assert executed['positive'] == cases and len(cases) == expected_positive
    specs = {x['id']: x for group in executed.values() for x in group}
    rows = reader.json(a.capture / 'results.json')
    profile = reader.json(a.capture / 'profile.json')
    captured = reader.json(a.capture / 'report.json')
    assert {k: profile['image'][k] for k in ('bytes', 'sha256')} == policy['native_image']
    assert {name: {k: row[k] for k in ('bytes', 'sha256')} for name, row in profile['bindings'].items()} == policy['bindings']
    assert len(rows) == len(specs) == captured['sessions'] == expected_sessions
    assert {x['id'] for x in rows} == set(specs)
    assert captured['all_inputs_unchanged'] and captured['native_executed'] and not captured['torch_executed']
    assert reader.json(a.capture / 'inputs-before.json') == reader.json(a.capture / 'inputs-after.json')
    started = time.monotonic()
    failures = []
    comparisons = []
    traces = []
    passed = collections.Counter()
    field_comparisons = 0
    components = 0
    for row in rows:
        problems = []
        spec = specs[row['id']]
        def check(condition, label, actual=None, expected=None):
            nonlocal field_comparisons
            field_comparisons += 1
            if not condition:
                problems.append({'field': label, 'actual': actual, 'expected': expected})
        try:
            trace = wire(reader, a.capture / 'cases' / row['id'] / 'trace', profile, spec, row)
            traces.append(trace)
        except Exception as error:
            problems.append({'field': 'complete_wire', 'type': type(error).__name__, 'message': str(error)})
            trace = {'unary': []}
        if row['status'] != 'CAPTURED':
            problems.append({'field': 'capture', 'type': row.get('exception_type'),
                             'message': row.get('exception_message'), 'native_status': row.get('native_status')})
        elif row['category'] == 'positive':
            reference = references[row['id']]
            for label in ('input', 'negative', 'double_negative'):
                actual, expected = row[label], reference[label]
                for field in ('shape', 'dtype', 'numel', 'raw_hex', 'strides', 'storage_offset_bytes',
                              'storage_bytes', 'version', 'requires_grad', 'is_leaf'):
                    check(actual[field] == expected[field], label + '.' + field, actual[field], expected[field])
                check(actual['requires_grad'] is False and actual['is_leaf'] is True, label + '.no_ad_leaf')
            check(row['input_after'] == row['input'], 'input_preserved')
            check(row['negative_after_input_release'] == row['negative'], 'negative_survives_input_release')
            check(row['double_after_input_release'] == row['double_negative'], 'double_survives_input_release')
            for field in ('storage_id', 'version_id'):
                check(len({row[x][field] for x in ('input', 'negative', 'double_negative')}) == 3,
                      'three_distinct_' + field)
            wanted = [(60123, row['input']['handle'], row['negative']['handle']),
                      (60123, row['negative']['handle'], row['double_negative']['handle'])]
            actual = [(x['kind'], x['input'], x['output']) for x in trace['unary']]
            check(actual == wanted, 'exact_two_native_neg_commands', actual, wanted)
            components += row['negative']['numel'] * 2
        elif row['category'] == 'control':
            check(row.get('native_status') == spec['expected_status'], 'native_status', row.get('native_status'), spec['expected_status'])
            if 'input_after' in row:
                check(row['input_after'] == row['input'], 'control_input_preserved')
            if spec['label'] == 'same-frame-double' and row.get('native_status') == 0:
                check(row['double_negative']['raw_hex'] == row['input']['raw_hex'], 'same_frame_double_identity')
                check(len({row[x]['storage_id'] for x in ('input', 'negative', 'double_negative')}) == 3,
                      'same_frame_distinct_storage')
                check(len({x['frame'] for x in trace['unary']}) == 1 and len(trace['unary']) == 2,
                      'same_frame_two_commands')
        else:
            assert row['category'] == 'real_ad'
            fmt = '<3f' if spec['dtype'] == 'float32' else '<3d'
            check(row['negative']['raw_hex'] == struct.pack(fmt, 2.0, -0.0, -3.0).hex(), 'real_negative_exact')
            check(row['gradient']['raw_hex'] == struct.pack(fmt, -1.0, -1.0, -1.0).hex(), 'real_gradient_exact')
            check(row['negative']['requires_grad'] and not row['negative']['is_leaf'], 'real_autograd_preserved')
            check([(x['kind'], x['input'], x['output']) for x in trace['unary']] ==
                  [(6, row['input']['handle'], row['negative']['handle'])], 'old_real_kind6_preserved')
        comparisons.append({'id': row['id'], 'category': row['category'], 'passed': not problems, 'differences': problems})
        if problems:
            failures.append({'id': row['id'], 'differences': problems})
        else:
            passed[row['category']] += 1
    reader.check_unchanged()
    statuses = collections.Counter()
    for trace in traces:
        statuses.update({int(k): v for k, v in trace['status_counts'].items()})
    complete_wire = len(traces) == expected_sessions and sum(x['frames'] for x in traces) == captured['frames']
    report = {'schema': 'heptatorch.complex-neg.torch-independent-reader.v3',
              'status': 'PASS' if not failures and complete_wire else 'FAIL_DIFFERENTIAL',
              'positive_passed': passed['positive'], 'positive_cases': expected_positive,
              'controls_passed': passed['control'], 'controls': 12,
              'real_ad_passed': passed['real_ad'], 'real_ad_cases': 2,
              'native_sessions': len(traces), 'native_frames': sum(x['frames'] for x in traces),
              'native_status_counts': dict(statuses), 'exact_negative_components': components,
              'field_comparisons': field_comparisons, 'failed_ids': [x['id'] for x in failures],
              'complete_streams_consumed': complete_wire, 'reader_inputs': len(reader.inputs),
              'all_reader_inputs_unchanged': True, 'new_native_execution': False, 'new_torch_capture': False,
              'reference': 'actual fixed Torch 2.15.0+cpu negative; real gradient uses the analytic derivative -1',
              'reference_report': policy['reference_report'], 'original_numpy_v1_failures_preserved': True,
              'signed_zero_compared_exactly': True, 'nan_payload_and_sign_compared_exactly': True,
              'all_empty_and_nonempty_torch_strides_compared': True, 'elapsed_seconds': time.monotonic() - started,
              'source33_qualified': False, 'original35_qualified': False,
              'default_promoted': False, 'full_rewrite_complete': False}
    save(a.output / 'comparisons.json', comparisons)
    save(a.output / 'wire.json', traces)
    save(a.output / 'inputs.json', reader.inputs)
    save(a.output / 'report.json', report)
    print(json.dumps(report), flush=True)
    assert report['status'] == 'PASS', failures

if __name__ == '__main__':
    main()
