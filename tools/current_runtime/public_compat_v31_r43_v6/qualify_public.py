#!/usr/bin/env python3
"""Reproduce ten frozen public-client populations on the V31 V6 HIA image."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import signal
import stat
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
INDEX_SHA = "7946c1b49da93340a2f87f3d162c21eb2b06b6f5dd027d21a58ee8a765bb9e5d"
IMAGE_SHA = "272ce54e345e89822bc65c7c3ce32d105e2325376cffaf3f02ca54adc4beef1f"
FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
          "st_size", "st_mtime_ns", "st_ctime_ns")


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def pin(data):
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def physical(state):
    return {key: getattr(state, key) for key in FIELDS}


def read(path):
    first = path.lstat()
    need(stat.S_ISREG(first.st_mode) and first.st_nlink == 1, "regular single-link input: " + str(path))
    fd = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
    with os.fdopen(fd, "rb") as stream:
        need(physical(os.fstat(stream.fileno())) == physical(first), "stable opened input")
        raw = stream.read()
        need(physical(os.fstat(stream.fileno())) == physical(first), "stable complete read")
    need(physical(path.lstat()) == physical(first) and len(raw) == first.st_size,
         "stable input path")
    return raw, {**pin(raw), "physical": physical(first)}


def relative(value):
    p = Path(value)
    need(not p.is_absolute() and ".." not in p.parts, "relative input path")
    return p


def save(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True,
                        help="checkout containing the exact 89c8c07 client and original tests")
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    repo, binary, output = (p.resolve() for p in (args.repo, args.binary, args.output))
    need(repo.is_dir() and not output.exists(), "existing source and fresh output")
    watches = {}

    def accept(path, expected=None):
        raw, state = read(path)
        if expected is not None:
            need(pin(raw) == {key: expected[key] for key in ("bytes", "sha256")},
                 "fixed input pin: " + str(path))
        watches[str(path)] = (raw, state)
        return raw

    index_raw = accept(HERE / "PUBLIC_CLIENT_INPUTS.json")
    need(hashlib.sha256(index_raw).hexdigest() == INDEX_SHA, "fixed complete source index")
    index = json.loads(index_raw)
    need(index["client_count"] == 14 and len(index["files"]) == 34,
         "complete current client and test source population")
    accept(Path(__file__).resolve())
    accept(binary, {"bytes": 15155200, "sha256": IMAGE_SHA})
    sources = {}
    for row in index["files"]:
        rel = relative(row["path"])
        raw = accept(repo / rel, row)
        need(hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
             == row["git_sha"], "exact Git source blob")
        sources[str(rel)] = raw
    for row in index["adapter_files"]:
        sources[row["destination"]] = accept(HERE / relative(row["source"]), row)
    for name in ("rankn_selfmul_grad_none_r42_v1", "rankn_selfmul_nograd_r42_v1"):
        prefix = "tools/current_runtime/" + name + "/"
        proof = json.loads(sources[prefix + "CURRENT14_BINDING.json"])
        original, adapted = sources[prefix + "run.py"], sources[prefix + "run_current14.py"]
        need(pin(original) == proof["original"] and pin(adapted) == proof["binding"],
             "fixed original and count-bound controller")
        restored = adapted.decode()
        need(len(proof["hunks"]) == 1, "one module-count admission hunk")
        for hunk in reversed(proof["hunks"]):
            need(restored.count(hunk["after"]) == 1, "unique count inverse")
            restored = restored.replace(hunk["after"], hunk["before"], 1)
        need(restored.encode() == original, "complete original controller byte inverse")

    output.mkdir(parents=True, exist_ok=False)
    stage = output / "control-tree"
    for rel, raw in sources.items():
        path = stage / relative(rel)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
        need(path.read_bytes() == raw, "exact staged source")
    client = stage / "bindings/python"
    need(len(list((client / "heptatorch").glob("*.py"))) == 14, "complete staged client")
    staged_before = {str(p): read(p) for p in stage.rglob("*") if p.is_file()}
    save(output / "input-index.json", {path: state for path, (_, state) in watches.items()})
    r43 = stage / "tests/f64_semantics_r43_v1"
    observations = output / "observations"
    observations.mkdir()
    tasks = []

    def add(name, argv, kind, expected):
        tasks.append({"name": name, "argv": argv, "kind": kind, "expected": expected})

    common = ["--client", str(client), "--binary", str(binary), "--sha256", IMAGE_SHA]
    add("lowrank100", [str(r43 / "run.py"), *common, "--output",
                      str(observations / "lowrank100-results")], "r43-lowrank", 100)
    add("lowrank-replay100", [str(r43 / "replay.py"), *common, "--observations",
                            str(observations / "lowrank100-results"), "--output",
                            str(observations / "lowrank-replay100-results")], "r43-replay", 100)
    add("negative12", [str(r43 / "review_negative.py"), *common, "--output",
                      str(observations / "negative12-results")], "r43-negative", 12)
    for name, package, count in (
            ("query14", "rankn_selfmul_grad_none_r42_v1", 16),
            ("nograd14", "rankn_selfmul_nograd_r42_v1", 20)):
        add(name, [str(stage / "tools/current_runtime" / package / "run_current14.py"),
                   "--client", str(client), "--binary", str(binary),
                   "--expected-image-sha256", IMAGE_SHA, "--output",
                   str(observations / (name + "-results"))], "population", count)
    for name, folder, count in (("client38", "python_grad_assignment_r42_v1", 38),
                                ("mode34", "python_grad_mode_r42_v1", 34)):
        add(name, ["-m", "unittest", "discover", "-s", str(stage / "tests" / folder),
                   "-p", "test_*.py", "-v"], "unittest", count)
    add("diagnostic-lowrank3",
        [str(stage / "tests/python_grad_mode_r42_v1/diagnose_f64_arithmetic.py"), "-v"],
        "unittest", 3)
    for name, script, count, sha_arg in (
            ("live32", "test_live.py", 32, "--expected-sha256"),
            ("reference14", "reference_lifetime.py", 14, "--sha256")):
        add(name, [str(stage / "tests/f64_paired_r43_v1" / script), "--client",
                   str(client), "--binary", str(binary), sha_arg, IMAGE_SHA,
                   "--output", str(observations / (name + "-results"))], "current-native", count)
    env = os.environ.copy()
    env.update(HEPTATORCH_GRAD_TEST_BINARY=str(binary), HEPTATORCH_GRAD_TEST_SHA256=IMAGE_SHA)
    rows = []
    for task in tasks:
        name, count = task["name"], task["expected"]
        directory = observations / name
        directory.mkdir()
        argv = [sys.executable, "-I", "-S", "-B", *task["argv"]]
        request = {"argv": argv, "cwd": str(stage), "timeout_seconds": 180,
                   "explicit_environment": {key: env[key] for key in
                       ("HEPTATORCH_GRAD_TEST_BINARY", "HEPTATORCH_GRAD_TEST_SHA256")}}
        save(directory / "request.json", request)
        start = time.monotonic()
        child = subprocess.Popen(argv, cwd=stage, env=env, stdin=subprocess.DEVNULL,
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                 start_new_session=True)
        timed_out = False
        try:
            stdout, stderr = child.communicate(timeout=180)
        except subprocess.TimeoutExpired:
            timed_out = True
            os.killpg(child.pid, signal.SIGTERM)
            try:
                stdout, stderr = child.communicate(timeout=5)
            except subprocess.TimeoutExpired:
                os.killpg(child.pid, signal.SIGKILL)
                stdout, stderr = child.communicate()
        (directory / "stdout.bin").write_bytes(stdout)
        (directory / "stderr.bin").write_bytes(stderr)
        passed = child.returncode == 0 and not timed_out
        observed = None
        report_path = observations / (name + "-results") / "report.json"
        if task["kind"] == "unittest":
            passed = passed and re.search(r"\nRan " + str(count)
                + r" tests in [0-9.]+s\n\nOK\n\Z", stderr.decode()) is not None
        elif report_path.exists():
            result = json.loads(report_path.read_bytes())
            observed = {key: result.get(key) for key in
                        ("status", "passed", "total", "sessions", "frames", "clean_transports")}
            if task["kind"] == "population":
                passed = passed and result["cases"] == result["passed"] == count \
                    and result["failed"] == 0 and result["complete_population"]
            elif task["kind"] == "r43-lowrank":
                passed = passed and result["status"] == "PASS" \
                    and result["passed"] == result["total"] == count \
                    and result["native"] == index["native"]
            elif task["kind"] == "r43-replay":
                passed = passed and result["status"] == "PASS" and result["sessions"] == count \
                    and result["frames"] == 7010 and result["native"] == index["native"]
            elif task["kind"] == "r43-negative":
                passed = passed and result["status"] == "PASS" \
                    and result["passed"] == len(result["cases"]) == count \
                    and all(x["status"] == "PASS" for x in result["cases"]) \
                    and result["native_sha256"] == IMAGE_SHA
            else:
                passed = passed and result["total"] == result["passed"] \
                    == result["clean_transports"] == count \
                    and all(x["status"] == "PASS" for x in result["cases"]) \
                    and (result.get("native_sha256") or result.get("binary_sha256")) == IMAGE_SHA
        else:
            passed = False
        row = {"name": name, "status": "PASS" if passed else "FAILURES_PRESERVED",
               "expected": count, "exit_code": child.returncode, "pid": child.pid,
               "timed_out": timed_out, "elapsed_seconds": time.monotonic() - start,
               "observed": observed, "request": request, "stdout": pin(stdout), "stderr": pin(stderr)}
        save(directory / "report.json", row)
        rows.append(row)
        save(output / "phases.json", rows)
        print(json.dumps({key: row[key] for key in ("name", "status", "exit_code", "observed")}),
              flush=True)
    unchanged = all(read(Path(path)) == value for path, value in watches.items())
    staged_unchanged = all(read(Path(path)) == value for path, value in staged_before.items())
    need(set(staged_before) == {str(p) for p in stage.rglob("*") if p.is_file()},
         "complete staged source membership unchanged")
    okay = unchanged and staged_unchanged and len(rows) == 10 \
        and all(row["status"] == "PASS" for row in rows)
    report = {"schema": "heptatorch.v31-v6-portable-public-qualification.v1",
              "status": "PASS" if okay else "FAILURES_PRESERVED",
              "image": index["native"], "client_source_commit": index["commit"],
              "original_input_bytes_and_nine_fields_unchanged": unchanged,
              "staged_input_bytes_and_nine_fields_unchanged": staged_unchanged,
              "input_files": len(watches), "staged_files": len(staged_before),
              "controller_changes": "two exact one-line module-count bindings with complete inverses",
              "phases": rows, "current_torch_execution": False,
              "source33_admission": "HOLD", "default_runtime_promoted": False,
              "full_pytorch_rewrite_complete": False}
    save(output / "report.json", report)
    print(json.dumps({key: report[key] for key in
                      ("status", "image", "input_files", "staged_files")}), flush=True)
    return 0 if okay else 2


if __name__ == "__main__":
    raise SystemExit(main())
