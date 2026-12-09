#!/usr/bin/env python3
"""Freeze, execute and independently read the original strict55 EXHA packet gate."""
import argparse
import fcntl
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
import builder
import run as worker


def process(directory, prefix, argv, cwd, environment, timeout, implementation):
    old, _ = builder.original_helpers()
    interpreter = Path(argv[0]).resolve(strict=True)
    intent = dict(argv=argv, cwd=str(cwd), environment=environment,
        timeout_seconds=timeout, interpreter_realpath=str(interpreter),
        interpreter=old.identity(interpreter), implementation=implementation,
        supervisor_pid=os.getpid(), started=False)
    old.dump(directory / (prefix + ".intent.json"), intent)
    started = time.monotonic()
    child = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, cwd=cwd, env=environment, start_new_session=True)
    timed_out = False
    try:
        stdout, stderr = child.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        timed_out = True
        os.killpg(child.pid, signal.SIGKILL)
        stdout, stderr = child.communicate()
    (directory / (prefix + ".stdout")).write_bytes(stdout)
    (directory / (prefix + ".stderr")).write_bytes(stderr)
    receipt = dict(intent, started=True, pid=child.pid, exit_code=child.returncode,
        timed_out=timed_out, stdout_EOF=True, stderr_EOF=True,
        seconds=time.monotonic() - started,
        stdout_bytes=len(stdout), stdout_sha256=old.sha(stdout),
        stderr_bytes=len(stderr), stderr_sha256=old.sha(stderr))
    old.dump(directory / (prefix + ".json"), receipt)
    builder.need(old.identity(interpreter) == intent["interpreter"],
                 "actual child interpreter unchanged")
    return receipt


def freeze(directory, implementation):
    old, _ = builder.original_helpers()
    target = directory / "implementation"
    target.mkdir()
    records = {}
    for name, identity in implementation.items():
        source = (ROOT / "tests/pinned_reference_custody.py"
                  if name == "reference_custody_helper" else HERE / name)
        destination = target / (name + ".snapshot")
        raw = source.read_bytes()
        builder.need(old.identity(source) == identity and old.sha(raw) == identity["sha256"],
                     "complete implementation frozen before reference execution")
        destination.write_bytes(raw)
        destination.chmod(0o444)
        records[name] = dict(source=str(source), original=identity,
                            snapshot=str(destination.relative_to(directory)),
                            snapshot_identity=old.identity(destination))
    old.dump(directory / "implementation-manifest.json",
        dict(schema="heptatorch.f64-packet-exha-implementation-freeze.v1",
             status="FROZEN_NATIVE_REFERENCE_NOT_RUN", files=records))
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--consumer-build", type=Path, required=True)
    parser.add_argument("--oracle-python", type=Path, required=True)
    parser.add_argument("--oracle-lock", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    builder.need(__debug__, "all original assertions remain enabled")
    consumer, oracle, lock, out = (p.absolute() for p in
        (args.consumer_build, args.oracle_python, args.oracle_lock, args.output))
    out.mkdir(parents=True, exist_ok=False)
    old, _ = builder.original_helpers()
    before = worker.scripts()
    built = builder.read_build(consumer)
    frozen = freeze(out, before)
    oracle_identity = old.identity(oracle.resolve(strict=True))
    old.dump(out / "preflight.json", dict(
        schema="heptatorch.f64-packet-exha-strict55-preflight.v1",
        status="PASS_NATIVE_BUILD_AND_SOURCE_ONLY",
        consumer_build=str(consumer), consumer_build_sha256=old.sha((consumer / "build.json").read_bytes()),
        native_sha256=built["native_sha256"], linked_objects=built["linked_objects"],
        original_strict_cases=55, original_bad_packet_cases=16,
        mathematical_RNE_status_not_waived=True, oracle=str(oracle),
        oracle_realpath=str(oracle.resolve(strict=True)), oracle_identity=oracle_identity,
        implementation=before, numeric_timeout_after_lock_seconds=900,
        full_pytorch_rewrite_complete=False))
    requested = time.monotonic()
    old.dump(out / "oracle-lock.waiting.json", dict(
        path=str(lock), supervisor_pid=os.getpid(), status="WAITING",
        numeric_timeout_not_started=True, numeric_timeout_seconds=900))
    with lock.open("a+b") as descriptor:
        fcntl.flock(descriptor, fcntl.LOCK_EX)
        acquired = time.monotonic()
        old.dump(out / "oracle-lock.acquired.json", dict(
            path=str(lock), supervisor_pid=os.getpid(), status="ACQUIRED",
            seconds_waited=acquired - requested, wait_excluded_from_numeric_timeout=True,
            numeric_timeout_seconds=900))
        builder.need(worker.scripts() == before
                     and builder.read_build(consumer) == built
                     and old.identity(oracle.resolve(strict=True)) == oracle_identity,
                     "all frozen execution inputs unchanged after actual lock acquisition")
        execution = out / "execution"
        environment = {
            "PATH": "/bin:/usr/bin", "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8",
            "ATEN_CPU_CAPABILITY": "avx2", "OMP_NUM_THREADS": "1",
            "MKL_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1",
            "TORCHINDUCTOR_CACHE_DIR": str(execution / "reference-custody/torchinductor-cache")}
        argv = [str(oracle), "-B", str(HERE / "run.py"),
                "--consumer-build", str(consumer), "--output", str(execution)]
        actual = process(out, "reference-process", argv, ROOT, environment, 900, before)
        builder.need(worker.scripts() == before, "complete reference implementation unchanged")
        fcntl.flock(descriptor, fcntl.LOCK_UN)
    old.dump(out / "oracle-lock.released.json", dict(
        path=str(lock), supervisor_pid=os.getpid(), status="RELEASED",
        reference_process_pid=actual["pid"], reference_exit_code=actual["exit_code"],
        reference_timed_out=actual["timed_out"]))
    readback_path = out / "readback.json"
    argv = [str(Path(sys.executable).absolute()), "-I", "-S", "-B",
            str(HERE / "readback.py"), "--directory", str(out), "--output", str(readback_path)]
    replay = process(out, "readback-process", argv, ROOT,
                     {"PATH": "/bin:/usr/bin", "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"}, 900, before)
    builder.need(worker.scripts() == before and builder.read_build(consumer) == built,
                 "all build and observer input identities retained after independent readback")
    for record in frozen.values():
        builder.need(old.identity(out / record["snapshot"]) == record["snapshot_identity"],
                     "every frozen implementation snapshot unchanged")
    report_path = out / "execution/report.json"
    report = json.loads(report_path.read_bytes()) if report_path.is_file() else None
    readback = json.loads(readback_path.read_bytes()) if readback_path.is_file() else None
    passed = bool(report and readback and report["status"] == "PASS"
                  and readback["status"] == "PASS"
                  and actual["exit_code"] == 0 and replay["exit_code"] == 0
                  and not actual["timed_out"] and not replay["timed_out"]
                  and actual["stderr_bytes"] == replay["stderr_bytes"] == 0)
    result = dict(schema="heptatorch.f64-packet-exha-strict55-ci.v1",
        status="PASS" if passed else "FAIL", original_strict_cases=55,
        original_bad_packet_cases=16, reference_process=actual, readback_process=replay,
        actual_report_sha256=old.sha(report_path.read_bytes()) if report else None,
        readback_sha256=old.sha(readback_path.read_bytes()) if readback else None,
        actual_status=report["status"] if report else "NO_REPORT",
        readback_status=readback["status"] if readback else "NO_REPORT",
        native_sha256=built["native_sha256"], linked_objects=built["linked_objects"],
        consumer_build_sha256=old.sha((consumer / "build.json").read_bytes()),
        actual_reference_executed=True, independent_physical_readback_executed=True,
        mathematical_RNE_status=(report["rne_observations"]["observed_positive_sqrt_rne_status"]
                                 if report else "NOT_RECORDED"),
        original_failures_reclassified=False, original_RNE_implementation_modified=False,
        canonical_credit=False, full_pytorch_rewrite_complete=False)
    old.dump(out / "ci.json", result)
    print(json.dumps({k: result[k] for k in
        ("status", "actual_status", "readback_status", "native_sha256", "linked_objects",
         "mathematical_RNE_status")}, sort_keys=True))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
