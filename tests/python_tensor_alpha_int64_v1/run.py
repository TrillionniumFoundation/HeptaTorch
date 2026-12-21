"""Rebuild the client and replay complete alpha/int64 records without native execution."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import signal
import stat
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
IMAGE = {'bytes': 14000128, 'sha256': '617691f0970840ea249982bb3289cc8dd2877e2c337380bcdc4d7bbb5762cbaf'}


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2) + '\n').encode()


def save(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())


def identity(path):
    info = path.lstat()
    assert stat.S_ISREG(info.st_mode) and not path.is_symlink()
    return {'physical': [info.st_dev, info.st_ino, info.st_mode, info.st_nlink,
                         info.st_size, info.st_mtime_ns, info.st_ctime_ns],
            **pin(path.read_bytes())}


def child(output, name, argv):
    control = output / 'processes' / name
    control.mkdir(parents=True, exist_ok=False)
    request = {'argv': argv, 'cwd': str(HERE), 'timeout_seconds': 120,
               'stdin': 'DEVNULL', 'automatic_retry': False}
    save(control / 'request.json', encoded(request))
    started = time.monotonic()
    timed_out = False
    with (control / 'stdout.bin').open('xb') as so, (control / 'stderr.bin').open('xb') as se:
        process = subprocess.Popen(argv, cwd=HERE, stdin=subprocess.DEVNULL,
                                   stdout=so, stderr=se, start_new_session=True)
        try:
            code = process.wait(timeout=120)
        except subprocess.TimeoutExpired:
            timed_out = True
            os.killpg(process.pid, signal.SIGKILL)
            code = process.wait()
        so.flush()
        se.flush()
        os.fsync(so.fileno())
        os.fsync(se.fileno())
    terminal = {**request, 'elapsed_seconds': time.monotonic() - started,
                'exit_code': code, 'timed_out': timed_out,
                'stdout': pin((control / 'stdout.bin').read_bytes()),
                'stderr': pin((control / 'stderr.bin').read_bytes()),
                'stdout_EOF': True, 'stderr_EOF': True}
    save(control / 'terminal.json', encoded(terminal))
    assert code == 0 and not timed_out and terminal['stderr']['bytes'] == 0, (name, terminal)
    return terminal


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    output = args.output.resolve()
    assert output != HERE and HERE not in output.parents
    output.mkdir(parents=True, exist_ok=False)
    paths = sorted(p for p in HERE.rglob('*') if p.is_file())
    before = {str(p): identity(p) for p in paths}
    expected = json.loads((HERE / 'public-inputs.json').read_bytes())
    for row in expected:
        path = HERE / row['path']
        assert pin(path.read_bytes()) == {key: row[key] for key in ('bytes', 'sha256')}
    interpreter = identity(Path(sys.executable).resolve())
    prefix = [sys.executable, '-I', '-S', '-B']
    started = time.monotonic()
    restored = output / 'restored'
    actual = restored / 'originals'
    processes = []
    processes.append(child(output, 'restore', prefix + [str(HERE / 'restore.py'), '--output', str(restored)]))
    processes.append(child(output, 'materialize', prefix + [str(HERE / 'source/materialize.py'), '--output', str(output / 'materialized')]))
    processes.append(child(output, 'wire-replay', prefix + [str(HERE / 'source/verify_records.py'), '--root', str(actual), '--output', str(output / 'wire-replay')]))
    processes.append(child(output, 'Torch-comparison', prefix + [str(HERE / 'source/compare_torch.py'), '--root', str(actual), '--reference', str(actual / 'torch-reference-v1/restored-originals/actual-v1'), '--output', str(output / 'Torch-comparison')]))
    restored_report = json.loads((restored / 'report.json').read_bytes())
    source = json.loads((output / 'materialized/report.json').read_bytes())
    wire = json.loads((output / 'wire-replay/report.json').read_bytes())
    comparison = json.loads((output / 'Torch-comparison/report.json').read_bytes())
    assert source['whole_inverse_to_neg83fed'] and source['modules'] == 11
    assert source['changed_modules'] == 2 and source['other_nine_modules_unchanged']
    assert source['neg_and_other_three_named_methods_unchanged']
    assert (wire['groups'], wire['sessions'], wire['frames']) == (13, 489, 12813)
    assert wire['original_failures_preserved'] and wire['whole_requests_equal']
    assert (comparison['passed_cases'], comparison['checks'], comparison['tensor_observations']) == (68, 1590, 126)
    assert comparison['failed_fields_or_words'] == 0 and comparison['image'] == IMAGE
    groups = [actual / name / 'actual' for name in ('candidate-actual-v5', 'default-candidate-v5', 'extras-candidate-v5')]
    reports = [json.loads((group / 'report.json').read_bytes()) for group in groups]
    assert [(r['cases'], r['passed_cases'], r['controls'], r['passed_controls']) for r in reports] == [(36, 36, 20, 19), (18, 18, 8, 8), (14, 14, 1, 1)]
    assert reports[0]['status'] == 'FAIL' and reports[0]['failures'] == ['integer_broadcast_failure']
    assert reports[1]['status'] == reports[2]['status'] == 'PASS'
    assert sum(r['sessions'] for r in reports) == 98 and sum(r['frames'] for r in reports) == 2910
    corrected = json.loads((groups[2] / 'controls-result.json').read_bytes())
    assert len(corrected) == 1 and corrected[0]['status'] == 'PASS' and corrected[0]['native_status'] == 2
    materialized = output / 'materialized/bindings/python/heptatorch'
    for group in groups:
        assert {p.name: p.read_bytes() for p in (group / 'executed-source/bindings').glob('*.py')} == {p.name: p.read_bytes() for p in materialized.glob('*.py')}
    for name in ('_tensor.py', '_functional_binary.py'):
        assert (materialized / name).read_bytes() == (HERE / 'production' / name).read_bytes()
    assert before == {str(p): identity(p) for p in paths}
    assert identity(Path(sys.executable).resolve()) == interpreter
    save(output / 'public-input-identities.json', encoded(before))
    report = {'status': 'PASS_BOUNDED_SOURCE_AND_COMPLETE_RECORD_REPLAY',
              'elapsed_seconds': time.monotonic() - started,
              'restored_files': restored_report['files'], 'restored_bytes': restored_report['bytes'],
              'source_modules': 11, 'changed_source_modules': 2,
              'whole_inverse_to_neg83fed': True,
              'historical_sessions': 391, 'historical_frames': 9903,
              'final_recorded_sessions': 98, 'final_recorded_frames': 2910,
              'all_sessions': 489, 'all_frames': 12813,
              'fixed_Torch_positive_cases': 68, 'positive_cases_matched': 68,
              'tensor_observations': 126, 'comparison_checks': 1590,
              'differences': 0, 'final_boundary_controls_passed': 28,
              'original_wrong_status7_control_still_failed': True,
              'independent_status2_control_passed': True,
              'all_historical_failures_preserved': True,
              'recorded_image': IMAGE, 'public_inputs_physically_unchanged': True,
              'interpreter': interpreter, 'processes': processes,
              'native_executed': False, 'Torch_executed': False,
              'source33_qualified': False, 'original35_qualified': False,
              'default_promoted': False, 'full_rewrite_complete': False}
    save(output / 'report.json', encoded(report))
    print(json.dumps({key: value for key, value in report.items() if key not in ('processes', 'interpreter')}, sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
