"""Run a finite offline verification command with complete durable process records."""
import argparse, hashlib, json, os, signal, subprocess, time
from pathlib import Path

p = argparse.ArgumentParser(allow_abbrev=False)
p.add_argument('--control', type=Path, required=True)
p.add_argument('argv', nargs=argparse.REMAINDER)
a = p.parse_args()
argv = a.argv[1:] if a.argv and a.argv[0] == '--' else a.argv
assert argv and argv[1:4] == ['-I', '-S', '-B']
a.control.mkdir(parents=True, exist_ok=False)

def pin(path):
    data = path.read_bytes()
    return {'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}

def save(name, value):
    with (a.control / name).open('xb') as stream:
        stream.write((json.dumps(value, indent=2, sort_keys=True) + '\n').encode())
        stream.flush()
        os.fsync(stream.fileno())

save('request.json', {'argv': argv, 'timeout_seconds': 120, 'cwd': '/tmp',
    'entry': pin(Path(argv[4])), 'stdin_bytes': 0, 'automatic_retry': False})
start = time.monotonic()
timed_out = False
with (a.control / 'stdout.bin').open('xb') as out, (a.control / 'stderr.bin').open('xb') as err:
    child = subprocess.Popen(argv, cwd='/tmp', stdin=subprocess.DEVNULL,
        stdout=out, stderr=err, start_new_session=True)
    try:
        code = child.wait(timeout=120)
    except subprocess.TimeoutExpired:
        timed_out = True
        os.killpg(child.pid, signal.SIGKILL)
        code = child.wait()
    for stream in (out, err):
        stream.flush()
        os.fsync(stream.fileno())
terminal = {'exit_code': code, 'elapsed_seconds': time.monotonic() - start,
    'timed_out': timed_out, 'process_stopped': True, 'stdout_eof': True, 'stderr_eof': True,
    'stdout': pin(a.control / 'stdout.bin'), 'stderr': pin(a.control / 'stderr.bin')}
save('terminal.json', terminal)
print(json.dumps(terminal), flush=True)
raise SystemExit(code or int(timed_out))
