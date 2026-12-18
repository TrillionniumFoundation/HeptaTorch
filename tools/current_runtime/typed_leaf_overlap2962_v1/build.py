#!/usr/bin/env python3
"""Cold-build exact2962 typed overlap with complete2960 physical parent binding."""
import argparse
import hashlib
import importlib.util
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


def parent_binding(parent_path, reader_path):
    parent_path = Path(parent_path).resolve(strict=True)
    reader_path = Path(reader_path).resolve(strict=True)
    need(parent_path.name == "aggregate.hepta" and pin(parent_path) == {
        "bytes": 9798409, "sha256": "2215f496575c2779cba9fd7831c769d68aa5daf392435ddf2d85fb217b6036f6"},
        "whole actual2960 source")
    reader_raw = reader_path.read_bytes()
    need(len(reader_raw) == 11016 and hashlib.sha256(reader_raw).hexdigest() ==
         "b7598ce457ffa450d535dc336b14f3d764405e259156f74d3ae0fdc3a5b60b5e",
         "whole unchanged original2960 artifact and ancestor reader")
    spec = importlib.util.spec_from_file_location("overlap2962_actual_parent2960", reader_path)
    reader = importlib.util.module_from_spec(spec)
    exec(compile(reader_raw, str(reader_path), "exec"), reader.__dict__)
    result = reader.bind(parent_path.parent / "build.json", parent_path.parent / "native/heptatorch")
    need(reader_path.read_bytes() == reader_raw and result["status"] == "PASS_COMPLETE_TYPED_LEAF_OVERLAP2960_BUILD_BINDING"
         and result["functions"] == 2960 and result["source_sha256"] == pin(parent_path)["sha256"]
         and result["exact_full_artifact_reader"] is True and result["exact_source_reconstructed"] is True
         and result["independent_complete_parent_byte_inverse"] is True
         and all(result["independent_complete_" + str(n) + "_ancestor_byte_inverse"] is True
                 for n in (2954, 2939, 2937, 2934, 2929, 2925, 2912, 2904, 2895)),
         "complete physical2960 build and all original ancestor source inverses")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("parent", "compiler", "linker-image16", "output"):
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
    parent_reader = support / "tests/typed_leaf_overlap2960_v1/binding.py"
    sources = [HERE / "compose.py", HERE / "kernels.hepta", HERE / "basis-full-parser.py",
               HERE / "basis-source-checker.py", HERE / "basis-parent-build.py", Path(__file__).resolve(),
               args.parent.resolve(), parent_reader, args.compiler.resolve(), args.linker_image16.resolve(),
               partitioner / "partition_portable.py", partitioner / "build_portable.py",
               partitioner / "rng03.hepta", partitioner / "owners.hepta", builder,
               support / "tools/current_runtime/linker_image16_v1/native-lock.json",
               support / "tools/current_runtime/linker_input32_v1/portable.py",
               support / "tools/stack_budget/inspect_stack.py"]
    before = {str(path): pin(path) for path in sources}
    save(out / "inputs-before.json", before)
    processes = []
    try:
        original_parent_binding = parent_binding(args.parent, parent_reader)
        save(out / "parent-binding-before.json", original_parent_binding)
        processes.append(run([*flags, str(HERE / "compose.py"), "--parent", str(args.parent.resolve()),
            "--output", str(out / "composed")],
            out / "processes/compose"))
        aggregate = (out / "composed/aggregate.hepta").read_bytes()
        (out / "aggregate.hepta").write_bytes(aggregate)
        admission_raw = (out / "composed/source-admission.json").read_bytes()
        (out / "source-admission.json").write_bytes(admission_raw)
        composition = json.loads(admission_raw)
        need(composition["status"] == "PASS_COMPLETE_2960_BYTE_INVERSE_AND_ALL2962_SOURCE_ONLY"
             and composition["functions"] == 2962 and composition["complete_parent_byte_inverse"] is True
             and composition["complete2960_byte_inverse"] is True
             and composition["original_complete_top_level_parser_functions"] == 2962
             and composition["all_functions_ssa_and_call_arity_checked"] is True
             and composition["complete_call_graph_acyclic"] is True
             and composition["output_identity_frozen"] is True,
             "entire new source inverse plus complete independently bound parent ancestors")
        processes.append(run([*flags, str(partitioner / "partition_portable.py"),
            "--runtime", str(out / "aggregate.hepta"), "--rng", str(partitioner / "rng03.hepta"),
            "--owners", str(partitioner / "owners.hepta"), "--name", "typed-leaf-overlap2962-v1",
            "--prefix", "hiaoverlap2962", "--output", str(out / "partition")],
            out / "processes/partition"))
        processes.append(run([*flags, str(builder), "--manifest", str(out / "partition/manifest.json"),
            "--source-root", str(out / "partition"), "--compiler", str(args.compiler.resolve()),
            "--linker", str(args.linker_image16.resolve()), "--output", str(out / "native")],
            out / "processes/cold-native", 1800))
        native = json.loads((out / "native/build.json").read_bytes())
        need(native["status"] == "PASS_NATIVE_BUILD_ONLY" and native["functions"] == 2962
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
        final_parent_binding = parent_binding(args.parent, parent_reader)
        need(final_parent_binding == original_parent_binding, "entire original physical parent binding unchanged")
        save(out / "parent-binding-after.json", final_parent_binding)
        after = {str(path): pin(path) for path in sources}
        need(after == before, "all complete build inputs unchanged")
        save(out / "inputs-after.json", after)
        def record(path):
            return {"path": str(Path(path).resolve()), **pin(path)}
        report = {
            "schema": "heptatorch.typed-leaf-overlap2962.build.v1",
            "status": "PASS_COMPLETE_NATIVE_BUILD_ONLY", "functions": 2962,
            "parent": record(args.parent),
            "parent_reader": record(parent_reader),
            "parent_binding_before": record(out / "parent-binding-before.json"),
            "parent_binding_after": record(out / "parent-binding-after.json"),
            "complete_original_parent_binding_unchanged": True,
            "source": record(out / "aggregate.hepta"),
            "source_admission": record(out / "source-admission.json"),
            "native": record(out / "native/heptatorch"),
            "native_build": record(out / "native/build.json"),
            "builder": record(Path(__file__).resolve()), "composer": record(HERE / "compose.py"),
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
        save(out / "failure.json", {"status": "FAIL_TYPED_LEAF_OVERLAP2962_BUILD",
                                   "traceback": traceback.format_exc(), "processes": processes})
        raise


if __name__ == "__main__":
    main()

