"""Capture one isolated complete source-components process."""
from pathlib import Path
import hashlib
import json
import os
import resource
import shutil
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "components-actual-v1"
OUTPUT.mkdir()
PACKAGE = ROOT / "repository/tools/current_runtime/f64_factory3485_resource37_v1"
EXECUTED = OUTPUT / "executed-sources"
EXECUTED.mkdir()
for name in ("common.py", "lookup_domain.py", "record_domain.py", "resource37.py", "inputs.json"):
    shutil.copyfile(PACKAGE / name, EXECUTED / name)
command = [sys.executable, "-I", "-S", "-B", str(PACKAGE / "resource37.py"),
 "--source", str(ROOT / "source-inputs/actual3485.hepta"),
 "--canonical", str(ROOT / "source-inputs/canonical800.hepta"),
 "--output", str(OUTPUT / "report.json.gz"), "--components-only"]
def limit():
    resource.setrlimit(resource.RLIMIT_AS, (4 << 30, 4 << 30))
    resource.setrlimit(resource.RLIMIT_CPU, (300, 300))
    if hasattr(os, "sched_getaffinity"):
        cpus = os.sched_getaffinity(0)
        os.sched_setaffinity(0, {min(cpus)})
    os.nice(10)
request = dict(command=command, wall_seconds=300, cpu_seconds=300,
 memory_max_bytes=4 << 30, cpu_count=1, nice=10, numerical_execution=False,
 audit_not_qualified=True, original_numeric_budgets_unchanged=True)
(OUTPUT / "request.json").write_text(json.dumps(request, sort_keys=True, indent=2)+"\n")
start = time.monotonic()
with (OUTPUT / "stdout").open("xb") as stdout, (OUTPUT / "stderr").open("xb") as stderr:
    proc = subprocess.Popen(command, cwd=ROOT, stdout=stdout, stderr=stderr, preexec_fn=limit)
    timed_out = False
    try:
        code = proc.wait(timeout=300)
    except subprocess.TimeoutExpired:
        timed_out = True
        proc.kill()
        code = proc.wait()
def stream(name):
    raw = (OUTPUT / name).read_bytes()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(), eof=True)
terminal = dict(returncode=code, timed_out=timed_out, seconds=time.monotonic()-start,
 stdout=stream("stdout"), stderr=stream("stderr"),
 max_child_rss_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
 native_executed=False, Torch_executed=False, complete_audit_gate_not_executed=True)
(OUTPUT / "terminal.json").write_text(json.dumps(terminal, sort_keys=True, indent=2)+"\n")
print(json.dumps(terminal, sort_keys=True))
print((OUTPUT / "stdout").read_text())
print((OUTPUT / "stderr").read_text())
raise SystemExit(0 if code == 0 and not timed_out else 1)
