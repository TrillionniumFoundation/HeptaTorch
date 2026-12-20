#!/usr/bin/env python3
"""Run the frozen conditional release checker with its original 300-second limit."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import time


def need(value, message):
    if not value:
        raise ValueError('release replay: ' + message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def identity(s):
    return [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns]


def read(path):
    before = path.lstat()
    need(path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode)
         and before.st_nlink == 1, 'ordinary canonical source or evidence')
    raw = path.read_bytes()
    need(identity(path.lstat()) == identity(before), 'unchanged complete file read')
    return raw


def save(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    path.chmod(0o644)
    need(read(path) == raw, 'complete saved replay evidence')


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument('--source', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'nonoptimized isolated Python -I -S -B')
    source, output = a.source.resolve(strict=True), a.output.absolute()
    need(output.resolve() == output and not output.exists() and not output.is_relative_to(source),
         'fresh separate actual directory')
    output.mkdir(parents=True)
    save(output / 'replay.executed.py', read(Path(__file__).resolve()))
    argv = [sys.executable, '-I', '-S', '-B', str(source / 'run_proof.py'),
            '--basis', str(source / 'inputs'), '--output', str(output / 'actual')]
    request = dict(argv=argv, timeout_seconds=300,
                   original_runner=pin(read(source / 'run_proof.py')),
                   native_or_Torch_requested=False, source33_admission_requested=False)
    save(output / 'request.json', enc(request))
    begin = time.monotonic()
    process = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, start_new_session=True)
    timed_out = False
    try:
        stdout, stderr = process.communicate(timeout=300)
    except subprocess.TimeoutExpired:
        timed_out = True
        process.kill()
        stdout, stderr = process.communicate()
    save(output / 'stdout', stdout)
    save(output / 'stderr', stderr)
    terminal = dict(argv=argv, pid=process.pid, exit_code=process.returncode,
        elapsed_seconds=time.monotonic() - begin, timed_out=timed_out, timeout_seconds=300,
        stdout=pin(stdout), stderr=pin(stderr), stdout_EOF=True, stderr_EOF=True)
    save(output / 'terminal.json', enc(terminal))
    passed = process.returncode == 0 and not timed_out and not stderr
    result = dict(status='PASS_ACTUAL_FROZEN_RELEASE_RUNNER' if passed else 'FAIL_ACTUAL_FROZEN_RELEASE_RUNNER',
        terminal=terminal, native_executed=False, Torch_executed=False, source33_admitted=False,
        whole_original35_qualified=False, global_memory_induction_complete=False)
    save(output / 'report.json', enc(result))
    print(json.dumps(dict(status=result['status'], report=pin(enc(result)), terminal=terminal)), flush=True)
    return 0 if passed else 1


if __name__ == '__main__':
    raise SystemExit(main())
