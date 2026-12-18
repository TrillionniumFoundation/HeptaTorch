import hashlib
import json
import os
from pathlib import Path
import resource
import signal
import subprocess
import sys
import time

ROOT = Path('/dev/shm/heptatorch-portable3478-int64-c10d-v1')
CONSUMER = ROOT / 'repository/tools/current_runtime/portable_training3478_int64_source_v1'
PARENT = Path('/workspace/scratch/c10d27f434b9/portable3478-cold-c10d-v2')
OUTER = ROOT / 'source-attempt-v1'
OUTPUT = ROOT / 'execution-v1'
ARGV = [sys.executable, '-I', '-S', '-B', str(CONSUMER / 'source.py'), '--parent-consumer', str(PARENT / 'repository/tools/current_runtime/portable_training3478_cold_v1'), '--parent-source-package', str(PARENT / 'repository/tools/current_runtime/portable_training3478_source_v1'), '--parent-prepared', str(PARENT / 'fresh-source-v6'), '--expected-parent-report-sha256', '02ab70a9f73aca50fe1fd53bd1d17fb81ca330f427f62ce05a07ea2c0acde108', '--successor-module', str(ROOT / 'fixed-successor-module'), '--expected-inputs-sha256', 'bd9ee65324e2e175c111776d123984c9a84c6cd4d9b34ff55a80ffc827fda6fe', '--output', str(OUTPUT)]

def save(name, value):
    raw = value if isinstance(value, bytes) else (json.dumps(value, sort_keys=True, indent=2) + '\n').encode()
    with (OUTER / name).open('xb') as stream:
        stream.write(raw)
    assert (OUTER / name).read_bytes() == raw

def limits():
    resource.setrlimit(resource.RLIMIT_AS, (4*(1<<30),4*(1<<30)))
    os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})

OUTER.mkdir(exist_ok=False)
save('executed.py', Path(__file__).read_bytes())
save('request.json', {'argv':ARGV,'cwd':'/tmp','timeout_seconds':7200,'memory_max_bytes':4*(1<<30),'cpu_affinity_count':1,'source_only':True})
started = time.monotonic()
with (OUTER / 'stdout').open('xb') as stdout, (OUTER / 'stderr').open('xb') as stderr:
    child = subprocess.Popen(ARGV, cwd='/tmp', stdin=subprocess.DEVNULL, stdout=stdout, stderr=stderr, start_new_session=True, preexec_fn=limits)
    timeout = False
    try:
        code = child.wait(timeout=7200)
    except subprocess.TimeoutExpired:
        timeout = True
        os.killpg(child.pid, signal.SIGKILL)
        code = child.wait(timeout=15)
result = {'argv':ARGV,'pid':child.pid,'exit_code':code,'stdout_EOF':True,'stderr_EOF':True,'timed_out':timeout,'elapsed_seconds':time.monotonic()-started,'max_child_rss_kib':resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss}
for name in ('stdout','stderr'):
    data=(OUTER/name).read_bytes();result[name]={'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
save('terminal.json',result)
print(json.dumps(result,sort_keys=True),flush=True)
raise SystemExit(code != 0 or timeout)
