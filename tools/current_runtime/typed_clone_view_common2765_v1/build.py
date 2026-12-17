#!/usr/bin/env python3
"""Cold-build exact common2765 plus typed direct-view CloneBackward."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(path):
    raw = Path(path).read_bytes()
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def save(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2) + "\n")


def run(argv, directory, timeout=1200):
    directory.mkdir(parents=True, exist_ok=False)
    save(directory / "request.json", {"argv": argv, "cwd": str(ROOT), "timeout_seconds": timeout})
    started = time.monotonic()
    process = subprocess.Popen(argv, cwd=ROOT, stdin=subprocess.DEVNULL,
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True)
    timed_out = False
    try:
        stdout, stderr = process.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        timed_out = True
        os.killpg(process.pid, signal.SIGKILL)
        stdout, stderr = process.communicate(timeout=15)
    (directory / "stdout").write_bytes(stdout)
    (directory / "stderr").write_bytes(stderr)
    receipt = {"argv": argv, "pid": process.pid, "exit_code": process.returncode,
               "stdout_EOF": True, "stderr_EOF": True, "timed_out": timed_out,
               "stdout": pin(directory / "stdout"), "stderr": pin(directory / "stderr"),
               "elapsed_seconds": time.monotonic() - started}
    save(directory / "terminal.json", receipt)
    if process.returncode != 0 or timed_out or stderr:
        # Keep actionable diagnostics visible in the independent CI log while
        # the complete streams remain in the build artifact.
        print(json.dumps({"failed_stage": directory.name, "stdout_tail": stdout[-32768:].decode(errors="replace"),
                          "stderr_tail": stderr[-32768:].decode(errors="replace")}), flush=True)
    need(process.returncode == 0 and not timed_out and not stderr,
         ("actual complete child exit", directory.name, receipt))
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("parent", "ancestor", "view", "compiler", "linker-image16", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--repo-root", type=Path, default=ROOT)
    args = parser.parse_args()
    support = args.repo_root.resolve(strict=True)
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B with assertions enabled")
    need(pin(args.compiler)["sha256"] == COMPILER and pin(args.linker_image16)["sha256"] == LINKER,
         "complete pinned compiler and image16 linker")
    out = args.output.absolute()
    out.mkdir(parents=True, exist_ok=False)
    flags = [sys.executable, "-I", "-S", "-B"]
    partitioner = support / "tools/current_runtime/integrated_is_set_to1317_v1"
    builder = support / "tools/current_runtime/linker_image16_v1/portable.py"
    sources = [HERE / "compose.py", HERE / "basis-source-checker.py", Path(__file__).resolve(),
               args.parent.resolve(), args.ancestor.resolve(), args.view.resolve(),
               args.compiler.resolve(), args.linker_image16.resolve(),
               partitioner / "partition_portable.py", partitioner / "build_portable.py",
               partitioner / "rng03.hepta", partitioner / "owners.hepta", builder,
               support / "tools/current_runtime/linker_image16_v1/native-lock.json",
               support / "tools/current_runtime/linker_input32_v1/portable.py",
               support / "tools/stack_budget/inspect_stack.py"]
    before = {str(path): pin(path) for path in sources}
    save(out / "inputs-before.json", before)
    processes = []
    try:
        processes.append(run([*flags, str(HERE / "compose.py"), "--parent", str(args.parent.resolve()),
            "--ancestor", str(args.ancestor.resolve()), "--view", str(args.view.resolve()),
            "--output", str(out / "composed")],
            out / "processes/compose"))
        aggregate = (out / "composed/aggregate.hepta").read_bytes()
        (out / "aggregate.hepta").write_bytes(aggregate)
        admission_raw = (out / "composed/source-admission.json").read_bytes()
        (out / "source-admission.json").write_bytes(admission_raw)
        composition = json.loads(admission_raw)
        need(composition["status"] == "PASS_COMPLETE_2765_AND_2743_SOURCE_INVERSES_ONLY"
             and composition["functions"] == 2776 and composition["parent_functions"] == 2765
             and composition["whole_parent_source_inverse"] is True
             and composition["whole_view_donor_source_inverse"] is True
             and composition["whole_component_ancestor_source_inverse"] is True
             and composition["source"] == dict(bytes=9081530,
                 sha256="89464148309c082426a4dea33832a6e63cb8c2cb9b3bb91290fc406f7b2f4ba2"),
             "all complete parent and component source inverses and the exact production source")
        processes.append(run([*flags, str(partitioner / "partition_portable.py"),
            "--runtime", str(out / "aggregate.hepta"), "--rng", str(partitioner / "rng03.hepta"),
            "--owners", str(partitioner / "owners.hepta"), "--name", "typed-view-clone2776-v1",
            "--prefix", "hiaview2776", "--output", str(out / "partition")],
            out / "processes/partition"))
        processes.append(run([*flags, str(builder), "--manifest", str(out / "partition/manifest.json"),
            "--source-root", str(out / "partition"), "--compiler", str(args.compiler.resolve()),
            "--linker", str(args.linker_image16.resolve()), "--output", str(out / "native")],
            out / "processes/cold-native", 1800))
        native = json.loads((out / "native/build.json").read_bytes())
        need(native["status"] == "PASS_NATIVE_BUILD_ONLY" and native["functions"] == 2776
             and native["source_sha256"] == composition["source"]["sha256"]
             and native["compiler_sha256"] == COMPILER and native["linker_sha256"] == LINKER
             and native["objects_reused"] is False and native["all_inputs_unchanged"] is True
             and native["link_exit"] == 0 and native["limits"]["image_bytes"] == 16777216,
             "whole actual cold compiler/object/linker/stack build receipt")
        need(len(native["units"]) == native["units_planned"]
             and len(native["processes"]) == len(native["units"]) + 1
             and all(row["started"] and row["exit_code"] == 0 and row["stdout_EOF"]
                     and row["stderr_EOF"] and row["stderr_bytes"] == 0
                     for row in native["processes"]), "every actual native compile and link completed")
        need(pin(out / "native/heptatorch") == {"bytes": native["native_bytes"],
             "sha256": native["native_sha256"]}, "entire newly linked executable")
        after = {str(path): pin(path) for path in sources}
        need(after == before, "all complete build inputs unchanged")
        save(out / "inputs-after.json", after)
        def record(path):
            return {"path": str(Path(path).resolve()), **pin(path)}
        report = {
            "schema": "heptatorch.typed-view-clone2776.build.v1",
            "status": "PASS_COMPLETE_NATIVE_BUILD_ONLY", "functions": 2776,
            "parent": record(args.parent),
            "components": {"ancestor": record(args.ancestor), "view": record(args.view)},
            "source": record(out / "aggregate.hepta"),
            "source_admission": record(out / "source-admission.json"),
            "native": record(out / "native/heptatorch"),
            "native_build": record(out / "native/build.json"),
            "builder": record(Path(__file__).resolve()), "composer": record(HERE / "compose.py"),
            "source_checker": record(HERE / "basis-source-checker.py"),
            "tools": {"compiler": record(args.compiler), "linker_image16": record(args.linker_image16)},
            "support_root": str(support), "processes": processes,
            "units": native["units_planned"], "native_processes": len(native["processes"]),
            "all_inputs_unchanged": True, "objects_reused": False,
            "native_executed": False, "Torch_executed": False, "runtime_qualified": False,
            "component_numerical_qualification_transferred": False,
            "full_pytorch_rewrite_complete": False,
        }
        save(out / "build.json", report)
        print(json.dumps({key: report[key] for key in ("status", "functions", "source", "native")}))
    except BaseException:
        save(out / "failure.json", {"status": "FAIL_TYPED_DIRECT_VIEW_CLONE2776_BUILD",
                                   "traceback": traceback.format_exc(), "processes": processes})
        raise


if __name__ == "__main__":
    main()

