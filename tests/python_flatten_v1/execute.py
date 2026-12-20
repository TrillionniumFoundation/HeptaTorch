"""Retain a bounded, complete actual run of the shape/view client suite."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import signal
import subprocess
import sys
import time


def pin(path):
    raw = path.read_bytes()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--binary', required=True, type=Path)
    p.add_argument('--sha256', required=True)
    p.add_argument('--output', required=True, type=Path)
    args = p.parse_args()
    root = Path(__file__).resolve().parent
    args.output.mkdir(parents=True, exist_ok=False)
    argv = [sys.executable, '-I', '-S', '-B', str(root / 'run_native.py'),
            '--binary', str(args.binary.resolve()), '--sha256', args.sha256,
            '--output', str(args.output.resolve() / 'actual')]
    request = dict(argv=argv, cwd=str(root), timeout_seconds=1200,
                   native=pin(args.binary), runner=pin(root / 'run_native.py'),
                   controller=pin(Path(__file__)), python=pin(Path(sys.executable)),
                   platform=list(os.uname()), python_version=sys.version,
                   old_physical_qualification_transferred=False)
    assert request['native']['sha256'] == args.sha256
    (args.output / 'request.json').write_text(json.dumps(request, sort_keys=True, indent=2) + '\n')
    started = time.monotonic()
    timed_out = False
    with (args.output / 'stdout.bin').open('xb') as stdout, (args.output / 'stderr.bin').open('xb') as stderr:
        child = subprocess.Popen(argv, cwd=root, stdin=subprocess.DEVNULL,
                                 stdout=stdout, stderr=stderr, start_new_session=True)
        try:
            code = child.wait(timeout=1200)
        except subprocess.TimeoutExpired:
            timed_out = True
            os.killpg(child.pid, signal.SIGKILL)
            code = child.wait(timeout=30)
    terminal = dict(exit_code=code, timed_out=timed_out, elapsed_seconds=time.monotonic() - started,
                    stdout=pin(args.output / 'stdout.bin'), stderr=pin(args.output / 'stderr.bin'),
                    native_after=pin(args.binary), runner_after=pin(root / 'run_native.py'),
                    controller_after=pin(Path(__file__)), process_stopped=child.poll() is not None)
    assert terminal['native_after'] == request['native']
    assert terminal['runner_after'] == request['runner']
    assert terminal['controller_after'] == request['controller']
    (args.output / 'terminal.json').write_text(json.dumps(terminal, sort_keys=True, indent=2) + '\n')
    report = args.output / 'actual/report.json'
    if report.exists():
        result = json.loads(report.read_text())
        print(json.dumps({k: result[k] for k in ('status', 'passed', 'total')}, sort_keys=True))
        print(json.dumps(dict(failures=[r['name'] for r in result['cases'] if r['status'] != 'PASS']), sort_keys=True))
    print(json.dumps(terminal, sort_keys=True))
    return code if code >= 0 else 1


if __name__ == '__main__':
    raise SystemExit(main())
