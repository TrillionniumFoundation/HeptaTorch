#!/usr/bin/env python3
"""Exercise missing-build recovery, exact rerun and conflict preservation."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import time

RESTORE_SHA256 = "5159ba183905ebd4e78ed6ce7e692e990f48542e6c4a7617d72620b4c6287a5b"
INPUTS_SHA256 = "57b53d9c5326f238e0c6a27381fd33dd2e7066e590ce41fe30a8db7bccc1c9ea"


def physical9(s):
    return [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_uid, s.st_gid,
            s.st_size, s.st_mtime_ns, s.st_ctime_ns]


def fixed(path, expected=None):
    before = path.lstat()
    assert stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink()
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    after = path.lstat()
    assert physical9(before) == physical9(after)
    value = dict(bytes=before.st_size, sha256=digest, physical9=physical9(before))
    if expected:
        assert {key: value[key] for key in ("bytes", "sha256")} == expected
    return value


def save(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, sort_keys=True, indent=2)
        stream.write("\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", required=True)
    parser.add_argument("--wheel", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    repository, wheel, output = map(Path, (args.repository, args.wheel, args.output))
    assert all(p.is_absolute() for p in (repository, wheel, output))
    output.mkdir(parents=True, exist_ok=False)
    here = Path(__file__).absolute().parent
    restore, inputs_path = here / "restore.py", here / "INPUTS.json"
    restore_before = fixed(restore)
    manifest_before = fixed(inputs_path)
    assert restore_before["sha256"] == RESTORE_SHA256
    assert manifest_before["sha256"] == INPUTS_SHA256
    inputs = json.loads(inputs_path.read_bytes())
    source_before = {relative: fixed(repository / relative, pin)
                     for relative, pin in inputs["files"].items()}
    wheel_pin = {key: inputs["wheel"][key] for key in ("bytes", "sha256")}
    wheel_before = fixed(wheel, wheel_pin)
    rows = []

    def fresh(name):
        target = output / name
        target.mkdir()
        for relative, pin in inputs["files"].items():
            destination = target / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(repository / relative, destination)
            fixed(destination, pin)
        assert not (target / "build").exists()
        return target

    def run(name, target, expected_code, expected_mode=None):
        observation = output / ("control-" + name)
        command = [sys.executable, "-I", "-S", "-B", str(restore),
                   "--repository", str(target), "--wheel", str(wheel),
                   "--output", str(observation)]
        started = time.time_ns()
        result = subprocess.run(command, stdin=subprocess.DEVNULL,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                timeout=120, check=False)
        ended = time.time_ns()
        (output / (name + ".stdout")).write_bytes(result.stdout)
        (output / (name + ".stderr")).write_bytes(result.stderr)
        report = json.loads((observation / "report.json").read_bytes())
        assert result.returncode == expected_code and result.stderr == b""
        if expected_code == 0:
            assert report["status"] == "PASS_ORIGINAL_DEPENDENCIES_ONLY"
            assert report["mode"] == expected_mode and report["all_inputs_unchanged"]
        else:
            assert report["status"] == "FAIL_ORIGINAL_DEPENDENCY_RESTORATION"
        assert not report["profiles_qualified"] and not report["source_admission_qualified"]
        assert not report["default_promotion_qualified"] and not report["installation_performed"]
        row = dict(name=name, command=command, exit_code=result.returncode,
                   expected_exit_code=expected_code, status=report["status"],
                   mode=report.get("mode"), started_ns=started, ended_ns=ended,
                   report=fixed(observation / "report.json"))
        rows.append(row)
        print(json.dumps(row), flush=True)
        return report

    missing = fresh("missing-build-consumer")
    installed = run("missing-build", missing, 0, "restored_missing_dependency")
    destination = missing / inputs["wheel"]["path"]
    before_rerun = fixed(destination, wheel_pin)
    run("exact-rerun", missing, 0, "verified_existing_dependency")
    assert fixed(destination, wheel_pin) == before_rerun
    assert before_rerun["physical9"][:2] != wheel_before["physical9"][:2]

    conflict = fresh("conflicting-wheel-consumer")
    conflict_wheel = conflict / inputs["wheel"]["path"]
    conflict_wheel.parent.mkdir()
    conflict_wheel.write_bytes(b"not-the-original-wheel\n")
    conflict_before = fixed(conflict_wheel)
    failed = run("conflicting-destination", conflict, 2)
    assert "fixed original bytes required:" in failed["error"]
    assert fixed(conflict_wheel) == conflict_before

    old_wheel_before = fixed(repository / inputs["wheel"]["path"], wheel_pin)
    run("actual-original-consumer", repository, 0, "verified_existing_dependency")
    assert fixed(repository / inputs["wheel"]["path"], wheel_pin) == old_wheel_before
    source_after = {relative: fixed(repository / relative, pin)
                    for relative, pin in inputs["files"].items()}
    assert source_after == source_before and fixed(wheel, wheel_pin) == wheel_before
    assert fixed(restore) == restore_before and fixed(inputs_path) == manifest_before
    report = dict(schema="heptatorch.original-source33.dependency5.controls.v1",
                  status="PASS_DEPENDENCY_RESTORATION_CONTROLS_ONLY",
                  controls=4, passed=4, failed=0, rows=rows,
                  originals_before=source_before, originals_after=source_after,
                  source_wheel_before=wheel_before, source_wheel_after=fixed(wheel, wheel_pin),
                  actual_consumer_wheel_before=old_wheel_before,
                  actual_consumer_wheel_after=fixed(repository / inputs["wheel"]["path"], wheel_pin),
                  all_inputs_unchanged=True, profiles_qualified=False,
                  source_admission_qualified=False, numerical_execution_performed=False,
                  default_promotion_qualified=False, original33_still_required=True)
    save(output / "report.json", report)
    print(json.dumps(dict(status=report["status"], controls=4,
                          report=fixed(output / "report.json"))), flush=True)


if __name__ == "__main__":
    main()
