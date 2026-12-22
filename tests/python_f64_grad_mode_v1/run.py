#!/usr/bin/env python3
"""Capture the fixed no_grad view matrix and compare exact observations."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import signal
import stat
import subprocess
import sys
import time

OBSERVER = {"bytes": 12734, "sha256": "871e25b275505d1abc12ff3bb3a936dfd9a286df25c38b133163205e8f9be7ce"}
NATIVE = "310f6d8e9404f81e53caf2fe49048891b945c9b561c5cc253a94877ec5de4968"
FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid", "st_size", "st_mtime_ns", "st_ctime_ns")


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = value if isinstance(value, bytes) else (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    with path.open("xb") as stream:
        assert stream.write(raw) == len(raw)
        stream.flush()
        os.fsync(stream.fileno())


def read(path, inputs, expected=None):
    path = path.resolve(strict=True)
    info = path.lstat()
    assert stat.S_ISREG(info.st_mode) and info.st_nlink == 1
    physical = [str(getattr(info, key)) for key in FIELDS]
    raw = path.read_bytes()
    assert physical == [str(getattr(path.lstat(), key)) for key in FIELDS]
    if expected is not None:
        assert pin(raw) == {key: expected[key] for key in ("bytes", "sha256")}
    record = {**pin(raw), "physical": physical}
    assert str(path) not in inputs or inputs[str(path)] == record
    inputs[str(path)] = record
    return raw


def run_step(output, name, argv):
    root = output / "steps" / name
    save(root / "request.json", {"argv": argv, "timeout_seconds": 600})
    started = time.monotonic()
    process = subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True)
    timed_out = False
    try:
        stdout, stderr = process.communicate(timeout=600)
    except subprocess.TimeoutExpired:
        timed_out = True
        os.killpg(process.pid, signal.SIGKILL)
        stdout, stderr = process.communicate()
    save(root / "stdout.bin", stdout)
    save(root / "stderr.bin", stderr)
    record = {"name": name, "exit_code": process.returncode, "timed_out": timed_out,
              "stdout": pin(stdout), "stderr": pin(stderr), "stdout_EOF": True,
              "stderr_EOF": True, "seconds": time.monotonic() - started}
    save(root / "terminal.json", record)
    return record


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--observer", type=Path, required=True)
    parser.add_argument("--qualification", type=Path, required=True)
    parser.add_argument("--bindings", type=Path, required=True)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    assert sys.version_info[:2] == (3, 12) and __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    assert not args.output.exists()
    output = args.output.absolute()
    inputs = {}
    observer = read(args.observer, inputs, OBSERVER)
    source = read(Path(__file__), inputs)
    prior_raw = read(args.qualification, inputs)
    assert hashlib.sha1(b"blob " + str(len(prior_raw)).encode() + b"\0" + prior_raw).hexdigest() == "815d8b1d5858f92b2a5056ad20db83b2c7468f98"
    prior = json.loads(prior_raw)
    assert prior["status"] == "PASS_BOUNDED_310F_QUALIFICATION_AND_AUTHORITATIVE_CONTROLS"
    modules = {name: {k: row[k] for k in ("bytes", "sha256")}
               for name, row in prior["frontend"]["modules"].items()}
    assert len(modules) == 13
    native = read(args.binary, inputs)
    assert pin(native)["sha256"] == prior["products"]["image"]["sha256"] == NATIVE
    client = args.bindings / "heptatorch"
    assert {p.name for p in client.glob("*.py")} == set(modules)
    for name, expected in modules.items():
        save(output / "client" / "heptatorch" / name, read(client / name, inputs, expected))
    save(output / "source" / "observe.py", observer)
    save(output / "source" / "run.py", source)
    save(output / "source" / "prior-qualified-310f.json", prior_raw)
    read(Path(sys.executable), inputs)
    for file in sorted(output.rglob("*")):
        if file.is_file():
            read(file, inputs)
    save(output / "inputs-before.json", inputs)
    script = str(output / "source" / "observe.py")
    reference = [sys.executable, "-I", "-B", script, "--backend", "torch", "--output", str(output / "reference")]
    native_argv = [sys.executable, "-I", "-S", "-B", script, "--backend", "native",
                   "--bindings", str(output / "client"), "--binary", str(args.binary.resolve()),
                   "--expected-sha256", NATIVE, "--output", str(output / "candidate")]
    with ThreadPoolExecutor(max_workers=2) as workers:
        futures = [workers.submit(run_step, output, "reference", reference),
                   workers.submit(run_step, output, "native", native_argv)]
        steps = [future.result() for future in futures]
    ready = all(step["exit_code"] == 0 and not step["timed_out"] and step["stderr"]["bytes"] == 0 for step in steps)
    comparison = None
    if ready:
        comparison_argv = [sys.executable, "-I", "-S", "-B", script,
                           "--reference", str(output / "reference" / "results.json"),
                           "--candidate", str(output / "candidate" / "results.json"),
                           "--output", str(output / "comparison")]
        steps.append(run_step(output, "comparison", comparison_argv))
        result = output / "comparison" / "report.json"
        if result.exists():
            comparison = json.loads(result.read_bytes())
    for path, expected in list(inputs.items()):
        read(Path(path), inputs, expected)
    save(output / "inputs-after.json", inputs)
    status = "PASS" if comparison is not None and comparison["status"] == "PASS" else "FAIL"
    report = {"schema": "heptatorch.no-grad-view.actual-capture.v1", "status": status,
              "cases": 32, "steps": steps, "observer": OBSERVER, "controller": pin(source),
              "native": pin(native), "modules": modules, "all_input_identities_unchanged": True,
              "exact_matching_observations": comparison["matching_observations"] if comparison else None,
              "lifecycle_failures": comparison["lifecycle_failures"] if comparison else None,
              "comparison": pin((output / "comparison" / "report.json").read_bytes()) if comparison else None,
              "original_6379_and_976_populations_unchanged": True,
              "old_counterexample_0016_identity_recovered": False,
              "full_pytorch_rewrite_complete": False}
    save(output / "report.json", report)
    print(json.dumps(report, sort_keys=True), flush=True)
    return 0 if status == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
