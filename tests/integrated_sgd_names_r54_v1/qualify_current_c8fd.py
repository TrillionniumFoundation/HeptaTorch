#!/usr/bin/env python3
"""Capture the original 276 SGD cases with separate baseline/current cold-build custody."""
import argparse
from pathlib import Path
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
BASE_SHA = '6ca4eb49ca8245fd5a1c7c22095b808cc4e7f361f65095f22b6f5eae890515f5'
CANDIDATE_SHA = 'c8fd9ba14e923944698af07fe164892645bd7074c628b1cf19a483e5ead4e98a'
BASE_IMAGE_SHA = 'b7c2cf460eacb4fdfdcc75809bb54c5baf2a268bb0eba57a14f989700c9818b6'
CANDIDATE_IMAGE_SHA = 'a49e2c93863ab5064ffb00fb79996594ba371b588fdf745559507254f618c0ef'
ORIGINAL_QUALIFIER = {'bytes': 8126, 'sha256': '14d60e57bda8935fe03dc33132847bfd0e4fc14e9900c51b28c4bbc319a7d97f'}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ('base', 'candidate', 'base-native-build', 'native-build', 'output'):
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
    native_builds = {'baseline': args.base_native_build.resolve(), 'candidate': args.native_build.resolve()}
    names = ('qualify.py', 'run.py', 'cases.py', 'oracle.py', 'EXPECTED.json', 'FROZEN_INPUTS.json')
    bound = {str(HERE / name): C.file_pin(HERE / name) for name in names}
    C.need(bound[str(HERE / 'qualify.py')] == ORIGINAL_QUALIFIER, 'complete original qualifier remains unchanged')
    bound[str(Path(__file__).resolve())] = C.file_pin(Path(__file__).resolve())
    selected = {}
    for label, root, sha, image_sha in (('baseline', args.base.resolve(), BASE_SHA, BASE_IMAGE_SHA),
                                        ('candidate', args.candidate.resolve(), CANDIDATE_SHA, CANDIDATE_IMAGE_SHA)):
        binary = native_builds[label] / 'heptatorch'
        build = native_builds[label] / 'build.json'
        custody = V.build(root / 'candidate', root / 'SOURCE_INDEX.json', sha, binary, image_sha, build, frozen)
        selected[label] = (root, sha, binary, build, image_sha, custody)
        for collection in (custody['bound_inputs'], custody['build_artifacts']):
            for path, identity in collection.items():
                C.need(path not in bound or bound[path] == identity, 'conflicting baseline/current input identity: ' + path)
                bound[path] = identity
    output.mkdir(parents=True)
    for name in names:
        (output / ('CONTROLLER-' + name)).write_bytes((HERE / name).read_bytes())
    (output / 'CONTROLLER-DUAL_CUSTODY.py').write_bytes(Path(__file__).read_bytes())
    for label, item in selected.items():
        C.write(output / ('CUSTODY-' + label + '.json'), item[-1])
    rows = []
    report = {'schema': 'heptatorch.sgd-named-parameters.dual-custody-comparison.r54.c8fd.v1', 'status': 'RUNNING',
              'source_indices': {label: item[-1]['source_index'] for label, item in selected.items()},
              'native': selected['candidate'][-1]['native'],
              'native_images': {label: item[-1]['native'] for label, item in selected.items()},
              'build_reports': {label: item[-1]['build_report'] for label, item in selected.items()},
              'complete_custody_files': {label: C.file_pin(output / ('CUSTODY-' + label + '.json')) for label in selected},
              'same_native_image_comparison': False, 'original_qualifier': ORIGINAL_QUALIFIER,
              'groups': rows,
              'named_cases_per_client': 56, 'original_sgd_cases_per_client': 26,
              'planned_native_processes': 276, 'full_SOURCE_admission_performed': False,
              'full_pytorch_rewrite_complete': False, 'started_ns': time.time_ns()}
    C.write(output / 'REPORT.json', report)
    for label, (root, sha, binary, build, image_sha, custody) in selected.items():
        for role in frozen['roles']:
            name = label + '-' + role
            row = {'label': label, 'role': role, 'total': 56, 'status': 'FAIL'}
            try:
                command = [sys.executable, '-I', '-S', '-B', str(HERE / 'run.py'), '--mode', 'native',
                           '--candidate', str(root / 'candidate'), '--source-index', str(root / 'SOURCE_INDEX.json'),
                           '--source-index-sha256', sha, '--binary', str(binary), '--expected-sha256', image_sha,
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
    root, sha, binary, build, image_sha, custody = selected['candidate']
    for role in frozen['roles']:
        name = 'regression-' + role
        row = {'label': 'regression', 'role': role, 'total': 26, 'status': 'FAIL'}
        try:
            command = [sys.executable, '-I', '-S', '-B', str(REPO / spec['runner']),
                       '--client', str(root / 'candidate' / role), '--binary', str(binary),
                       '--expected-sha256', image_sha, '--output', str(output / name), '--label', 'named-sgd-r54']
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
