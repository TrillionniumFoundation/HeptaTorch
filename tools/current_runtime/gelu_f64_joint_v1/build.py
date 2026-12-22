#!/usr/bin/env python3
"""Rebuild the qualified GELU/F64 joint image from the public source capsules."""

import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import signal
import stat
import subprocess
import sys
import time

PHYSICAL = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
            "st_size", "st_mtime_ns", "st_ctime_ns")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def save(path, value):
    path.write_bytes(encode(value))


def read(path):
    info = path.lstat()
    require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1,
            "ordinary single-link input required: " + str(path))
    before = {key: str(getattr(info, key)) for key in PHYSICAL}
    raw = path.read_bytes()
    after = {key: str(getattr(path.lstat(), key)) for key in PHYSICAL}
    require(before == after, "input changed while reading: " + str(path))
    return raw, {"bytes": len(raw), "sha256": digest(raw), "physical": before}


def inputs(home, roots):
    index_raw, index_state = read(home / "INPUTS.json")
    index = json.loads(index_raw)
    states = {str(home / "INPUTS.json"): index_state}
    for entry in index["files"]:
        relative = PurePosixPath(entry["path"])
        require(not relative.is_absolute() and ".." not in relative.parts,
                "invalid input index path")
        path = roots[entry["root"]] / str(relative)
        raw, state = read(path)
        require(state["bytes"] == entry["bytes"] and state["sha256"] == entry["sha256"],
                "public input differs: " + str(path))
        require(str(path) not in states, "duplicate indexed input")
        states[str(path)] = state
    require(index["upstream_capsule_files"] == 37, "upstream capsule count differs")
    return states


def phase(output, name, argv, timeout, stdin=None):
    request = {"argv": [str(value) for value in argv], "timeout_seconds": timeout}
    raw = b"" if stdin is None else encode(stdin)
    if stdin is not None:
        (output / (name + ".stdin.json")).write_bytes(raw)
        request["stdin"] = {"bytes": len(raw), "sha256": digest(raw)}
    save(output / (name + "-request.json"), request)
    started = time.monotonic()
    with (output / (name + ".stdout")).open("wb") as out, (output / (name + ".stderr")).open("wb") as err:
        process = subprocess.Popen(request["argv"], stdin=subprocess.PIPE,
                                   stdout=out, stderr=err, start_new_session=True)
        timed_out = False
        try:
            process.communicate(raw, timeout=timeout)
        except subprocess.TimeoutExpired:
            timed_out = True
            os.killpg(process.pid, signal.SIGKILL)
            process.communicate()
    request.update(exit_code=process.returncode, timed_out=timed_out,
                   seconds=time.monotonic() - started)
    save(output / (name + "-terminal.json"), request)
    require(process.returncode == 0 and not timed_out,
            name + " failed; inspect preserved stdout, stderr and terminal record")
    return request


def verify(home, output, original_inputs, report, started):
    expected = json.loads((home / "expected-products.json").read_bytes())
    cold = json.loads((output / "cold/build.json").read_bytes())
    require(cold["status"] == "PASS_NATIVE_BUILD_ONLY", "cold build did not pass")
    for key in ("native_sha256", "native_bytes", "source_sha256", "manifest_sha256",
                "functions", "blocks", "instructions", "units_planned", "limits",
                "compiler_sha256", "linker_sha256", "stack_inspector_sha256", "stack"):
        require(cold[key] == expected[key], "cold product field differs: " + key)
    require(len(cold["limits"]) == 14 and cold["complete_core_bodies_matched"] == 3858,
            "whole-body or original-limit verification differs")
    require(cold["all_inputs_unchanged"] and not cold["objects_reused"],
            "cold input identity/reuse check failed")
    processes = cold["processes"]
    require(len(processes) == 32 and all(p["started"] and p["exit_code"] == 0 for p in processes),
            "expected 31 fresh compiler processes and one fresh linker")
    objects = {u["name"]: {"sha256": u["object_sha256"], "bytes": u["object_bytes"]}
               for u in cold["units"]}
    require(objects == expected["objects"] and len(objects) == 31,
            "one or more complete cold objects differ")
    require(digest((output / "cold/heptatorch").read_bytes()) == expected["native_sha256"],
            "whole cold ELF differs")
    census = json.loads((output / "elf-census/report.json").read_bytes())
    joint = census["builds"]["joint"]
    require(census["status"] == "PASS_EXACT_BUILD_OBJECTS"
            and joint["native_sha256"] == expected["native_sha256"]
            and joint["undefined_symbol_relocations"] == expected["external_calls"] == 32490,
            "actual ELF relocation count differs")
    after = {path: read(Path(path))[1] for path in original_inputs}
    require(original_inputs == after, "public inputs changed during build")
    save(output / "inputs-after.json", after)
    report.update(status="PASS_GELU_F64_JOINT_COLD_BUILD", native_sha256=expected["native_sha256"],
                  native_bytes=expected["native_bytes"], source_sha256=expected["source_sha256"],
                  manifest_sha256=expected["manifest_sha256"], source_functions=3858,
                  compilation_units=31, native_processes=32, objects_compared=31,
                  actual_elf_external_calls=32490, external_call_headroom=278,
                  all_public_input_bytes_and_nine_physical_fields_unchanged=True,
                  seconds=time.monotonic() - started)


def main():
    home = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="new output directory")
    archive = parser.add_mutually_exclusive_group()
    archive.add_argument("--archive", type=Path, help="original verified scientific-atoms.tar.xz")
    archive.add_argument("--packet", type=Path, help="original frozen packet directory")
    parser.add_argument("--materializer", type=Path, default=home.parent / "joint3892_developer_v1/materialize.py")
    parser.add_argument("--partition", type=Path, default=home.parent / "joint_call_partition_r36_v1")
    parser.add_argument("--gelu", type=Path, default=home.parent / "gelu_onednn_f32_source_v3")
    parser.add_argument("--f64", type=Path, default=home.parent / "f64_scalar_broadcast_vjp_v1")
    parser.add_argument("--timeout", type=int, default=600, help="seconds allowed per phase")
    args = parser.parse_args()
    require(args.timeout > 0, "timeout must be positive")
    output = args.output.absolute()
    require(not output.exists() and not output.is_symlink(), "output must be absent")
    output.mkdir(parents=True)
    started = time.monotonic()
    report = {"schema": "heptatorch.gelu-f64-joint-cold-entry.v1", "status": "RUNNING",
              "phases": [], "placement_search_executed": False, "default_runtime_changed": False,
              "native_image_executed": False, "torch_executed": False,
              "runtime_qualified": False, "full_pytorch_rewrite_complete": False}
    save(output / "report.json", report)
    try:
        roots = {"home": home, "materializer": args.materializer.resolve().parent,
                 "partition": args.partition.resolve(), "gelu": args.gelu.resolve(),
                 "f64": args.f64.resolve()}
        original = inputs(home, roots)
        save(output / "inputs-before.json", original)
        command = [sys.executable, "-I", "-S", "-B", args.materializer.absolute(), "--output", output / "base"]
        if args.archive:
            command += ["--archive", args.archive.absolute()]
        else:
            command += ["--packet", (args.packet or home.parent / "abs_softplus_logsigmoid_joint_v1").absolute()]
        report["phases"].append(phase(output, "materialize", command, args.timeout))
        jobs = [
            ("partition", [roots["partition"] / "apply.py", "--parent", output / "base/source", "--output", output / "partition"]),
            ("gelu", [roots["gelu"] / "apply.py", "--parent", output / "partition/candidate", "--output", output / "gelu"]),
            ("f64", [roots["f64"] / "apply_delta.py", "--base-source", output / "base/source", "--output", output / "f64"]),
            ("compose", [home / "apply.py", "--gelu-parent", output / "gelu/basis", "--f64-source",
                         output / "f64/tools/current_runtime/source/runtime.hepta", "--output", output / "joint"]),
        ]
        for name, command in jobs:
            report["phases"].append(phase(output, name, [sys.executable, "-I", "-S", "-B", *command], args.timeout))
        source = output / "joint/basis/tools/current_runtime/source"
        report["phases"].append(phase(output, "cold", [sys.executable, "-I", "-S", "-B",
            output / "joint/basis/tools/current_runtime/build.py", "--manifest", source / "manifest.json",
            "--source-root", source, "--compiler", output / "base/toolchain/stack-module-compiler",
            "--linker", output / "base/toolchain/stack-linker-session", "--output", output / "cold"], args.timeout))
        report["phases"].append(phase(output, "elf-census", [sys.executable, "-I", "-S", "-B",
            home / "inspect_relocations.py"], args.timeout,
            {"root": str(output / "elf-census"), "builds": {"joint": str(output / "cold")}}))
        verify(home, output, original, report, started)
    except Exception as error:
        report.update(status="FAIL", error=str(error), seconds=time.monotonic() - started)
        save(output / "report.json", report)
        raise
    save(output / "report.json", report)
    print(json.dumps({key: report[key] for key in ("status", "native_sha256", "source_functions",
                      "compilation_units", "actual_elf_external_calls", "seconds")}, sort_keys=True))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(json.dumps({"status": "FAIL", "error": str(error)}), file=sys.stderr)
        raise SystemExit(1)
