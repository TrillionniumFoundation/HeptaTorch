"""Retain complete streams and termination evidence for one local command."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time


def pin(path):
    raw = path.read_bytes()
    st = path.stat()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                device=st.st_dev, inode=st.st_ino, mode=st.st_mode,
                links=st.st_nlink, mtime_ns=st.st_mtime_ns, ctime_ns=st.st_ctime_ns)


def save(path, value):
    with path.open('x') as stream:
        stream.write(json.dumps(value, indent=2, sort_keys=True) + '\n')


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--cwd', required=True, type=Path)
    parser.add_argument('--timeout', type=int, default=1200)
    parser.add_argument('command', nargs=argparse.REMAINDER)
    args = parser.parse_args()
    command = args.command[1:] if args.command[:1] == ['--'] else args.command
    assert command and 0 < args.timeout <= 1200
    args.output.mkdir(parents=True, exist_ok=False)
    inputs = {str(Path(path).resolve()): pin(Path(path)) for path in command if Path(path).is_file()}
    inputs[str(Path(__file__).resolve())] = pin(Path(__file__))
    save(args.output / 'request.json', dict(command=command, cwd=str(args.cwd.resolve()),
         timeout_seconds=args.timeout, inputs=inputs, python=sys.version, platform=list(os.uname())))
    started = time.monotonic()
    timed_out = False
    with (args.output / 'stdout.bin').open('xb') as stdout, (args.output / 'stderr.bin').open('xb') as stderr:
        child = subprocess.Popen(command, cwd=args.cwd, stdin=subprocess.DEVNULL,
                                 stdout=stdout, stderr=stderr, start_new_session=True)
        try:
            code = child.wait(timeout=args.timeout)
        except subprocess.TimeoutExpired:
            timed_out = True
            os.killpg(child.pid, signal.SIGKILL)
            code = child.wait(timeout=30)
    terminal = dict(exit_code=code, timed_out=timed_out, process_stopped=child.poll() is not None,
                    elapsed_seconds=time.monotonic()-started, inputs_after={path: pin(Path(path)) for path in inputs},
                    stdout=pin(args.output / 'stdout.bin'), stderr=pin(args.output / 'stderr.bin'))
    terminal['all_inputs_unchanged'] = inputs == terminal['inputs_after']
    save(args.output / 'terminal.json', terminal)
    print(json.dumps({key: terminal[key] for key in ('exit_code', 'timed_out', 'elapsed_seconds', 'all_inputs_unchanged')}))
    print((args.output / 'stdout.bin').read_text(errors='backslashreplace'))
    print((args.output / 'stderr.bin').read_text(errors='backslashreplace'), file=sys.stderr)
    return code if code >= 0 else 1


if __name__ == '__main__':
    raise SystemExit(main())
