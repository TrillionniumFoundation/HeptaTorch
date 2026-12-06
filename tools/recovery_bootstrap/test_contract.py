#!/usr/bin/env python3
"""Exercise the real bootstrap CLI with independent workflow mutations."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repository', type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    repo, out = args.repository.absolute(), args.output.absolute()
    out.mkdir(parents=True, exist_ok=False)
    driver = repo / 'tools/recovery_bootstrap/run.py'
    contract_path = driver.with_name('bootstrap-steps.json')
    contract = json.loads(contract_path.read_bytes())
    original = (repo / '.github/workflows/current-runtime.yml').read_bytes()
    spans = []
    for row in contract['steps']:
        marker = ('      - name: ' + row['name'] + '\n').encode()
        assert original.count(marker) == 1
        start = original.index(marker)
        end = start + row['step_bytes']
        block = original[start:end]
        assert sha(block) == row['step_sha256']
        spans.append((start, end, block))
    assert [start for start, _, _ in spans] == sorted(start for start, _, _ in spans)

    unrelated = (b'      - name: Unrelated maintenance\n'
                 b'        run: |\n'
                 b'          printf "unrelated maintenance\\n"\n\n')
    cases = [
        ('current-workflow', original, True, ''),
        ('workflow-display-name', original.replace(b'name: Current HIA Runtime\n',
                                                 b'name: A different display name\n', 1), True, ''),
        ('new-step-before-bootstrap', original[:spans[0][0]] + unrelated + original[spans[0][0]:], True, ''),
        ('new-step-between-bootstrap', original[:spans[1][0]] + unrelated + original[spans[1][0]:], True, ''),
        ('new-step-after-bootstrap', original[:spans[-1][1]] + b'\n' + unrelated + original[spans[-1][1]:], True, ''),
        ('empty-yaml-separators', original.replace(b'\n\n      - name:', b'\n\n\n      - name:'), True, ''),
        ('same-name-in-unrelated-shell', original +
         b'\n  unrelated:\n    runs-on: ubuntu-24.04\n    steps:\n'
         b'      - name: A literal shell string\n        run: |\n          cat <<\'TEXT\'\n' +
         ('          - name: ' + contract['steps'][0]['name'] + '\n').encode() +
         b'          TEXT\n', True, ''),
    ]
    for i, (start, end, block) in enumerate(spans):
        name = contract['steps'][i]['name']
        cases.extend([
            ('changed-command-' + str(i), original[:end] + b'          false\n' + original[end:],
             False, 'bootstrap step bytes differ:'),
            ('changed-metadata-' + str(i), original[:start] +
             block.replace(b'        run: |\n', b'        if: always()\n        run: |\n', 1) + original[end:],
             False, 'bootstrap step bytes differ:'),
            ('renamed-step-' + str(i), original[:start] +
             block.replace(name.encode(), ('Changed ' + name).encode(), 1) + original[end:],
             False, 'bootstrap step missing or duplicated:'),
            ('missing-step-' + str(i), original[:start] + original[end:],
             False, 'bootstrap step missing or duplicated:'),
            ('duplicated-step-' + str(i), original[:end] + b'\n' + block + original[end:],
             False, 'bootstrap step missing or duplicated:'),
        ])
    for i in range(len(spans) - 1):
        a, b, left = spans[i]
        c, d, right = spans[i + 1]
        cases.append(('adjacent-reorder-' + str(i), original[:a] + right + original[b:c] + left + original[d:],
                      False, 'bootstrap step order differs'))

    rows = []

    def execute(label, raw, accepted, error, selected_driver=driver, symlink=False):
        home = out / label
        home.mkdir()
        workflow = home / 'repository/.github/workflows/current-runtime.yml'
        workflow.parent.mkdir(parents=True)
        if symlink:
            target = home / 'workflow-original.yml'
            target.write_bytes(raw)
            workflow.symlink_to(target)
        else:
            workflow.write_bytes(raw)
        # Negative controls enter the actual compiler phase and must fail
        # before even its first Git/source-head subprocess. Positive source
        # admissions use the explicitly source-only phase.
        phase = 'bootstrap-contract' if accepted else 'compiler'
        command = [sys.executable, '-I', '-S', '-B', str(selected_driver),
                   '--repository', str(home / 'repository'), '--output', str(home / 'result'),
                   '--python', sys.executable, '--phase', phase]
        process = subprocess.run(command, capture_output=True, timeout=30)
        (home / 'stdout').write_bytes(process.stdout)
        (home / 'stderr').write_bytes(process.stderr)
        report_path = home / ('result/phase-' + phase + '/phase.json')
        report = json.loads(report_path.read_bytes())
        assert report['processes'] == [], (label, 'an unadmitted workflow started a subprocess')
        if accepted:
            assert process.returncode == 0 and report['status'] == 'PASS_PHASE_ONLY', (label, report)
            result = report['result']
            assert result['all_eight_step_records_match'] and len(result['steps']) == 8
            assert result['native_toolchain_built'] is False and result['native_cases_executed'] == 0
            assert result['surrounding_workflow_steps_executed'] is False
            assert [r['step_sha256'] for r in result['steps']] == [r['step_sha256'] for r in contract['steps']]
        else:
            assert process.returncode != 0 and report['status'] == 'FAIL', (label, report)
            assert error in report['error'], (label, report['error'], error)
        rows.append({'case': label, 'expected_admitted': accepted, 'exit_code': process.returncode,
                     'phase_status': report['status'], 'processes_started': len(report['processes']),
                     'workflow_sha256': sha(raw), 'stdout_sha256': sha(process.stdout),
                     'stderr_sha256': sha(process.stderr), 'report_sha256': sha(report_path.read_bytes())})

    for case in cases:
        execute(*case)
    altered = out / 'altered-driver'
    altered.mkdir()
    shutil.copyfile(driver, altered / 'run.py')
    (altered / 'bootstrap-steps.json').write_bytes(contract_path.read_bytes() + b'\n')
    execute('contract-file-tampered', original, False, 'bootstrap step contract changed;',
            selected_driver=altered / 'run.py')
    execute('symlink-workflow', original, False, 'regular artifact required:', symlink=True)
    result = {'schema': 'heptatorch.recovery-bootstrap-contract-controls.v1', 'status': 'PASS',
              'driver_sha256': sha(driver.read_bytes()), 'contract_sha256': sha(contract_path.read_bytes()),
              'actual_cli_cases': len(rows), 'positive_cases': sum(r['expected_admitted'] for r in rows),
              'negative_cases': sum(not r['expected_admitted'] for r in rows),
              'all_negative_cases_stopped_before_subprocess': True, 'cases': rows}
    (out / 'report.json').write_text(json.dumps(result, indent=2, sort_keys=True) + '\n')
    print(json.dumps({k: v for k, v in result.items() if k != 'cases'}, sort_keys=True))


if __name__ == '__main__':
    main()
