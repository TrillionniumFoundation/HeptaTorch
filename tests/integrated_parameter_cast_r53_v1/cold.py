#!/usr/bin/env python3
"""Run the pinned complete 64-unit compiler and linker, preserving every receipt."""
import argparse
import hashlib
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def need(value, message):
    if not value:
        raise ValueError(message)


def write(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--toolchain", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(not sys.flags.optimize and not args.output.exists(), "assertions and fresh output required")
    source = args.source.resolve()
    assembly = source / "candidate"
    source_report = (source / "REPORT.json").read_bytes()
    source_index = (source / "SOURCE_INDEX.json").read_bytes()
    report = json.loads(source_report)
    index = json.loads(source_index)
    need(report["status"] == "PASS_INTEGRATED_PARAMETER_CAST_SOURCE_ONLY", "complete source qualification required")
    need(report["all110_exact_inverse"] and report["all64_original14_passed"]
         and report["all_native_ssa_passed"] and report["all_declarations_unique"], "all original source gates required")
    need(len(index["files"]) == 110, "all 110 candidate files required")
    before = {name: pin((assembly / name).read_bytes()) for name in index["files"]}
    expected = {name: {key: row[key] for key in ("bytes", "sha256")} for name, row in index["files"].items()}
    need(before == expected, "fixed complete source/client identity")
    compiler = args.toolchain.resolve() / "stack-module-compiler"
    linker = args.toolchain.resolve() / "stack-linker-session"
    tools = {"compiler": pin(compiler.read_bytes()), "linker": pin(linker.read_bytes())}
    need(tools["compiler"]["sha256"] == "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f", "original compiler")
    need(tools["linker"]["sha256"] == "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68", "original linker")
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    core = assembly / "source82/tools/current_runtime"
    command = [sys.executable, "-I", "-S", "-B", str(core / "build.py"),
               "--manifest", str(core / "source/manifest.json"),
               "--source-root", str(core / "source"), "--compiler", str(compiler),
               "--linker", str(linker), "--output", str(output / "native")]
    started = time.time_ns()
    record = {"schema": "heptatorch.integrated-parameter-cast.cold-process.r53.v1", "status": "STARTING",
              "argv": command, "started_ns": started, "source_report": pin(source_report),
              "source_index": pin(source_index), "tools": tools, "limits": index["limits"],
              "candidate_before": before, "native_executed": False, "objects_reused": False}
    write(output / "COLD_PROCESS.json", record)
    try:
        process = subprocess.Popen(command, cwd=output, env={"PATH": ""},
                                   stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, start_new_session=True)
        record.update(pid=process.pid, timed_out=False, wall_limit_seconds=900)
        try:
            stdout, stderr = process.communicate(timeout=900)
        except subprocess.TimeoutExpired:
            record["timed_out"] = True
            os.killpg(process.pid, signal.SIGKILL)
            stdout, stderr = process.communicate(timeout=10)
        except BaseException:
            os.killpg(process.pid, signal.SIGKILL)
            process.communicate(timeout=10)
            raise
        (output / "stdout.txt").write_bytes(stdout)
        (output / "stderr.txt").write_bytes(stderr)
        record.update(exit_code=process.returncode, stdout_EOF=True, stderr_EOF=True,
                      stdout=pin(stdout), stderr=pin(stderr))
        build_raw = (output / "native/build.json").read_bytes()
        build = json.loads(build_raw)
        after = {name: pin((assembly / name).read_bytes()) for name in before}
        record.update(build=pin(build_raw), candidate_after=after)
        need(process.returncode == 0 and not stderr and not record["timed_out"], "cold build process succeeds")
        need(build["status"] == "PASS_NATIVE_BUILD_ONLY" and build["all_inputs_unchanged"], "complete fixed native build")
        need(len(build["units"]) == 64 and len(build["processes"]) == 65, "64 fresh objects and one linker")
        need(build["limits"] == index["limits"], "all original 14 limits remain fixed")
        need(all(row["exit_code"] == 0 and row["stdout_EOF"] and row["stderr_EOF"]
                 and row["stderr_bytes"] == 0 for row in build["processes"]), "complete clean process termination")
        need(after == before and source_report == (source / "REPORT.json").read_bytes()
             and source_index == (source / "SOURCE_INDEX.json").read_bytes(), "source and qualification stable through build")
        need(tools == {"compiler": pin(compiler.read_bytes()), "linker": pin(linker.read_bytes())}, "original tools unchanged")
        native = pin((output / "native/heptatorch").read_bytes())
        need(native == {"bytes": build["native_bytes"], "sha256": build["native_sha256"]}, "actual native image matches cold output")
        record.update(status="PASS_INTEGRATED_PARAMETER_CAST_COLD_ONLY", native=native,
                      image_headroom_bytes=index["limits"]["image_bytes"]-native["bytes"],
                      all110_unchanged=True, all65_processes_complete=True)
    except BaseException as error:
        record.update(status="FAIL_INTEGRATED_PARAMETER_CAST_COLD", error={"type": type(error).__name__, "message": str(error)})
        if isinstance(error, subprocess.TimeoutExpired):
            (output / "stdout.txt").write_bytes(error.stdout or b"")
            (output / "stderr.txt").write_bytes(error.stderr or b"")
    record["finished_ns"] = time.time_ns()
    write(output / "COLD_PROCESS.json", record)
    print(json.dumps({key: record.get(key) for key in ("status", "native", "error")}))
    return 0 if record["status"] == "PASS_INTEGRATED_PARAMETER_CAST_COLD_ONLY" else 1


if __name__ == "__main__":
    raise SystemExit(main())
