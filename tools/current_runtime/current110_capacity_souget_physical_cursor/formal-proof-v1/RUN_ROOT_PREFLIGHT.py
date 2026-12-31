from pathlib import Path
import hashlib
import json
import os
import resource
import signal
import subprocess
import sys
import time

root = Path('/dev/shm/heptatorch-physical-cursor-formal-v1/formal-combined/package')
output = Path('/workspace/heptatorch-root-state-r56/physical-formal-preflight-v2')
output.mkdir(exist_ok=False)
script = root / 'tests/current110_capacity_souget_physical_cursor/CHECK_FORMAL.py'

def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}

before = script.read_bytes()
assert pin(before) == {'bytes': 28405, 'sha256': '93718c44dd3b640249fcf2648a64e737cae182bdb18c17220d5463e72aa55476'}
argv = [sys.executable, '-I', '-S', '-B', str(script), '--repo', str(root), '--output', str(output / 'REPORT.json')]

def limit():
    resource.setrlimit(resource.RLIMIT_CPU, (120, 120))
    resource.setrlimit(resource.RLIMIT_AS, (2147483648, 2147483648))

start = time.monotonic()
usage = resource.getrusage(resource.RUSAGE_CHILDREN)
process = subprocess.Popen(argv, cwd=root, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, start_new_session=True, preexec_fn=limit)
timed_out = False
try:
    stdout, stderr = process.communicate(timeout=180)
except subprocess.TimeoutExpired:
    timed_out = True
    os.killpg(process.pid, signal.SIGKILL)
    stdout, stderr = process.communicate()
elapsed = time.monotonic() - start
after = resource.getrusage(resource.RUSAGE_CHILDREN)
for name, data in [('stdout.log', stdout), ('stderr.log', stderr)]:
    path = output / name
    with path.open('xb') as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())
    assert path.read_bytes() == data
record = {
    'schema': 'heptatorch.root.actual-physical-formal-preflight.v2',
    'argv': argv, 'cwd': str(root), 'script': pin(before),
    'script_unchanged': script.read_bytes() == before,
    'exit_code': process.returncode, 'timed_out': timed_out,
    'elapsed_seconds': elapsed, 'stdout': pin(stdout), 'stderr': pin(stderr),
    'stdout_EOF': True, 'stderr_EOF': True, 'child_reaped': process.poll() is not None,
    'observed_child_user_seconds': after.ru_utime - usage.ru_utime,
    'observed_child_system_seconds': after.ru_stime - usage.ru_stime,
    'limits': {'cpu_seconds': 120, 'address_space_bytes': 2147483648, 'wall_seconds': 180},
    'native_executed': False,
}
if (output / 'REPORT.json').exists():
    record['complete_report'] = pin((output / 'REPORT.json').read_bytes())
raw = (json.dumps(record, sort_keys=True, indent=2) + '\n').encode()
with (output / 'PROCESS.json').open('xb') as stream:
    stream.write(raw)
    stream.flush()
    os.fsync(stream.fileno())
assert (output / 'PROCESS.json').read_bytes() == raw
print(json.dumps(record, sort_keys=True))
assert process.returncode == 0 and not timed_out and record['script_unchanged']
