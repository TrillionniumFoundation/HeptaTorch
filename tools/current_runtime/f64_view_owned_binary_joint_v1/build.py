#!/usr/bin/env python3
"""Rebuild the frozen F64 View/owned-gradient/binary union from the public r39 basis."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import subprocess
import sys
import time

PHYSICAL = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
            "st_size", "st_mtime_ns", "st_ctime_ns")
R39_BUILDER = "f2a87d9229ce57db2ea3d47d357f2a19a7ba8f025b8aa27745dc4e2df13474be"
COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"

def require(ok, message):
    if not ok:
        raise ValueError(message)

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()

def read(path):
    path = Path(path).resolve(strict=True)
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        raw = stream.read()
        after = os.fstat(stream.fileno())
    current = path.stat()
    state = {k: getattr(after, k) for k in PHYSICAL}
    require(all(getattr(before, k) == state[k] == getattr(current, k) for k in PHYSICAL),
            "file changed while reading: " + str(path))
    return raw, {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
                 "physical": state, "resolved": str(path)}

def save(path, value):
    Path(path).write_bytes(encode(value))

def main():
    home = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--archive", type=Path)
    group.add_argument("--packet", type=Path)
    group.add_argument("--r39-output", type=Path, help="reuse an independently verified public r39 output")
    parser.add_argument("--r39-builder", type=Path, default=home.parent / "f64_joint_native_r39_v1/build.py")
    parser.add_argument("--materializer", type=Path, default=home.parent / "joint3892_developer_v1/materialize.py")
    parser.add_argument("--partition", type=Path, default=home.parent / "joint_call_partition_r36_v1")
    parser.add_argument("--union-source", type=Path, default=home.parent / "resize_gelu_joint_source_r38_v1")
    parser.add_argument("--f64-partition", type=Path, default=home.parent / "f64_joint_partition_r39_v1")
    parser.add_argument("--timeout", type=int, default=600)
    args = parser.parse_args()
    require(args.timeout > 0, "timeout must be positive")
    output = args.output.absolute()
    require(not output.exists() and not output.is_symlink(), "output must be absent")
    output.mkdir(parents=True)
    started = time.monotonic()
    report = {"schema": "heptatorch.f64-view-owned-binary-cold-entry.v1", "status": "RUNNING",
              "phases": [], "native_image_executed": False, "torch_executed": False,
              "placement_search_executed": False, "runtime_qualified": False,
              "full_pytorch_rewrite_complete": False}
    bound = {}

    def bind(path, expected=None):
        actual = Path(path).resolve(strict=True)
        raw, state = read(actual)
        require(expected is None or state["sha256"] == expected, "input hash differs: " + str(actual))
        require(str(actual) not in bound or bound[str(actual)] == state, "input identity changed: " + str(actual))
        bound[str(actual)] = state
        return raw

    def phase(name, command, stdin=None):
        stage = output / "phases" / name
        stage.mkdir(parents=True)
        argv = [str(x) for x in command]
        save(stage / "request.json", {"argv": argv, "stdin": stdin, "timeout": args.timeout})
        t = time.monotonic()
        try:
            result = subprocess.run(argv, input=encode(stdin) if stdin is not None else None,
                                    stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=args.timeout)
            stdout, stderr, exit_code = result.stdout, result.stderr, result.returncode
            timed_out = False
        except subprocess.TimeoutExpired as error:
            stdout, stderr, exit_code = error.stdout or b"", error.stderr or b"", None
            timed_out = True
        (stage / "stdout").write_bytes(stdout)
        (stage / "stderr").write_bytes(stderr)
        record = {"name": name, "exit_code": exit_code, "timed_out": timed_out,
                  "seconds": time.monotonic() - t,
                  "stdout": {"bytes": len(stdout), "sha256": hashlib.sha256(stdout).hexdigest()},
                  "stderr": {"bytes": len(stderr), "sha256": hashlib.sha256(stderr).hexdigest()}}
        save(stage / "result.json", record)
        report["phases"].append(record)
        save(output / "report.json", report)
        require(exit_code == 0 and not timed_out, "phase failed: " + name)

    save(output / "report.json", report)
    try:
        index = json.loads(bind(home / "INPUTS.json"))
        require(index["schema"] == "heptatorch.exact-native-entry-inputs.v1", "input schema differs")
        for entry in index["files"]:
            p = PurePosixPath(entry["path"])
            require(not p.is_absolute() and ".." not in p.parts, "unsafe input path")
            raw = bind(home / str(p), entry["sha256"])
            require(len(raw) == entry["bytes"], "input size differs")
        require(Path(__file__).resolve() == (home / "build.py").resolve() and
                str(Path(__file__).resolve()) in bound, "executed builder is not indexed")
        expected = json.loads(bind(home / "EXPECTED.json"))
        save(output / "inputs-before.json", bound)
        if args.r39_output:
            basis = args.r39_output.resolve(strict=True)
            report["basis_mode"] = "VERIFIED_EXISTING_PUBLIC_R39_OUTPUT"
        else:
            builder = args.r39_builder.resolve(strict=True)
            require(args.r39_builder.name == "build.py" and builder.name == "build.py",
                    "r39 execution must use the pinned build.py basename")
            bind(builder, R39_BUILDER)
            basis = output / "r39"
            command = [sys.executable, "-I", "-S", "-B", builder, "--output", basis,
                       "--materializer", args.materializer.resolve(strict=True),
                       "--partition", args.partition.resolve(strict=True),
                       "--union-source", args.union_source.resolve(strict=True),
                       "--f64-partition", args.f64_partition.resolve(strict=True),
                       "--timeout", args.timeout]
            if args.archive:
                command += ["--archive", args.archive.resolve(strict=True)]
            else:
                command += ["--packet", (args.packet or home.parent / "abs_softplus_logsigmoid_joint_v1").resolve(strict=True)]
            phase("r39-basis", command)
            report["basis_mode"] = "FRESH_PUBLIC_R39_ENTRY"
        source = basis / "joint"
        compiler = basis / "base/toolchain/stack-module-compiler"
        linker = basis / "base/toolchain/stack-linker-session"
        bind(compiler, COMPILER)
        bind(linker, LINKER)
        apply_script = (home / "apply_delta.py").resolve(strict=True)
        require(str(apply_script) in bound, "executed applicator is not indexed")
        phase("source-delta", [sys.executable, "-I", "-S", "-B", apply_script,
                               "--base", source, "--output", output / "applied"])
        runtime_root = output / "applied/source/tools/current_runtime"
        native_builder = runtime_root / "build.py"
        plan = json.loads(bind(home / "delta.json"))
        bind(native_builder, plan["basis"]["builder_sha256"])
        phase("cold", [sys.executable, "-I", "-S", "-B", native_builder,
                        "--manifest", runtime_root / "source/manifest.json",
                        "--source-root", runtime_root / "source",
                        "--compiler", compiler, "--linker", linker, "--output", output / "cold"])
        census = (home / "inspect_relocations.py").resolve(strict=True)
        require(str(census) in bound, "executed census is not indexed")
        phase("elf-census", [sys.executable, "-I", "-S", "-B", census],
              {"root": str(output / "elf-census"), "builds": {"joint": str(output / "cold")}})
        cold = output / "cold"
        image, image_state = read(cold / "heptatorch")
        require(image_state["sha256"] == expected["native_sha256"] and len(image) == expected["native_bytes"],
                "native image differs")
        require(read(cold / "runtime.hepta")[1]["sha256"] == expected["runtime_sha256"], "runtime differs")
        require(read(cold / "manifest.json")[1]["sha256"] == expected["manifest_sha256"], "manifest differs")
        object_states = {}
        for name, pin in expected["object_files"].items():
            p = PurePosixPath(name)
            require(not p.is_absolute() and ".." not in p.parts, "unsafe object path")
            _, state = read(cold / str(p))
            require(state["sha256"] == pin["sha256"] and state["bytes"] == pin["bytes"], "object differs: " + name)
            object_states[name] = state
        built = json.loads((cold / "build.json").read_bytes())
        require(built["functions"] == expected["functions"] and
                len(built["units"]) == len(object_states) == expected["objects"], "compiled counts differ")
        require(built["limits"] == expected["limits"], "native builder limits differ")
        census_report = json.loads((output / "elf-census/report.json").read_bytes())
        actual_calls = census_report["builds"]["joint"]["undefined_symbol_relocations"]
        require(actual_calls == expected["external_calls"] and actual_calls <= 32768, "actual ELF calls differ")
        for name, state in bound.items():
            require(read(Path(name))[1] == state, "bound input changed: " + name)
        save(output / "inputs-after.json", bound)
        save(output / "objects.json", object_states)
        report.update(status="PASS_RECONSTRUCTED_SOURCE_OBJECTS_AND_ELF",
                      native_sha256=image_state["sha256"], source_functions=built["functions"],
                      compilation_units=len(built["units"]), actual_elf_external_calls=actual_calls,
                      external_call_headroom=32768-actual_calls, limits=expected["limits"],
                      whole_image_identical=True, all_objects_identical=True, seconds=time.monotonic()-started)
    except Exception as error:
        report.update(status="FAIL", error=str(error), seconds=time.monotonic()-started)
        save(output / "report.json", report)
        raise
    save(output / "report.json", report)
    print(json.dumps({key: report[key] for key in
                     ("status", "native_sha256", "source_functions", "compilation_units",
                      "actual_elf_external_calls", "seconds")}, sort_keys=True))

if __name__ == "__main__":
    main()
