#!/usr/bin/env python3
"""Capture both named-SGD populations and the unchanged SGD regressions."""
import argparse
from pathlib import Path
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
BASE_SHA = '6ca4eb49ca8245fd5a1c7c22095b808cc4e7f361f65095f22b6f5eae890515f5'
CANDIDATE_SHA = '5fd93123a50f0efb2c9aa6201c0fb1195960661552059e9f82d8bdfee79c6dee'
IMAGE_SHA = 'b7c2cf460eacb4fdfdcc75809bb54c5baf2a268bb0eba57a14f989700c9818b6'


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ('base', 'candidate', 'native-build', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    sys.path.insert(0, str(REPO / 'tests/integrated_compat_r53_v1'))
    import common as C
    import verify as V
    C.need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,
           'use unoptimized Python -I -S -B')
    output = args.output.resolve()
    C.need(not output.exists(), 'fresh complete comparison output')
    frozen, plans = C.frozen_inputs()
    page = C.page_module(frozen)
    binary = args.native_build.resolve() / 'heptatorch'
    build = binary.parent / 'build.json'
    names = ('qualify.py', 'run.py', 'cases.py', 'oracle.py', 'EXPECTED.json', 'FROZEN_INPUTS.json')
    bound = {str(HERE / name): C.file_pin(HERE / name) for name in names}
    selected = {}
    for label, root, sha in (('baseline', args.base.resolve(), BASE_SHA),
                             ('candidate', args.candidate.resolve(), CANDIDATE_SHA)):
        custody = V.build(root / 'candidate', root / 'SOURCE_INDEX.json', sha, binary, IMAGE_SHA, build, frozen)
        selected[label] = (root, sha, custody)
        bound.update(custody['bound_inputs'])
        bound.update(custody['build_artifacts'])
    output.mkdir(parents=True)
    for name in names:
        (output / ('CONTROLLER-' + name)).write_bytes((HERE / name).read_bytes())
    rows = []
    report = {'schema': 'heptatorch.sgd-named-parameters.comparison.r54.v1', 'status': 'RUNNING',
              'source_indices': {label: item[2]['source_index'] for label, item in selected.items()},
              'native': selected['candidate'][2]['native'], 'groups': rows,
              'named_cases_per_client': 56, 'original_sgd_cases_per_client': 26,
              'planned_native_processes': 276, 'full_SOURCE_admission_performed': False,
              'full_pytorch_rewrite_complete': False, 'started_ns': time.time_ns()}
    C.write(output / 'REPORT.json', report)
    for label, (root, sha, custody) in selected.items():
        for role in frozen['roles']:
            name = label + '-' + role
            row = {'label': label, 'role': role, 'total': 56, 'status': 'FAIL'}
            try:
                command = [sys.executable, '-I', '-S', '-B', str(HERE / 'run.py'), '--mode', 'native',
                           '--candidate', str(root / 'candidate'), '--source-index', str(root / 'SOURCE_INDEX.json'),
                           '--source-index-sha256', sha, '--binary', str(binary), '--expected-sha256', IMAGE_SHA,
                           '--build-report', str(build), '--role', role, '--output', str(output / name)]
                process = C.child(command, output, name, 600)
                raw = (output / name / 'REPORT.json').read_bytes()
                result = C.read(output / name / 'REPORT.json')
                C.need(result['total'] == len(result['cases']) == 56 and result['role'] == role
                       and result['native'] == custody['native'] and result['source_index'] == custody['source_index']
                       and result['all_inputs_unchanged'], 'complete fixed exact-image named-SGD group')
                traces = []
                for case in result['cases']:
                    path = output / name / (case['case']['name'] + '.json')
                    C.need(C.read(path) == case, 'complete individual named-SGD case')
                    trace = C.trace_record(page, output / name / case['case']['name'], custody['native'])
                    C.need(trace == case['transport'], 'entire raw native transport readback')
                    traces.append(trace)
                C.need(process['started'] and process['stdout_EOF'] and process['stderr_EOF']
                       and process['stderr']['bytes'] == 0 and not process['timed_out']
                       and process['exit_code'] == (0 if result['status'] == 'PASS' else 1),
                       'actual complete child termination, including retained baseline failures')
                row.update(status=result['status'], passed=result['passed'], process=process,
                           report=C.pin(raw), complete_capture=True, transports=traces,
                           native_frame_pairs=sum(t['completed_frames'] for t in traces))
            except BaseException:
                row['error'] = traceback.format_exc()
            rows.append(row)
            C.write(output / 'REPORT.json', report)
            print(C.json_bytes({k: row.get(k) for k in ('label', 'role', 'status', 'passed', 'total')}).decode(), flush=True)
    spec = next(item for item in frozen['suites'] if item['name'] == 'sgd26')
    root, sha, custody = selected['candidate']
    for role in frozen['roles']:
        name = 'regression-' + role
        row = {'label': 'regression', 'role': role, 'total': 26, 'status': 'FAIL'}
        try:
            command = [sys.executable, '-I', '-S', '-B', str(REPO / spec['runner']),
                       '--client', str(root / 'candidate' / role), '--binary', str(binary),
                       '--expected-sha256', IMAGE_SHA, '--output', str(output / name), '--label', 'named-sgd-r54']
            process = C.child(command, output, name, 600)
            client = {path.removeprefix(role + '/'): identity for path, identity in custody['files'].items()
                      if path.startswith(role + '/')}
            result = V.suite(output / name, spec, plans['sgd26'], client, custody['native'], frozen, page)
            row.update(result)
            row.update(process=process, complete_capture=len(result['native_processes']) == 26,
                       native_frame_pairs=result['capture_frames'])
            if process['status'] != 'PASS':
                row['status'] = 'FAIL'
        except BaseException:
            row['error'] = traceback.format_exc()
        rows.append(row)
        C.write(output / 'REPORT.json', report)
        print(C.json_bytes({k: row.get(k) for k in ('label', 'role', 'status', 'passed', 'total')}).decode(), flush=True)
    changed = C.unchanged(bound)
    success = not changed and len(rows) == 6 and all(row.get('complete_capture') for row in rows)
    success = success and all(row['status'] == 'PASS' for row in rows if row['label'] != 'baseline')
    report.update(status='PASS_FINITE_COMPARISON' if success else 'FAIL', finished_ns=time.time_ns(),
                  all_inputs_unchanged=not changed, changed_inputs=changed,
                  baseline_passed=sum(row.get('passed', 0) for row in rows if row['label'] == 'baseline'),
                  candidate_passed=sum(row.get('passed', 0) for row in rows if row['label'] == 'candidate'),
                  regression_passed=sum(row.get('passed', 0) for row in rows if row['label'] == 'regression'),
                  native_processes=sum(len(row.get('transports', row.get('native_processes', []))) for row in rows),
                  native_frame_pairs=sum(row.get('native_frame_pairs', 0) for row in rows),
                  inputs=bound, original_sgd_runner_and_plan_unchanged=True,
                  fresh_cold_build_performed=False, full_optimizer_contract_qualified=False)
    C.write(output / 'REPORT.json', report)
    print(C.json_bytes({k: report[k] for k in ('status', 'baseline_passed', 'candidate_passed',
                      'regression_passed', 'native_processes', 'native_frame_pairs')}).decode(), flush=True)
    return 0 if success else 1


if __name__ == '__main__':
    raise SystemExit(main())
