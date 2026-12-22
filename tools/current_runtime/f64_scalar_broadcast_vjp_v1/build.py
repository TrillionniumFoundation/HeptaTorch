#!/usr/bin/env python3
"""Restore the frozen joint runtime, apply the HIA delta, and cold-build it."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

EXPECTED_SOURCE = "79519d09441065ea08160087a9cace1c6710243825a42c831b529b44cefde897"
EXPECTED_MANIFEST = "48f67a4ecd6c54fa1b9c51737d6e6af5d8004e04806aadc32d49dd0a930a7b02"
EXPECTED_IMAGE = "7a8ca50004adc92456114f9ad86c02588dab85afd1c818331166f35436bf156a"
LIMITS = {
    "blocks": 2560, "blocks_per_function": 256, "functions": 256,
    "image_bytes": 16777216, "instructions": 8192, "link_bytes": 33554432,
    "object_bytes": 1048576, "objects": 64, "parameters": 16, "results": 3,
    "source_bytes": 1048576, "stack_bytes": 8388608,
    "stack_path_bytes": 8384512, "stack_reserve_bytes": 4096,
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def run_phase(output, name, argv, timeout):
    """Preserve complete streams and a terminal record, including failures."""
    record = {"argv": [str(value) for value in argv], "timeout_seconds": timeout}
    write_json(output / (name + "-request.json"), record)
    started = time.monotonic()
    with (output / (name + ".stdout")).open("wb") as out, (output / (name + ".stderr")).open("wb") as err:
        process = subprocess.Popen(record["argv"], stdout=out, stderr=err, start_new_session=True)
        timed_out = False
        try:
            code = process.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            timed_out = True
            os.killpg(process.pid, signal.SIGKILL)
            code = process.wait()
    record.update(exit_code=code, timed_out=timed_out, seconds=time.monotonic() - started)
    write_json(output / (name + "-terminal.json"), record)
    require(code == 0 and not timed_out, name + " failed; inspect the preserved process streams")
    return record


def main():
    home = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="new output directory")
    archive = parser.add_mutually_exclusive_group()
    archive.add_argument("--archive", type=Path, help="original verified scientific-atoms.tar.xz")
    archive.add_argument("--packet", type=Path, help="original frozen packet directory")
    parser.add_argument("--materializer", type=Path, default=home.parent / "joint3892_developer_v1/materialize.py")
    parser.add_argument("--timeout", type=int, default=600, help="seconds allowed per phase")
    args = parser.parse_args()
    require(args.timeout > 0, "timeout must be positive")
    output = args.output.absolute()
    require(not output.exists() and not output.is_symlink(), "output must be a new directory")
    output.mkdir(parents=True)
    started = time.monotonic()
    report = {
        "schema": "heptatorch.f64-scalar-broadcast-vjp-cold-entry.v1",
        "status": "RUNNING", "phases": [], "default_runtime_changed": False,
        "native_image_executed": False, "torch_executed": False,
        "runtime_qualified": False, "full_pytorch_rewrite_complete": False,
    }
    write_json(output / "report.json", report)
    try:
        inputs = {name: sha(home / name) for name in
                  ("build.py", "apply_delta.py", "old_f64binary.hepta", "ready.hepta", "sum_helpers.hepta")}
        command = [sys.executable, "-I", "-S", "-B", args.materializer.absolute(), "--output", output / "base"]
        if args.archive:
            command += ["--archive", args.archive.absolute()]
        else:
            packet = args.packet or home.parent / "abs_softplus_logsigmoid_joint_v1"
            command += ["--packet", packet.absolute()]
        report["phases"].append(run_phase(output, "materialize", command, args.timeout))
        report["phases"].append(run_phase(output, "apply-delta", [
            sys.executable, "-I", "-S", "-B", home / "apply_delta.py",
            "--base-source", output / "base/source", "--output", output / "source",
        ], args.timeout))
        source = output / "source/tools/current_runtime/source"
        require(sha(source / "runtime.hepta") == EXPECTED_SOURCE, "generated aggregate source differs")
        require(sha(source / "manifest.json") == EXPECTED_MANIFEST, "generated manifest differs")
        report["phases"].append(run_phase(output, "cold", [
            sys.executable, "-I", "-S", "-B", output / "source/tools/current_runtime/build.py",
            "--manifest", source / "manifest.json", "--source-root", source,
            "--compiler", output / "base/toolchain/stack-module-compiler",
            "--linker", output / "base/toolchain/stack-linker-session", "--output", output / "cold",
        ], args.timeout))
        verify_build(home, output, inputs, report, started)
    except Exception as error:
        report.update(status="FAIL", error=str(error), seconds=time.monotonic() - started)
        write_json(output / "report.json", report)
        raise
    write_json(output / "report.json", report)
    print(json.dumps({key: report[key] for key in
                      ("status", "native_sha256", "source_functions", "compilation_units", "seconds")}, sort_keys=True))


def verify_build(home, output, inputs, report, started):
    cold = json.loads((output / "cold/build.json").read_text())
    require(cold["status"] == "PASS_NATIVE_BUILD_ONLY", "native build did not pass")
    require(cold["limits"] == LIMITS, "frozen resource limits changed")
    require(cold["functions"] == 3852 and cold["units_planned"] == 31, "source partition differs")
    require(cold["complete_core_bodies_matched"] == 3852, "aggregate/unit inverse check failed")
    processes = cold["processes"]
    require(len(processes) == 32 and all(p["started"] and p["exit_code"] == 0 for p in processes),
            "expected 31 fresh compiler processes and one linker")
    require(cold["all_inputs_unchanged"] and not cold["objects_reused"], "cold build input identity failed")
    image = output / "cold/heptatorch"
    require(sha(image) == EXPECTED_IMAGE == cold["native_sha256"], "cold image identity differs")
    expected = json.loads((home / "validation/cold/build.json").read_text())
    actual_objects = {u["name"]: u["object_sha256"] for u in cold["units"]}
    expected_objects = {u["name"]: u["object_sha256"] for u in expected["units"]}
    require(actual_objects == expected_objects and len(actual_objects) == 31,
            "one or more cold object identities differ")
    require(inputs == {name: sha(home / name) for name in inputs},
            "public delta inputs changed during the build")
    report.update(
        status="PASS_F64_SCALAR_BROADCAST_COLD_BUILD", source_sha256=EXPECTED_SOURCE,
        manifest_sha256=EXPECTED_MANIFEST, native_sha256=EXPECTED_IMAGE,
        native_bytes=image.stat().st_size, source_functions=3852, compilation_units=31,
        native_processes=32, objects_compared=31, public_inputs=inputs,
        seconds=time.monotonic() - started,
    )


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(json.dumps({"status": "FAIL", "error": str(error)}), file=sys.stderr)
        raise SystemExit(1)
