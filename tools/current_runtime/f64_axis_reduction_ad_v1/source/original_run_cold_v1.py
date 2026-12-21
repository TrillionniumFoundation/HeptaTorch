"""Run the original complete builder with a real prelaunch physical ledger."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import signal
import stat
import subprocess
import sys
import time
import types


def identity(path):
    s = path.lstat()
    assert stat.S_ISREG(s.st_mode) and not path.is_symlink()
    raw = path.read_bytes()
    physical = [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns]
    t = path.lstat()
    assert physical == [t.st_dev, t.st_ino, t.st_mode, t.st_nlink, t.st_size, t.st_mtime_ns, t.st_ctime_ns]
    return {'path': str(path.resolve()), 'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest(),
            'physical': physical}


def save(path, value):
    raw = (json.dumps(value, indent=2, sort_keys=True) + '\n').encode()
    with path.open('xb') as f:
        f.write(raw); f.flush(); os.fsync(f.fileno())


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    for name in ('candidate', 'toolchain', 'output'):
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    a.output.mkdir(parents=True, exist_ok=False)
    assert shutil.disk_usage(a.output).free >= 120 * 1024 * 1024
    builder = a.candidate / 'tools/current_runtime/build.py'
    raw = builder.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == '7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'
    B = types.ModuleType('original_builder'); B.__file__ = str(builder)
    exec(compile(raw, str(builder), 'exec'), B.__dict__)
    source = a.candidate / 'tools/current_runtime/source'
    manifest = source / 'manifest.json'
    m = json.loads(manifest.read_bytes())
    compiler, linker = [a.toolchain / name for name in ('stack-module-compiler', 'stack-linker-session')]
    paths = [builder, a.candidate / 'tools/stack_budget/inspect_stack.py', manifest, source / m['runtime']['path'],
             *[source / row['path'] for row in m['units']], compiler, linker]
    assert len(paths) == len(set(paths)) == 37
    before = [identity(path) for path in paths]
    assert before[-2]['sha256'] == B.COMPILER and before[-1]['sha256'] == B.LINKER
    save(a.output / 'inputs-before.json', {'inputs': before, 'input_count': 37, 'limits': B.LIMITS})
    argv = [sys.executable, '-I', '-S', '-B', str(builder), '--manifest', str(manifest), '--source-root', str(source),
            '--compiler', str(compiler), '--linker', str(linker), '--output', str(a.output / 'native')]
    save(a.output / 'request.json', {'argv': argv, 'cwd': str(a.candidate), 'timeout_seconds': 1200,
                                    'stdin_bytes': 0, 'limits': B.LIMITS, 'objects_reused': False})
    started, timeout = time.monotonic(), False
    with (a.output / 'stdout.bin').open('xb') as out, (a.output / 'stderr.bin').open('xb') as err:
        child = subprocess.Popen(argv, cwd=a.candidate, stdin=subprocess.DEVNULL, stdout=out, stderr=err,
                                 start_new_session=True)
        try:
            code = child.wait(timeout=1200)
        except subprocess.TimeoutExpired:
            timeout = True; os.killpg(child.pid, signal.SIGKILL); code = child.wait()
        out.flush(); err.flush(); os.fsync(out.fileno()); os.fsync(err.fileno())
    after = [identity(path) for path in paths]
    save(a.output / 'inputs-after.json', {'inputs': after, 'all_unchanged': before == after})
    terminal = {'exit_code': code, 'timed_out': timeout, 'elapsed_seconds': time.monotonic() - started,
                'stdout': identity(a.output / 'stdout.bin'), 'stderr': identity(a.output / 'stderr.bin'),
                'stdout_EOF': True, 'stderr_EOF': True, 'process_stopped': True,
                'all_37_inputs_unchanged': before == after}
    save(a.output / 'terminal.json', terminal)
    print(json.dumps(terminal), flush=True)
    assert before == after
    return code or int(timeout)


if __name__ == '__main__':
    raise SystemExit(main())
