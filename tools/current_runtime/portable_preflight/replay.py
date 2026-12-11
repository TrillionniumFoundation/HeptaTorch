#!/usr/bin/env python3
"""Re-run a frozen Common1217 compiler preflight from a closed input capsule.

All original Python, JSON and HIA bytes remain unchanged. Bubblewrap presents
the capsule at the original absolute names in a private, read-only namespace.
The host's original /home is never mounted. No linker, cold build, numerical
runtime, Torch reference, or qualification controller is launched here.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import stat
import subprocess
import sys
import time

PROFILE = {
    "name": "common1217-inputs-v2",
    "report_sha256": "ebbd0f88d2272ad80bd51f8d36b3e2fe4633defb7f92416d821fb0adf9f14ef1",
    "source_sha256": "00c1e41e006c12cd4807a5513a0a2e50f0e5030bcf22a095f4ca736c2c11b084",
    "compiler_sha256": "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f",
    "project_sha256": "7867c67d06d1d57e087254cdfaca59b6f85b72eeb3e1e720dfb4ec4d6c09b219",
    "contract_sha256": "abd85099b8e8a64f6b65a91c7a90de70f5ec0c1f21687d0ada6b5f34efc43ce9",
    "preflight_sha256": "c3538a9fbcdf7896e20c316bb8cbe7881406d5c720ccf36b56162f4e7bd68e63",
    "repository": "/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch",
    "source": "/home/qq/heptatorch-work/20261210-96be4b2d/common1217-source-v2/formal-v1/aggregate-input.hepta",
    "compiler": "/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/stack-module-compiler",
    "candidate": "tools/current_runtime/integrated_activation1217_common_inputs_v2",
    "status": "PASS_FIXED1217_COMMON_GLOBAL_SSA_AND_ALL_DECLARED_NATIVE_COMPILER_UNITS_ONLY",
    "functions": 1217,
    "units": 24,
    "input_files": 1413,
    "input_bytes": 93823152,
}
SCHEMA = "heptatorch.frozen-preflight-capsule.v1"
RUN_SCHEMA = "heptatorch.frozen-preflight-capsule-run.v1"

def need(value, message):
    if not value:
        raise ValueError(message)

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def write_new(path, raw, mode=0o644):
    with path.open("xb") as stream:
        stream.write(raw)
    path.chmod(mode)

def canonical_origin(value):
    need(isinstance(value, str), "input locator must be a string")
    path = PurePosixPath(value)
    need(path.is_absolute() and str(path) == value and
         path.parts[:2] == ("/", "home") and
         not {"", ".", ".."} & set(path.parts[1:]) and "\\" not in value,
         "only canonical absolute /home input names are admitted")
    return path

def read_regular(path, expected=None):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path,
         "input path must be canonical and contain no symlinks")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         "input must be a regular single-link file")
    raw = path.read_bytes()
    after = path.lstat()
    identity = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_nlink,
                          s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    need(identity(before) == identity(after) and len(raw) == before.st_size,
         "complete input changed during reading")
    if expected is not None:
        need(digest(raw) == expected, "complete input SHA256 mismatch: " + str(path))
    return raw, stat.S_IMODE(before.st_mode)

def read_report(raw):
    need(digest(raw) == PROFILE["report_sha256"], "frozen input-report SHA256 mismatch")
    report = json.loads(raw)
    for key in ("status", "source_sha256", "compiler_sha256", "functions", "units"):
        need(report[key] == PROFILE[key], "original preflight profile: " + key)
    for key in ("linker_executed", "native_runtime_executed",
                "numerical_qualification_transferred", "objects_reused_by_cold_build",
                "full_pytorch_rewrite_complete"):
        need(report[key] is False, "original scope must remain false: " + key)
    entries = report["input_manifest"]
    need(isinstance(entries, dict) and len(entries) == PROFILE["input_files"],
         "complete original input population")
    need(sum(row["bytes"] for row in entries.values()) == PROFILE["input_bytes"],
         "complete original input-byte denominator")
    for origin, row in entries.items():
        canonical_origin(origin)
        need(set(row) == {"bytes", "sha256"} and type(row["bytes"]) is int and
             row["bytes"] >= 0 and isinstance(row["sha256"], str) and
             len(row["sha256"]) == 64 and set(row["sha256"]) <= set("0123456789abcdef"),
             "canonical complete input entry")
    candidate = PROFILE["repository"] + "/" + PROFILE["candidate"] + "/"
    for origin, pin in (
        (PROFILE["source"], PROFILE["source_sha256"]),
        (PROFILE["compiler"], PROFILE["compiler_sha256"]),
        (candidate + "project.py", PROFILE["project_sha256"]),
        (candidate + "source-contract.json", PROFILE["contract_sha256"]),
        (candidate + "preflight.py", PROFILE["preflight_sha256"]),
    ):
        need(origin in entries and entries[origin]["sha256"] == pin,
             "pinned original candidate role: " + origin)
    return report

def capsule_path(root, origin):
    parts = canonical_origin(origin).parts[1:]
    return root / "root" / Path(*parts)

def pack(report_path, output, input_root=Path("/")):
    report_raw, _ = read_regular(report_path)
    report = read_report(report_raw)
    output = output.absolute()
    input_root = input_root.resolve(strict=True)
    need(output.resolve(strict=False) == output, "canonical new output")
    output.mkdir(parents=True, exist_ok=False)
    entries = {}
    for origin, record in sorted(report["input_manifest"].items()):
        source = input_root / Path(*canonical_origin(origin).parts[1:])
        raw, mode = read_regular(source, record["sha256"])
        need(len(raw) == record["bytes"], "entire original input byte count")
        destination = capsule_path(output, origin)
        destination.parent.mkdir(parents=True, exist_ok=True)
        write_new(destination, raw, mode)
        entries[origin] = dict(record, mode=mode)
    write_new(output / "input-report.json", report_raw)
    manifest = dict(schema=SCHEMA, profile=PROFILE["name"],
                    input_report_sha256=PROFILE["report_sha256"],
                    source_sha256=PROFILE["source_sha256"],
                    functions=PROFILE["functions"], units=PROFILE["units"],
                    input_files=len(entries),
                    input_bytes=sum(row["bytes"] for row in entries.values()),
                    entries=entries, original_bytes_modified=False,
                    compiler_executed=False, native_runtime_executed=False,
                    numerical_qualification_transferred=False)
    manifest_raw = encoded(manifest)
    write_new(output / "manifest.json", manifest_raw)
    pin = digest(manifest_raw)
    verify(output, pin)
    return dict(status="PASS_FROZEN_INPUT_CAPSULE_ONLY", capsule=str(output),
                manifest_sha256=pin, input_files=len(entries),
                input_bytes=manifest["input_bytes"], native_runtime_executed=False)

def verify(root, manifest_sha256):
    root = root.resolve(strict=True)
    raw, _ = read_regular(root / "manifest.json", manifest_sha256)
    manifest = json.loads(raw)
    report_raw, _ = read_regular(root / "input-report.json", PROFILE["report_sha256"])
    report = read_report(report_raw)
    expected_keys = {"schema", "profile", "input_report_sha256", "source_sha256",
                     "functions", "units", "input_files", "input_bytes", "entries",
                     "original_bytes_modified", "compiler_executed",
                     "native_runtime_executed", "numerical_qualification_transferred"}
    need(set(manifest) == expected_keys and manifest["schema"] == SCHEMA and
         manifest["profile"] == PROFILE["name"], "whole capsule schema")
    for key in ("source_sha256", "functions", "units", "input_files", "input_bytes"):
        need(manifest[key] == PROFILE[key], "whole capsule profile: " + key)
    need(manifest["input_report_sha256"] == PROFILE["report_sha256"], "input-report pin")
    for key in ("original_bytes_modified", "compiler_executed",
                "native_runtime_executed", "numerical_qualification_transferred"):
        need(manifest[key] is False, "capsule has no execution credit")
    need(set(manifest["entries"]) == set(report["input_manifest"]),
         "all and only original input names")
    expected_files = {root / "manifest.json", root / "input-report.json"}
    for origin, row in manifest["entries"].items():
        need(set(row) == {"sha256", "bytes", "mode"} and
             type(row["mode"]) is int and 0 <= row["mode"] <= 0o777,
             "complete input and mode record")
        need({key: row[key] for key in ("sha256", "bytes")} == report["input_manifest"][origin],
             "original input entry unchanged")
        path = capsule_path(root, origin)
        data, mode = read_regular(path, row["sha256"])
        need(len(data) == row["bytes"] and mode == row["mode"],
             "complete capsule input bytes and mode")
        expected_files.add(path)
    actual_files = set()
    for directory, dirs, files in os.walk(root, followlinks=False):
        base = Path(directory)
        for name in dirs:
            need(not (base / name).is_symlink(), "no directory symlinks in capsule")
        for name in files:
            actual_files.add(base / name)
    need(actual_files == expected_files, "capsule has no extra or omitted files")
    return manifest

def python_runtime(executable):
    executable = executable.resolve(strict=True)
    raw, _ = read_regular(executable)
    query = "import json,sys;print(json.dumps(dict(version=list(sys.version_info[:2]),prefix=sys.prefix,base_prefix=sys.base_prefix)))"
    child = subprocess.run([str(executable), "-I", "-S", "-B", "-c", query],
                           capture_output=True, check=False, timeout=20)
    need(child.returncode == 0 and child.stderr == b"", "actual external CPython query")
    row = json.loads(child.stdout)
    need(row["version"] == [3, 12] and row["prefix"] == row["base_prefix"],
         "use a standalone CPython3.12 installation, not a virtual environment")
    runtime = Path(row["base_prefix"]).resolve(strict=True)
    relative = executable.relative_to(runtime)
    return dict(root=runtime, relative=relative, executable=executable,
                executable_sha256=digest(raw), stdout=child.stdout)

def namespace_command(bwrap, capsule, output, python):
    # No host root or host /home bind is permitted. Only system libraries and
    # the explicitly recorded interpreter are external to the frozen capsule.
    command = [str(bwrap), "--die-with-parent", "--new-session", "--unshare-all",
               "--clearenv", "--ro-bind", "/usr", "/usr"]
    for path in ("/lib", "/lib64"):
        if Path(path).exists():
            command.extend(("--ro-bind", path, path))
    command.extend(("--proc", "/proc", "--dev", "/dev", "--tmpfs", "/tmp",
                    "--ro-bind", str(capsule / "root/home"), "/home",
                    "--ro-bind", str(python["root"]), "/opt/heptatorch-python",
                    "--bind", str(output), "/output",
                    "--setenv", "PATH", "", "--setenv", "LC_ALL", "C.UTF-8",
                    "--chdir", PROFILE["repository"], "--",
                    str(Path("/opt/heptatorch-python") / python["relative"]),
                    "-I", "-S", "-B",
                    PROFILE["repository"] + "/" + PROFILE["candidate"] + "/preflight.py",
                    "--source", PROFILE["source"],
                    "--expected-source-sha256", PROFILE["source_sha256"],
                    "--output", "/output/preflight"))
    return command

def require_clean_compiler_completion(processes, stderr):
    need(stderr == b"", "original preflight emitted stderr")
    need(len(processes) == PROFILE["units"] and
         all(row["exit_code"] == 0 and row["stdout_EOF"] is True and
             row["stderr_EOF"] is True and row["stderr_bytes"] == 0 and
             row["timed_out"] is False for row in processes),
         "all original native compiler units passed without timeout")

def run(capsule, manifest_sha256, python_executable, output, timeout=1800):
    capsule = capsule.resolve(strict=True)
    verify(capsule, manifest_sha256)
    python = python_runtime(python_executable)
    executable = shutil.which("bwrap")
    need(executable is not None, "bubblewrap is required; no host-path fallback")
    bwrap = Path(executable).resolve(strict=True)
    bwrap_raw, _ = read_regular(bwrap)
    output = output.absolute()
    need(output.resolve(strict=False) == output and
         not output.is_relative_to(capsule), "new output outside the immutable capsule")
    output.mkdir(parents=True, exist_ok=False)
    command = namespace_command(bwrap, capsule, output, python)
    start = time.monotonic()
    result = dict(schema=RUN_SCHEMA, status="FAIL", profile=PROFILE["name"],
                  capsule_manifest_sha256=manifest_sha256,
                  original_input_report_sha256=PROFILE["report_sha256"],
                  source_sha256=PROFILE["source_sha256"],
                  original_preflight_sha256=PROFILE["preflight_sha256"],
                  original_compiler_sha256=PROFILE["compiler_sha256"],
                  interpreter_sha256=python["executable_sha256"],
                  interpreter_root=str(python["root"]),
                  bubblewrap_sha256=digest(bwrap_raw), argv=command,
                  original_modules_modified=False, verification_functions_replaced=False,
                  original_home_mounted=False, network_available=False,
                  linker_executed=False, cold_build_executed=False,
                  native_runtime_executed=False, numerical_qualification_transferred=False)
    try:
        with (output / "stdout").open("xb") as stdout, (output / "stderr").open("xb") as stderr:
            child = subprocess.run(command, stdin=subprocess.DEVNULL, stdout=stdout,
                                   stderr=stderr, timeout=timeout, check=False)
        result["exit_code"] = child.returncode
        need(child.returncode == 0, "original preflight failed in isolated capsule")
        report_raw, _ = read_regular(output / "preflight/report.json")
        report = json.loads(report_raw)
        for key in ("status", "source_sha256", "compiler_sha256", "functions", "units"):
            need(report[key] == PROFILE[key], "new actual preflight result: " + key)
        for key in ("linker_executed", "native_runtime_executed",
                    "numerical_qualification_transferred", "objects_reused_by_cold_build",
                    "full_pytorch_rewrite_complete"):
            need(report[key] is False, "new actual preflight scope: " + key)
        require_clean_compiler_completion(report["processes"], (output / "stderr").read_bytes())
        verify(capsule, manifest_sha256)
        read_regular(python["executable"], python["executable_sha256"])
        read_regular(bwrap, digest(bwrap_raw))
        result.update(status="PASS_FROZEN_PREFLIGHT_IN_RELOCATED_CAPSULE",
                      actual_report_sha256=digest(report_raw),
                      functions=report["functions"], units=report["units"],
                      compiler_executed=True, capsule_inputs_unchanged=True)
    except BaseException as error:
        result["error"] = type(error).__name__ + ": " + str(error)
        raise
    finally:
        result["seconds"] = time.monotonic() - start
        for name in ("stdout", "stderr"):
            path = output / name
            if path.exists():
                raw = path.read_bytes()
                result[name + "_bytes"] = len(raw)
                result[name + "_sha256"] = digest(raw)
        write_new(output / "relocation-report.json", encoded(result))
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    packing = commands.add_parser("pack")
    packing.add_argument("--original-report", type=Path, required=True)
    packing.add_argument("--input-root", type=Path, default=Path("/"))
    packing.add_argument("--output", type=Path, required=True)
    checking = commands.add_parser("verify")
    checking.add_argument("--capsule", type=Path, required=True)
    checking.add_argument("--manifest-sha256", required=True)
    running = commands.add_parser("run")
    running.add_argument("--capsule", type=Path, required=True)
    running.add_argument("--manifest-sha256", required=True)
    running.add_argument("--python", type=Path, required=True)
    running.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "pack":
        result = pack(args.original_report, args.output, args.input_root)
    elif args.command == "verify":
        manifest = verify(args.capsule, args.manifest_sha256)
        result = dict(status="PASS_FROZEN_INPUT_CAPSULE_ONLY",
                      input_files=manifest["input_files"], input_bytes=manifest["input_bytes"],
                      native_runtime_executed=False)
    else:
        result = run(args.capsule, args.manifest_sha256, args.python, args.output)
    print(json.dumps(result, sort_keys=True), flush=True)

if __name__ == "__main__":
    main()
