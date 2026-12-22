#!/usr/bin/env python3
"""Reproduce the qualified 35-unit joint session image from the pinned peer basis."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time


def require(condition, message):
    if not condition:
        raise ValueError(message)


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def phase(output, name, argv, timeout, request=None):
    command = [str(value) for value in argv]
    raw = None if request is None else (json.dumps(request, sort_keys=True) + "\n").encode()
    record = {"argv": command, "timeout_seconds": timeout}
    if raw is not None:
        (output / (name + ".stdin.json")).write_bytes(raw)
        record["stdin_sha256"] = hashlib.sha256(raw).hexdigest()
    save(output / (name + "-request.json"), record)
    started = time.monotonic()
    with (output / (name + ".stdout")).open("wb") as out, (output / (name + ".stderr")).open("wb") as err:
        process = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=out, stderr=err, start_new_session=True)
        timed_out = False
        try:
            process.communicate(raw, timeout=timeout)
        except subprocess.TimeoutExpired:
            timed_out = True
            os.killpg(process.pid, signal.SIGKILL)
            process.communicate()
    record.update(exit_code=process.returncode, timed_out=timed_out, seconds=time.monotonic() - started)
    save(output / (name + "-terminal.json"), record)
    require(process.returncode == 0 and not timed_out, name + " failed; its complete process records are retained")
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--peer-basis", type=Path, required=True)
    parser.add_argument("--compiler", type=Path, required=True)
    parser.add_argument("--linker", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--timeout", type=int, default=600)
    args = parser.parse_args()
    require(args.timeout > 0, "timeout must be positive")
    home = Path(__file__).resolve().parent
    output = args.output.absolute()
    require(not output.exists() and not output.is_symlink(), "output must be new")
    output.mkdir(parents=True)
    expected_raw = (home / "expected-products.json").read_bytes()
    expected = json.loads(expected_raw)
    report = {"schema": "heptatorch.joint-session-build.v1", "status": "RUNNING", "phases": [],
              "runtime_qualified": False, "default_runtime_changed": False,
              "full_pytorch_rewrite_complete": False}
    save(output / "report.json", report)
    started = time.monotonic()
    try:
        report["phases"].append(phase(output, "compose", [sys.executable, "-I", "-S", "-B", home / "apply.py",
            "--parent", args.peer_basis.resolve(strict=True), "--output", output / "source"], args.timeout))
        basis = output / "source/basis"
        source = basis / "tools/current_runtime/source"
        report["phases"].append(phase(output, "cold", [sys.executable, "-I", "-S", "-B",
            basis / "tools/current_runtime/build.py", "--manifest", source / "manifest.json",
            "--source-root", source, "--compiler", args.compiler.resolve(strict=True),
            "--linker", args.linker.resolve(strict=True), "--output", output / "cold"], args.timeout))
        report["phases"].append(phase(output, "relocations", [sys.executable, "-I", "-S", "-B",
            home.parent / "gelu_f64_joint_v1/inspect_relocations.py"], args.timeout,
            {"root": str(output / "relocations"), "builds": {"joint_session": str(output / "cold")}}))
        cold = json.loads((output / "cold/build.json").read_bytes())
        census = json.loads((output / "relocations/report.json").read_bytes())
        require(cold["status"] == "PASS_NATIVE_BUILD_ONLY" and cold["functions"] == 3893
                and len(cold["units"]) == 35 and len(cold["processes"]) == 36
                and not cold["objects_reused"] and cold["all_inputs_unchanged"], "incomplete cold build")
        require(all(p["started"] and p["exit_code"] == 0 and p["stdout_EOF"] and p["stderr_EOF"]
                    for p in cold["processes"]), "incomplete native process termination")
        for key in ("source_sha256", "manifest_sha256", "compiler_sha256", "linker_sha256", "native_bytes",
                    "native_sha256", "limits", "stack"):
            require(cold[key] == expected[key], "frozen native product differs: " + key)
        actual_objects = {u["name"]: {key: u[key] for key in
                          ("object_bytes", "object_sha256", "source_sha256")} for u in cold["units"]}
        require(actual_objects == expected["objects"], "one or more complete object products differ")
        actual_calls = census["builds"]["joint_session"]["undefined_symbol_relocations"]
        require(census["status"] == "PASS_EXACT_BUILD_OBJECTS" and actual_calls == 32728
                and actual_calls == expected["actual_elf_external_calls"], "ELF call census differs")
        require(hashlib.sha256((output / "cold/heptatorch").read_bytes()).hexdigest() == expected["native_sha256"],
                "complete native image differs")
        require((home / "expected-products.json").read_bytes() == expected_raw, "frozen products changed during build")
        report.update(status="PASS_JOINT_SESSION_COLD_BUILD", source_sha256=cold["source_sha256"],
                      native_sha256=cold["native_sha256"], source_functions=3893, compilation_units=35,
                      actual_elf_external_calls=actual_calls, external_call_headroom=32768 - actual_calls,
                      objects_reused=False, all_35_frozen_objects_matched=True, limits=cold["limits"],
                      expected_products_sha256=hashlib.sha256(expected_raw).hexdigest())
    except Exception as error:
        report.update(status="FAIL", error=repr(error), seconds=time.monotonic() - started)
        save(output / "report.json", report)
        raise
    report["seconds"] = time.monotonic() - started
    save(output / "report.json", report)
    print(json.dumps({key: report[key] for key in ("status", "native_sha256", "source_functions",
                      "actual_elf_external_calls", "seconds")}, sort_keys=True))


if __name__ == "__main__":
    main()
