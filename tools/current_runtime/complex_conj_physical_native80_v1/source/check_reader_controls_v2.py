"""Four recorded-file rejection checks; never starts a native or Torch process."""
from pathlib import Path
import hashlib
import json
import shutil
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]

def enc(v):
    return (json.dumps(v, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def snapshot(path):
    return {str(p.relative_to(path)):pin(p.read_bytes()) for p in sorted(path.rglob('*')) if p.is_file()}

def write(path, value):
    path.write_bytes(enc(value))

def main():
    out = ROOT / 'reader-controls-v2'
    out.mkdir(exist_ok=False)
    source_before = snapshot(ROOT / 'actual-v1')
    inputs_before = snapshot(ROOT / 'inputs')
    first_id = json.loads((ROOT / 'inputs/fixture.json').read_text())['cases'][0]['id']
    results = []
    for name in ['missing-terminal', 'observation-not-in-replies', 'consistent-truncated-transcript', 'substitute-binding-pin-manifest']:
        scope = out / name; scope.mkdir()
        capture = scope / 'capture'; shutil.copytree(ROOT / 'actual-v1', capture)
        inputs = ROOT / 'inputs'
        case_path = capture / first_id / 'case.json'
        trdir = capture / first_id / 'transport'
        changed = []
        if name == 'missing-terminal':
            path = trdir / 'transport.json'
            changed.append(dict(path=str(path.relative_to(capture)), before=pin(path.read_bytes()), after=None))
            path.unlink()
            expected = ['FileNotFoundError', 'transport.json']
        elif name == 'observation-not-in-replies':
            case = json.loads(case_path.read_text())
            raw = bytearray.fromhex(case['output']['raw_hex']); raw[0] ^= 1
            case['output']['raw_hex'] = raw.hex()
            before = pin(case_path.read_bytes()); write(case_path, case)
            changed.append(dict(path=str(case_path.relative_to(capture)), before=before, after=pin(case_path.read_bytes())))
            report_path = capture / 'report.json'; report = json.loads(report_path.read_text())
            report['observations'][0] = case
            before = pin(report_path.read_bytes()); write(report_path, report)
            changed.append(dict(path='report.json', before=before, after=pin(report_path.read_bytes())))
            expected = ['AssertionError', 'complete saved case differs from frozen-code replay']
        elif name == 'consistent-truncated-transcript':
            terminal = json.loads((trdir / 'transport.json').read_text())
            frames = [json.loads(line) for line in (trdir / 'frames.jsonl').read_text().splitlines()]
            last = frames.pop()
            for filename, key in [('requests.frames.bin','request'), ('responses.frames.bin','response')]:
                path = trdir / filename; before = pin(path.read_bytes())
                path.write_bytes(path.read_bytes()[:-last[key]['bytes']])
                terminal[filename] = pin(path.read_bytes())
                changed.append(dict(path=str(path.relative_to(capture)), before=before, after=terminal[filename]))
            path = trdir / 'frames.jsonl'; before = pin(path.read_bytes())
            path.write_text(''.join(json.dumps(row, sort_keys=True, allow_nan=False)+'\n' for row in frames))
            terminal['frames.jsonl'] = pin(path.read_bytes())
            changed.append(dict(path=str(path.relative_to(capture)), before=before, after=terminal['frames.jsonl']))
            terminal['attempted_frames'] -= 1; terminal['completed_frames'] -= 1
            path = trdir / 'transport.json'; before = pin(path.read_bytes()); write(path, terminal)
            changed.append(dict(path=str(path.relative_to(capture)), before=before, after=pin(path.read_bytes())))
            case = json.loads(case_path.read_text()); case['transport'] = terminal
            before = pin(case_path.read_bytes()); write(case_path, case)
            changed.append(dict(path=str(case_path.relative_to(capture)), before=before, after=pin(case_path.read_bytes())))
            report_path = capture / 'report.json'; report = json.loads(report_path.read_text())
            report['observations'][0] = case
            before = pin(report_path.read_bytes()); write(report_path, report)
            changed.append(dict(path='report.json', before=before, after=pin(report_path.read_bytes())))
            expected = ['AssertionError', 'saved transcript replay aborted']
        else:
            inputs = scope / 'inputs'; shutil.copytree(ROOT / 'inputs', inputs)
            path = inputs / 'binding-pins.json'; before = pin(path.read_bytes())
            pins = json.loads(path.read_text()); pins['_native.py']['sha256'] = '0'*64
            write(path, pins)
            changed.append(dict(path='inputs/binding-pins.json', before=before, after=pin(path.read_bytes())))
            expected = ['AssertionError', 'binding-pins.json']
        argv = [sys.executable, '-I', '-S', '-B', str(ROOT / 'source/verify_native80_v2.py'),
                '--capture', str(capture), '--inputs', str(inputs),
                '--worker', str(ROOT / 'source/capture-native-v4.py'), '--output', str(scope / 'replay')]
        write(scope / 'request.json', dict(argv=argv, timeout_seconds=300, changed=changed,
                                          native_execution=False, torch_execution=False))
        started = time.monotonic()
        with (scope / 'stdout.bin').open('xb') as stdout, (scope / 'stderr.bin').open('xb') as stderr:
            child = subprocess.run(argv, cwd=ROOT, stdin=subprocess.DEVNULL, stdout=stdout, stderr=stderr, timeout=300)
        terminal = dict(exit_code=child.returncode, elapsed_seconds=time.monotonic()-started,
                        stdout_eof=True, stderr_eof=True, stdout=pin((scope / 'stdout.bin').read_bytes()),
                        stderr=pin((scope / 'stderr.bin').read_bytes()))
        write(scope / 'terminal.json', terminal)
        error = (scope / 'stderr.bin').read_text()
        failure_cases = sorted((scope / 'replay/case-replay').glob('*/case.json')) if (scope / 'replay/case-replay').exists() else []
        error += ''.join(path.read_text() for path in failure_cases)
        assert child.returncode == 1 and all(value in error for value in expected), (name, error)
        assert not (scope / 'replay/report.json').exists()
        results.append(dict(name=name, status='EXPECTED_REJECTION', changed=changed,
                            expected_diagnostics=expected, terminal=terminal))
    assert snapshot(ROOT / 'actual-v1') == source_before
    assert snapshot(ROOT / 'inputs') == inputs_before
    report = dict(schema='heptatorch.conj.saved-reader-controls.v1', status='PASS', controls=results,
                  positive_capture_unchanged=True, original_inputs_unchanged=True,
                  native_processes_started=0, torch_processes_started=0,
                  source33_qualified=False, original35_qualified=False, default_changed=False)
    write(out / 'report.json', report)
    print(json.dumps(dict(status='PASS', controls=len(results), report=pin((out / 'report.json').read_bytes())), sort_keys=True))
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
