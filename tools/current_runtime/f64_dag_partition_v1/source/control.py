"""Run a bounded foreground build/check and retain its complete terminal streams."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--output', type=Path, required=True)
    ap.add_argument('--cwd', type=Path, required=True)
    ap.add_argument('--timeout', type=int, required=True)
    ap.add_argument('argv', nargs=argparse.REMAINDER)
    a = ap.parse_args()
    argv = a.argv[1:] if a.argv[:1] == ['--'] else a.argv
    assert argv and a.timeout > 0
    a.output.mkdir(parents=True, exist_ok=False)
    def save(name, value):
        with (a.output / name).open('xb') as f:
            f.write((json.dumps(value, sort_keys=True, indent=2) + '\n').encode())
            f.flush()
            os.fsync(f.fileno())
    def pin(path):
        b = path.read_bytes()
        return {'bytes': len(b), 'sha256': hashlib.sha256(b).hexdigest()}
    save('request.json', {'argv': argv, 'cwd': str(a.cwd), 'timeout_seconds': a.timeout, 'stdin_bytes': 0})
    started = time.monotonic()
    timed_out = False
    with (a.output / 'stdout.bin').open('xb') as so, (a.output / 'stderr.bin').open('xb') as se:
        child = subprocess.Popen(argv, cwd=a.cwd, stdin=subprocess.DEVNULL, stdout=so, stderr=se, start_new_session=True)
        try:
            code = child.wait(timeout=a.timeout)
        except subprocess.TimeoutExpired:
            timed_out = True
            os.killpg(child.pid, signal.SIGKILL)
            code = child.wait()
        so.flush()
        se.flush()
        os.fsync(so.fileno())
        os.fsync(se.fileno())
    terminal = {'exit_code': code, 'timed_out': timed_out,
                'elapsed_seconds': time.monotonic() - started,
                'stdout': pin(a.output / 'stdout.bin'), 'stderr': pin(a.output / 'stderr.bin'),
                'stdout_EOF': True, 'stderr_EOF': True}
    save('terminal.json', terminal)
    print(json.dumps(terminal), flush=True)
    print((a.output / 'stdout.bin').read_text(errors='replace'), flush=True)
    if code or timed_out:
        print((a.output / 'stderr.bin').read_text(errors='replace'), file=sys.stderr, flush=True)
    return code or (1 if timed_out else 0)

if __name__ == '__main__':
    sys.exit(main())
