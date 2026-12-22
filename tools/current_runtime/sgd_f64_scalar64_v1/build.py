#!/usr/bin/env python3
"""Cold-build binary64 SGD from the complete qualified joint runtime."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time


def require(value, message):
    if not value:
        raise ValueError(message)


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def phase(output, name, command, timeout, stdin=None):
    request = {"argv": [str(item) for item in command], "timeout_seconds": timeout}
    raw = None if stdin is None else (json.dumps(stdin, sort_keys=True) + "\n").encode()
    if raw is not None:
        (output / (name + ".stdin.json")).write_bytes(raw)
        request["stdin_sha256"] = hashlib.sha256(raw).hexdigest()
    save(output / (name + "-request.json"), request)
    started = time.monotonic()
    with (output / (name + ".stdout")).open("wb") as out, (output / (name + ".stderr")).open("wb") as err:
        process = subprocess.Popen(request["argv"], stdin=subprocess.PIPE, stdout=out, stderr=err,
                                   start_new_session=True)
        timed_out = False
        try:
            process.communicate(raw, timeout=timeout)
        except subprocess.TimeoutExpired:
            timed_out = True
            os.killpg(process.pid, signal.SIGKILL)
            process.communicate()
    result = {**request, "exit_code": process.returncode, "timed_out": timed_out,
              "seconds": time.monotonic() - started}
    save(output / (name + "-terminal.json"), result)
    require(process.returncode == 0 and not timed_out, name + " failed; inspect its preserved process records")
    return result


def main():
    home = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--parent-build", type=Path, help="completed gelu_f64_joint_v1 build directory")
    group.add_argument("--archive", type=Path, help="original Joint3892 scientific archive")
    group.add_argument("--packet", type=Path, help="original Joint3892 packet directory")
    parser.add_argument("--timeout", type=int, default=600)
    args = parser.parse_args()
    require(args.timeout > 0, "timeout must be positive")
    output = args.output.absolute()
    require(not output.exists() and not output.is_symlink(), "output must be new")
    output.mkdir(parents=True)
    report = {"schema": "heptatorch.sgd-f64-scalar64-build.v1", "status": "RUNNING", "phases": [],
              "default_runtime_changed": False, "native_numerical_validation_executed": False,
              "full_pytorch_rewrite_complete": False}
    save(output / "report.json", report)
    started = time.monotonic()
    try:
        joint_entry = home.parent / "gelu_f64_joint_v1"
        if args.parent_build:
            parent = args.parent_build.resolve(strict=True)
        else:
            parent = output / "parent"
            command = [sys.executable, "-I", "-S", "-B", joint_entry / "build.py", "--output", parent,
                       "--timeout", str(args.timeout)]
            if args.archive:
                command += ["--archive", args.archive.absolute()]
            if args.packet:
                command += ["--packet", args.packet.absolute()]
            report["phases"].append(phase(output, "parent", command, args.timeout))
        parent_report = json.loads((parent / "report.json").read_bytes())
        require(parent_report["status"] == "PASS_GELU_F64_JOINT_COLD_BUILD"
                and parent_report["native_sha256"] == "ca20155014c0d2001d93ee39c044925262618a7049c27691c1251ad6029acea7",
                "completed qualified joint parent required")
        report["phases"].append(phase(output, "compose", [sys.executable, "-I", "-S", "-B", home / "apply.py",
            "--parent", parent / "joint/basis", "--output", output / "candidate"], args.timeout))
        source = output / "candidate/basis/tools/current_runtime/source"
        report["phases"].append(phase(output, "cold", [sys.executable, "-I", "-S", "-B",
            output / "candidate/basis/tools/current_runtime/build.py", "--manifest", source / "manifest.json",
            "--source-root", source, "--compiler", parent / "base/toolchain/stack-module-compiler",
            "--linker", parent / "base/toolchain/stack-linker-session", "--output", output / "cold"], args.timeout))
        report["phases"].append(phase(output, "relocations", [sys.executable, "-I", "-S", "-B",
            joint_entry / "inspect_relocations.py"], args.timeout,
            {"root": str(output / "relocations"), "builds": {"sgd_scalar64": str(output / "cold")}}))
        cold = json.loads((output / "cold/build.json").read_bytes())
        source_report = json.loads((output / "candidate/source-report.json").read_bytes())
        census = json.loads((output / "relocations/report.json").read_bytes())
        expected_path = home / "expected-products.json"
        expected_raw = expected_path.read_bytes()
        expected = json.loads(expected_raw)
        actual = census["builds"]["sgd_scalar64"]["undefined_symbol_relocations"]
        require(cold["status"] == "PASS_NATIVE_BUILD_ONLY" and cold["functions"] == 3860
                and len(cold["limits"]) == 14 and len(cold["processes"]) == 32
                and all(row["started"] and row["exit_code"] == 0 for row in cold["processes"])
                and not cold["objects_reused"] and cold["all_inputs_unchanged"],
                "incomplete fresh native build")
        require(cold["limits"] == source_report["limits"] and actual <= 32768,
                "original native resource limits exceeded")
        require(hashlib.sha256((output / "cold/heptatorch").read_bytes()).hexdigest() == cold["native_sha256"],
                "native image differs from its build record")
        for key in ("source_sha256", "manifest_sha256", "compiler_sha256", "linker_sha256",
                    "native_bytes", "native_sha256", "limits", "stack"):
            require(cold[key] == expected[key], "frozen product differs: " + key)
        actual_objects = {unit["name"]: {key: unit[key] for key in
                          ("object_bytes", "object_sha256", "source_sha256")} for unit in cold["units"]}
        require(actual_objects == expected["objects"] and actual == expected["actual_elf_external_calls"],
                "frozen object products or ELF relocation count differ")
        report.update(status="PASS_F64_SGD_SCALAR64_COLD_BUILD", source_functions=3860,
                      compilation_units=31, native_processes=32, objects_reused=False,
                      source_sha256=cold["source_sha256"], native_sha256=cold["native_sha256"],
                      actual_elf_external_calls=actual, external_call_headroom=32768 - actual,
                      limits=cold["limits"], expected_products_sha256=hashlib.sha256(expected_raw).hexdigest(),
                      all_frozen_products_matched=True, seconds=time.monotonic() - started)
    except Exception as error:
        report.update(status="FAIL", error=str(error), seconds=time.monotonic() - started)
        save(output / "report.json", report)
        raise
    save(output / "report.json", report)
    print(json.dumps({key: report[key] for key in ("status", "native_sha256", "source_functions",
                      "actual_elf_external_calls", "seconds")}, sort_keys=True))


if __name__ == "__main__":
    main()
