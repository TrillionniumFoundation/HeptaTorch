#!/usr/bin/env python3
"""Launch one explicit Threshold successor phase under the existing oracle lock."""
import argparse
import datetime
import fcntl
import hashlib
import json
import os
from pathlib import Path
import signal
import stat
import subprocess
import time

B = Path("/home/qq/heptatorch-cbbf7222-20261208")
R = B / "development"
V = R / "tools/current_runtime/empty_saved_view_lifetime/validation"
WRAPPER = V / "threshold_successor_v2.py"
PYTHON = B / "strict-oracle-v1/bin/python"
LOCK = B / "oracle.lock"

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def save(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")

def identity(path):
    p = Path(path).resolve(strict=True)
    raw = p.read_bytes()
    return dict(path=str(p), bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(p.stat().st_mode))

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--phase", choices=("tail-only", "full"), required=True)
    p.add_argument("--expected-wrapper-sha256", required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--metadata", type=Path, required=True)
    a = p.parse_args()
    a.output, a.metadata = a.output.absolute(), a.metadata.absolute()
    assert not a.output.exists()
    a.metadata.mkdir(parents=True, exist_ok=False)
    files = {}
    for name in ("threshold_successor_v2.py", "threshold_tail_v2.py",
                 "threshold_successor_contract_v2.json", "run_threshold_successor_v2.py",
                 "descriptor_page_cleanup.py"):
        raw = (V / name).read_bytes()
        if name.endswith(".py"):
            compile(raw, str(V / name), "exec")
        files[name] = dict(bytes=len(raw), sha256=sha(raw))
        (a.metadata / name).write_bytes(raw)
    assert files["threshold_successor_v2.py"]["sha256"] == a.expected_wrapper_sha256
    contract = json.loads((V / "threshold_successor_contract_v2.json").read_bytes())
    assert files["threshold_tail_v2.py"]["sha256"] == contract["helper_sha256"]
    python = identity(PYTHON)
    command = [str(PYTHON), "-I", "-B", str(WRAPPER), "--phase", a.phase,
        "--repository", str(R), "--build", str(B / "empty-saved-view-lifetime-build-v1/native-1"),
        "--second-build", str(B / "empty-saved-view-lifetime-build-v1/native-2"),
        "--parent-source", str(B / "fixed858/candidate/aggregate.hepta"),
        "--predecessor-build", str(B / "native933-full32-preflight-v1/candidate/native"),
        "--install-report", str(B / "pytorch-install.json"), "--output", str(a.output)]
    for pth in (B / "pytorch-install.json", B / "fixed858/candidate/aggregate.hepta",
                B / "empty-saved-view-lifetime-build-v1/native-1/heptatorch",
                B / "empty-saved-view-lifetime-build-v1/native-2/heptatorch",
                B / "native933-full32-preflight-v1/candidate/native/heptatorch"):
        assert pth.is_file() and not pth.is_symlink()
    environment = {"PATH":"/bin:/usr/bin", "LANG":"C.UTF-8", "LC_ALL":"C.UTF-8",
        "OMP_NUM_THREADS":"1", "MKL_NUM_THREADS":"1", "OPENBLAS_NUM_THREADS":"1",
        "ATEN_CPU_CAPABILITY":"avx2"}
    budget = 900 if a.phase == "tail-only" else 5400
    save(a.metadata / "launch-intent.json", dict(schema="heptatorch.threshold-successor-launch.v1",
        argv=command, cwd=str(R), environment=environment, python=python, files=files,
        shared_oracle_lock=str(LOCK), outer_deadline_before_lock=False,
        child_timeout_seconds_after_lock=budget, existing_cold_builds_reused=True,
        original_failed_job_reclassified=False))
    print(json.dumps(dict(stage="waiting_for_existing_oracle_lock", phase=a.phase)), flush=True)
    start = time.monotonic()
    with LOCK.open("r+b") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        acquired = time.monotonic()
        assert identity(PYTHON) == python
        assert all(identity(V / name)["sha256"] == record["sha256"] for name,record in files.items())
        print(json.dumps(dict(stage="oracle_lock_acquired", phase=a.phase,
                              wait_seconds=acquired-start)), flush=True)
        timeout = False
        with (a.metadata / "child.stdout").open("xb") as out, (a.metadata / "child.stderr").open("xb") as err:
            child = subprocess.Popen(command, cwd=R, env=environment,
                stdout=out, stderr=err, start_new_session=True)
            save(a.metadata / "child-started.json", dict(pid=child.pid, ppid=os.getpid(),
                argv=command, shared_lock_acquired=True,
                started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
            try:
                code = child.wait(timeout=budget)
            except subprocess.TimeoutExpired:
                timeout = True
                os.killpg(child.pid, signal.SIGTERM)
                try:
                    code = child.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    os.killpg(child.pid, signal.SIGKILL)
                    code = child.wait()
        stdout = (a.metadata / "child.stdout").read_bytes()
        stderr = (a.metadata / "child.stderr").read_bytes()
        result = dict(schema="heptatorch.threshold-successor-process.v1", phase=a.phase,
            pid=child.pid, ppid=os.getpid(), argv=command, cwd=str(R), environment=environment,
            python=python, files=files, exit_code=code, timed_out=timeout,
            shared_lock=str(LOCK), lock_wait_seconds=acquired-start,
            child_seconds=time.monotonic()-acquired, child_timeout_seconds=budget,
            stdout_EOF=True, stderr_EOF=True, stdout_bytes=len(stdout), stdout_sha256=sha(stdout),
            stderr_bytes=len(stderr), stderr_sha256=sha(stderr),
            python_unchanged=identity(PYTHON)==python,
            source_unchanged=all(identity(V / name)["sha256"]==record["sha256"] for name,record in files.items()))
        save(a.metadata / "process.json", result)
        assert code == 0 and not timeout and not stderr and result["python_unchanged"] and result["source_unchanged"], result
        report = json.loads((a.output / "successor-report.json").read_bytes())
        assert report["status"] == ("PASS_TAIL_ONLY" if a.phase == "tail-only" else "PASS_ORIGINAL9680_WITH_EMPTY_TAIL_SUCCESSOR")
        print(json.dumps(dict(status=report["status"], child_pid=child.pid,
            report_sha256=sha((a.output / "successor-report.json").read_bytes()),
            process_sha256=sha((a.metadata / "process.json").read_bytes())), sort_keys=True), flush=True)

if __name__ == "__main__":
    main()
