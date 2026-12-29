#!/usr/bin/env python3
"""Restore R51, compose the R52 Parameter repair and cold-build all 64 units."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import resource
import runpy
import signal
import subprocess
import sys
import time


HERE = Path(__file__).absolute().parent
REPOSITORY = HERE.parents[2]
RESTORE = REPOSITORY / "tools/current_runtime/r50.py"
TOOLS = REPOSITORY / "tools/current_runtime/sgd_lowrank_owned_joint_r43_v1/public/restore_tools.py"
RESTORE_SHA = "d036426e0a55eb3425cf0152e6f1df1964e758eff6c1075cc5219dff50b6769c"
TOOLS_SHA = "97963051f3037a74b07342387244711d68a55254a9c7a819529a582b8cccf86f"
COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"
SOURCE = runpy.run_path(str(HERE / "SOURCE.py"))
need, pin, read, clean = (SOURCE[name] for name in ("need", "pin", "read", "clean"))
parse, write, snapshot = (SOURCE[name] for name in ("parse", "write", "snapshot"))


def stage(command, name, output, report):
    record = {"name": name, "command": command, "environment": {},
              "wall_limit_seconds": 600, "address_space_limit_bytes": 4294967296,
              "exit_code": None, "timed_out": False}
    report["processes"].append(record)

    def limits():
        resource.setrlimit(resource.RLIMIT_AS, (4294967296, 4294967296))

    started = time.monotonic()
    with (output / (name + ".stdout")).open("xb") as stdout, \
            (output / (name + ".stderr")).open("xb") as stderr:
        process = subprocess.Popen(command, cwd=REPOSITORY, env={},
                                   stdin=subprocess.DEVNULL, stdout=stdout, stderr=stderr,
                                   preexec_fn=limits, start_new_session=True)
        try:
            process.wait(timeout=600)
        except subprocess.TimeoutExpired:
            record["timed_out"] = True
            os.killpg(process.pid, signal.SIGKILL)
            process.wait()
        except BaseException:
            os.killpg(process.pid, signal.SIGKILL)
            process.wait()
            raise
        record["exit_code"] = process.returncode
    record["elapsed_seconds"] = time.monotonic() - started
    for stream in ("stdout", "stderr"):
        path = output / (name + "." + stream)
        record[stream] = {"path": str(path), **pin(read(path))}
    write(output / (name + ".process.json"), record)
    need(record["exit_code"] == 0 and not record["timed_out"]
         and record["stderr"]["bytes"] == 0, name + " failed; see its complete process record")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--base-assembly", type=Path)
    parser.add_argument("--base-index", type=Path)
    parser.add_argument("--source-only", action="store_true")
    parser.add_argument("--compiler", type=Path)
    parser.add_argument("--linker", type=Path)
    parser.add_argument("--native-sha256", help="Explicit expected image for a custom parent assembly")
    args = parser.parse_args(argv)
    output = None
    report = {"schema": "heptatorch.half-parameter.entry.r52.v1", "status": "PREPARING",
              "processes": [], "compiler_executed": False, "linker_executed": False,
              "result_executable_executed": False, "runtime_qualified": False,
              "full_pytorch_rewrite_complete": False}
    try:
        need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
             and not sys.flags.optimize and sys.version_info >= (3, 12)
             and sys.platform == "linux", "use Python 3.12+ -I -S -B on Linux with assertions enabled")
        need(bool(args.compiler) == bool(args.linker), "supply both compiler and linker")
        need(not args.base_index or args.base_assembly, "--base-index requires --base-assembly")
        need(not args.source_only or (not args.compiler and not args.native_sha256),
             "native options require a native build")
        need(args.native_sha256 is None or re.fullmatch(r"[0-9a-f]{64}", args.native_sha256),
             "expected native SHA-256 must be exactly 64 lowercase hexadecimal digits")
        target = clean(args.output)
        need(not target.exists() and target != HERE and HERE not in target.parents
             and target not in HERE.parents, "fresh output outside the package required")
        inputs = {str(path): read(path) for path in (Path(__file__), HERE / "SOURCE.py",
                                                    HERE / "apply.py", HERE / "PATCH_SPEC.json")}
        specification = parse(inputs[str(HERE / "PATCH_SPEC.json")])
        for function in specification["functions"]:
            for side in ("before", "after"):
                path = HERE / function[side]["path"]
                inputs[str(path)] = read(path)
        if args.base_assembly:
            base = clean(args.base_assembly)
            need(base.is_dir() and target != base and base not in target.parents
                 and target not in base.parents, "fresh output separate from the injected base required")
            base_index = clean(args.base_index) if args.base_index else None
            if base_index:
                inputs[str(base_index)] = read(base_index)
        else:
            package = REPOSITORY / "runtime/retained_cast_r51"
            for path in (RESTORE, package / "SOURCE_INDEX.json", package / "SOURCE.tar.xz"):
                inputs[str(path)] = read(path)
            need(pin(inputs[str(RESTORE)])["sha256"] == RESTORE_SHA,
                 "original portable source restorer identity required")
        target.mkdir(parents=True, exist_ok=False)
        output = target
        if args.base_assembly is None:
            stage([sys.executable, "-I", "-S", "-B", str(RESTORE), "--package", str(package),
                   "--source-only", "--output", str(output / "base")], "restore-source", output, report)
            base, base_index = output / "base/candidate", output / "base/SOURCE_INDEX.json"
            restored = parse(read(output / "base/REPORT.json"))
            need(restored["status"] == "PASS_SOURCE_RESTORE" and restored["all110_source_files_rechecked"],
                 "complete source-only R51 restoration required")
        base_before = snapshot(base)
        command = [sys.executable, "-I", "-S", "-B", str(HERE / "apply.py"),
                   "--base-assembly", str(base), "--output", str(output / "composition")]
        if base_index:
            command += ["--base-index", str(base_index)]
        stage(command, "compose-source", output, report)
        composed = parse(read(output / "composition/REPORT.json"))
        candidate = output / "composition/candidate"
        source_files = snapshot(candidate)
        source_index = read(output / "composition/STATIC_SOURCE_INDEX.json")
        SOURCE["check_external_index"](source_index, source_files)
        need(composed["status"] == "PASS_HALF_PARAMETER_SOURCE_ONLY"
             and composed["all64_original14_passed"] and composed["all110_exact_inverse"]
             and composed["limits"] == SOURCE["LIMITS"], "complete source composition required")
        source_identity = pin(source_files[SOURCE["RUNTIME"]])
        reference = specification.get("reference_build")
        expected = (reference["native"] if reference and reference["runtime"] == source_identity else None)
        if args.native_sha256:
            need(expected is None or expected["sha256"] == args.native_sha256,
                 "explicit expected image conflicts with the exact reference source")
        report.update(status="PASS_HALF_PARAMETER_SOURCE_ONLY", assembly=str(candidate),
                      parent_assembly=str(base), source_files=110, source_index=pin(source_index),
                      source_runtime=source_identity, reference_source_matched=expected is not None,
                      expected_native=expected, limits=SOURCE["LIMITS"])
        if not args.source_only:
            compiler, linker = args.compiler, args.linker
            if compiler is None:
                inputs[str(TOOLS)] = read(TOOLS)
                need(pin(inputs[str(TOOLS)])["sha256"] == TOOLS_SHA, "exact tool restorer identity required")
                archive = REPOSITORY / "artifacts/current_runtime/typed_leaf_hole2894_v1/parent2849-and-exact-toolchain.tar.xz"
                inputs[str(archive)] = read(archive)
                stage([sys.executable, "-I", "-S", "-B", str(TOOLS), "--repository", str(REPOSITORY),
                       "--output", str(output / "toolchain")], "restore-tools", output, report)
                compiler, linker = output / "toolchain/stack-module-compiler", output / "toolchain/stack-linker-session"
            compiler, linker = clean(compiler), clean(linker)
            for path, expected_hash in ((compiler, COMPILER), (linker, LINKER)):
                raw = read(path)
                need(pin(raw)["sha256"] == expected_hash, "exact native toolchain identity required")
                inputs[str(path)] = raw
            builder = candidate / SOURCE["BUILDER"]
            need(pin(read(builder))["sha256"] == SOURCE["BUILDER_SHA"], "unmodified original cold builder required")
            native, source = output / "native", candidate / SOURCE["PREFIX"]
            report.update(compiler_executed=True, linker_executed=True)
            stage([sys.executable, "-I", "-S", "-B", str(builder), "--source-root", str(source),
                   "--manifest", str(source / "manifest.json"), "--compiler", str(compiler),
                   "--linker", str(linker), "--output", str(native)], "cold-build", output, report)
            build_raw = read(native / "build.json")
            build = parse(build_raw)
            need(build["status"] == "PASS_NATIVE_BUILD_ONLY" and build["limits"] == SOURCE["LIMITS"]
                 and build["objects_reused"] is False and build["all_inputs_unchanged"] is True
                 and len(build["units"]) == 64 and len(build["processes"]) == 65
                 and build["processes"][-1]["name"] == "link", "complete original 64 + 1 cold build required")
            need(all(p["exit_code"] == 0 and p["stdout_EOF"] and p["stderr_EOF"]
                     and p["stderr_bytes"] == 0 for p in build["processes"]), "incomplete native child process")
            image = pin(read(native / "heptatorch"))
            need(image == {"bytes": build["native_bytes"], "sha256": build["native_sha256"]}
                 and build["source_sha256"] == source_identity["sha256"], "complete native/source identity required")
            need(expected is None or image == expected, "native image differs from the exact reference source build")
            need(args.native_sha256 is None or image["sha256"] == args.native_sha256, "explicit native expectation mismatch")
            report.update(status="PASS_NATIVE_BUILD_ONLY", native={"path": str(native / "heptatorch"), **image},
                          build_record={"path": str(native / "build.json"), **pin(build_raw)},
                          compiler_processes=64, linker_processes=1,
                          image_headroom_bytes=SOURCE["LIMITS"]["image_bytes"] - image["bytes"])
        need(snapshot(base) == base_before and snapshot(candidate) == source_files,
             "all 110 base and candidate files must remain unchanged")
        need(all(read(Path(path)) == raw for path, raw in inputs.items()), "entry input changed")
        report.update(all_inputs_unchanged=True, all110_source_files_rechecked=True,
                      inputs={path: pin(raw) for path, raw in inputs.items()})
        write(output / "REPORT.json", report)
        print(json.dumps({"status": report["status"], "assembly": str(candidate), "native": report.get("native"),
                          "report": str(output / "REPORT.json")}, sort_keys=True))
        return 0
    except Exception as error:
        report.update(status="FAIL_HALF_PARAMETER_ENTRY", error={"type": type(error).__name__, "message": str(error)})
        if output is not None and not (output / "REPORT.json").exists():
            write(output / "REPORT.json", report)
        print(json.dumps({"status": report["status"], "error": str(error)}, sort_keys=True), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
