#!/usr/bin/env python3
"""Pure controls of original F64 population/argv/receipt joins; no native result."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import sys
import types


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--reader', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    assert not a.output.exists()
    a.output.mkdir(parents=True)
    raw = a.reader.read_bytes()
    m = types.ModuleType('controlled_F64_complete_join')
    m.__file__ = str(a.reader.resolve())
    sys.modules[m.__name__] = m
    exec(compile(raw, str(a.reader), 'exec', dont_inherit=True, optimize=0), m.__dict__)
    positives, negatives = [], []

    def reject(name, fn):
        try:
            fn()
        except (ValueError, AssertionError, KeyError, TypeError) as error:
            negatives.append(dict(name=name, rejected=True, error_type=type(error).__name__, message=str(error)))
        else:
            raise AssertionError('accepted semantic mutation: ' + name)

    argv = ['/original/python3.12', '-I', '-S', '-B', '/original/run_f64.py',
            '--prepared', '/original/prepared', '--source-gate', '/original/source/report.json',
            '--expected-source-gate-sha256', 'a' * 64, '--torch-python', '/original/torch-python',
            '--oracle-lock', '/original/oracle.lock', '--output', '/original/output']
    assert m.original_arguments(argv)['--output'] == '/original/output'
    positives.append('all_six_original_arguments_and_isolation_flags')
    reject('missing_original_argument', lambda: m.original_arguments(argv[:-2]))
    reject('extra_original_argument', lambda: m.original_arguments(argv + ['--extra', 'x']))
    bad = list(argv); bad[7] = '--prepared'
    reject('duplicated_original_flag', lambda: m.original_arguments(bad))
    bad = list(argv); bad[2] = '-O'
    reject('assertions_or_isolation_removed', lambda: m.original_arguments(bad))
    bad = list(argv); bad[0] = True
    reject('boolean_in_original_argv', lambda: m.original_arguments(bad))

    report = dict(status='PASS_NATIVE_F64_VIEW', failures=[], cases=1124, native_sessions=1175,
                  frames=sum(1 + i % 3 for i in range(1175)),
                  results=[dict(name='synthetic-plan-%04d' % i, status='PASS',
                                original_native_process_observed=True,
                                finish=dict(frames=1 + i % 3)) for i in range(1175)])
    paths = m.original_population(report, Path('/synthetic/original/native'))
    assert len(paths) == 1175 and len(set(paths)) == 1175
    assert paths[0] == '/synthetic/original/native/synthetic-plan-0000/raw'
    assert paths[-1] == '/synthetic/original/native/synthetic-plan-1174/raw'
    positives.append('all1175_ordered_synthetic_plan_metadata_with_frame_multiplicity')
    mutations = [
        ('omitted_original_plan', lambda r: r['results'].pop()),
        ('extra_original_plan', lambda r: r['results'].append(copy.deepcopy(r['results'][0]))),
        ('duplicated_plan_name', lambda r: r['results'][1].update(name=r['results'][0]['name'])),
        ('parent_path_plan_name', lambda r: r['results'][0].update(name='../escape')),
        ('absolute_plan_name', lambda r: r['results'][0].update(name='/absolute')),
        ('backslash_plan_name', lambda r: r['results'][0].update(name='x\\y')),
        ('boolean_frame_count', lambda r: r['results'][0]['finish'].update(frames=True)),
        ('zero_frame_count', lambda r: r['results'][0]['finish'].update(frames=0)),
        ('unobserved_native_child', lambda r: r['results'][0].update(original_native_process_observed=False)),
        ('failed_original_plan', lambda r: r['results'][0].update(status='FAIL')),
        ('changed_total_frame_multiplicity', lambda r: r.update(frames=r['frames'] - 1)),
        ('reduced_original_case_denominator', lambda r: r.update(cases=1123)),
    ]
    for name, edit in mutations:
        changed = copy.deepcopy(report); edit(changed)
        reject(name, lambda r=changed: m.original_population(r, Path('/synthetic/original/native')))

    original_argv = ['/python3.12', '-I', '-S', '-B', '/fixed/reference.py']
    receipt = dict(argv=original_argv, started=True, exit_code=0, stdout_EOF=True, stderr_EOF=True,
                   stdout_bytes=3, stderr_bytes=0, stdout_sha256=m.sha(b'ok\n'), stderr_sha256=m.sha(b''),
                   timeout_seconds=600, forced_cleanup=False, stderr_mirrored=False,
                   cleanup_errors=[], running_descendants_after_cleanup=[])
    def stage_case(label, edit=None, *, break_runner=False, break_stream=False):
        directory = a.output / label
        stage_dir = directory / 'strict-two-control-reference'
        stage_dir.mkdir(parents=True)
        current = copy.deepcopy(receipt)
        if edit: edit(current)
        payload = m.encoded(current)
        (stage_dir / 'process.json').write_bytes(payload)
        (stage_dir / 'runner.json').write_bytes(m.encoded(dict(current, exit_code=9)) if break_runner else payload)
        (stage_dir / 'runner.stdout').write_bytes(b'NO\n' if break_stream else b'ok\n')
        (stage_dir / 'runner.stderr').write_bytes(b'')
        stage = dict(name='strict-two-control-reference', process_directory=str(stage_dir),
                     process_sha256=m.sha(payload), receipt=current, argv=current['argv'])
        def bind(path, expected=None):
            value = Path(path).read_bytes()
            assert expected is None or m.sha(value) == expected
            return value
        return m.complete_stage(stage, directory, 'strict-two-control-reference', 600, original_argv, bind)
    assert m.same(stage_case('synthetic-good-receipt'), receipt)
    positives.append('entire_synthetic_original_supervisor_receipts_and_both_streams')
    for name, edit in [
            ('stage_wrong_actual_argv', lambda r: r.update(argv=['/other-program'])),
            ('stage_wrong_original_deadline', lambda r: r.update(timeout_seconds=601)),
            ('stage_boolean_exit_code', lambda r: r.update(exit_code=False)),
            ('stage_nonzero_exit', lambda r: r.update(exit_code=1)),
            ('stage_missing_stdout_EOF', lambda r: r.update(stdout_EOF=False)),
            ('stage_integer_stderr_EOF', lambda r: r.update(stderr_EOF=1)),
            ('stage_false_but_present_timeout_marker', lambda r: r.update(timed_out=False)),
            ('stage_integer_forced_cleanup', lambda r: r.update(forced_cleanup=0)),
            ('stage_changed_stderr_policy', lambda r: r.update(stderr_mirrored=True)),
            ('stage_cleanup_error', lambda r: r.update(cleanup_errors=['synthetic error'])),
            ('stage_unknown_descendant_population', lambda r: r.update(running_descendants_after_cleanup=None)),
            ('stage_boolean_stream_bytes', lambda r: r.update(stderr_bytes=False))]:
        reject(name, lambda n=name,e=edit: stage_case(n,e))
    reject('stage_complete_runner_disagrees', lambda: stage_case('runner-difference', break_runner=True))
    reject('stage_complete_stream_disagrees', lambda: stage_case('stream-difference', break_stream=True))
    assert not m.same({'frame': True}, {'frame': 1})
    assert not m.same({'frame': 1.0}, {'frame': 1})
    positives.append('strict_JSON_scalar_type_equality')
    reject('duplicated_JSON_keys', lambda: m.strict(b'{"pid":1,"pid":2}'))
    reject('nonfinite_JSON_literal', lambda: m.strict(b'{"value":NaN}'))
    assert len(positives) == 4 and len(negatives) == 33
    assert a.reader.read_bytes() == raw
    result = dict(schema='heptatorch.original35.F64-final-join-source-controls.v1',
                  status='PASS_PURE_POPULATION_ARGUMENT_AND_RECEIPT_JOIN_CONTROLS',
                  producer=dict(path=str(a.reader.resolve()), bytes=len(raw), sha256=m.sha(raw)),
                  control_source_sha256=m.sha(Path(__file__).read_bytes()),
                  positive_controls=positives, rejection_controls=negatives,
                  complete_positive_count=len(positives), complete_rejection_count=len(negatives),
                  synthetic_plan_metadata=True, synthetic_receipt_metadata=True,
                  actual_original_native_processes=0, actual_Torch_processes=0,
                  original33_executed=False, original_F64_1175_executed=False,
                  whole_final_join_actual_execution_pending=True,
                  original_numerical_or_Owner_predicates_replaced=False)
    (a.output / 'report.json').write_bytes(m.encoded(result))
    print(json.dumps(dict(status=result['status'], positive=4, rejected=33,
                          complete_report_sha256=m.sha(m.encoded(result)))))


if __name__ == '__main__':
    main()
