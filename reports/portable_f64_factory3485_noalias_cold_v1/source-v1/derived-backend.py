#!/usr/bin/env python3
"""Fresh final3485 cold: original ancestry plus all complete FE and argument source gates."""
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


def same(left, right):
    return json.dumps(left, sort_keys=True, separators=(",", ":"), allow_nan=False) == json.dumps(right, sort_keys=True, separators=(",", ":"), allow_nan=False)


def parent_binding(parent_path, reader_path):
    parent_path = Path(parent_path).resolve(strict=True)
    reader_path = Path(reader_path).resolve(strict=True)
    need(parent_path.name == "aggregate.hepta" and pin(parent_path) == {
        "bytes": 9805106, "sha256": "6cf67cb616a79cfd4d9909ec81f1f623a451654a676c117e9b0da93364fcdb24"},
        "whole actual2962 source")
    reader_raw = reader_path.read_bytes()
    need(len(reader_raw) == 11082 and hashlib.sha256(reader_raw).hexdigest() ==
         "6142b7d60bc90a5aec6870e1df6fd8c4ec4666e04386a53a7156060dcf076527",
         "whole unchanged original2962 artifact and ancestor reader")
    spec = importlib.util.spec_from_file_location("overlap3478_actual_parent2962", reader_path)
    reader = importlib.util.module_from_spec(spec)
    exec(compile(reader_raw, str(reader_path), "exec"), reader.__dict__)
    result = reader.bind(parent_path.parent / "build.json", parent_path.parent / "native/heptatorch")
    need(reader_path.read_bytes() == reader_raw and result["status"] == "PASS_COMPLETE_TYPED_LEAF_OVERLAP2962_BUILD_BINDING"
         and result["functions"] == 2962 and result["source_sha256"] == pin(parent_path)["sha256"]
         and result["exact_full_artifact_reader"] is True and result["exact_source_reconstructed"] is True
         and result["independent_complete_parent_byte_inverse"] is True
         and all(result["independent_complete_" + str(n) + "_ancestor_byte_inverse"] is True
                 for n in (2960, 2954, 2939, 2937, 2934, 2929, 2925, 2912, 2904, 2895)),
         "complete physical2962 build and all original ancestor source inverses")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("parent", "left3476", "base2960", "training3392", "compiler", "linker-image16", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--repo-root", type=Path, default=ROOT)
    parser.add_argument("--native-support-root", type=Path, required=True)
    args = parser.parse_args()
    support = args.repo_root.resolve(strict=True)
    native_support = args.native_support_root.resolve(strict=True)
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B with assertions enabled")
    need(pin(args.compiler)["sha256"] == COMPILER and pin(args.linker_image16)["sha256"] == LINKER,
         "complete pinned compiler and image16 linker")
    for relative, size, digest in (
            ("compose.py", 14696, "9e7cd6ce327e81a2b28651659d2b73cbc0064de43d919862c640054becf11831"),
            ("basis-join3470.py", 20757, "40e7b532da0be47b7bf9cb9c6f675b6e7e82c3cde37a69a389e02341701539b3"),
            ("basis-full-parser.py", 18770, "6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead"),
            ("basis-source-checker.py", 9493, "9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"),
            ("basis-parent-build.py", 11507, "1f08b7632c625bfdbb246e6c9219dce29036566fb79f7afc3890d8ea104d73d1"),
            ("support-admission.py", 13960, "884109d75ff7733bf27cb8fdcf8fc7938127dbb0bb2aa9935ef05b0ced69509d")):
        need(pin(HERE / relative) == {"bytes": size, "sha256": digest}, "whole fixed joint producer/support " + relative)
    support_path = HERE / "support-admission.py"
    spec = importlib.util.spec_from_file_location("training3478_complete_dense_support", support_path)
    support_reader = importlib.util.module_from_spec(spec)
    exec(compile(support_path.read_bytes(), str(support_path), "exec"), support_reader.__dict__)
    out = args.output.absolute()
    out.mkdir(parents=True, exist_ok=False)
    _PORTABLE_BEGIN(out)
    flags = [sys.executable, "-I", "-S", "-B"]
    partitioner = native_support / "tools/current_runtime/integrated_is_set_to1317_v1"
    builder = native_support / "tools/current_runtime/linker_image16_v1/portable.py"
    parent_reader = support / "tests/typed_leaf_overlap2962_v1/binding.py"
    sources = [HERE / "compose.py", HERE / "basis-join3470.py", HERE / "basis-full-parser.py",
               HERE / "basis-source-checker.py", HERE / "basis-parent-build.py", Path(__file__).resolve(),
               args.parent.resolve(), parent_reader, args.left3476.resolve(), args.base2960.resolve(),
               args.training3392.resolve(), args.compiler.resolve(), args.linker_image16.resolve(),
               partitioner / "partition_portable.py", partitioner / "build_portable.py",
               partitioner / "rng03.hepta", partitioner / "owners.hepta", builder,
               native_support / "tools/current_runtime/linker_image16_v1/native-lock.json",
               native_support / "tools/current_runtime/linker_input32_v1/portable.py",
               native_support / "tools/stack_budget/inspect_stack.py"]
    sources = list(dict.fromkeys(sources + support_reader.source_paths(support, native_support)))
    before = {str(path): pin(path) for path in sources}
    need(len(sources) == len(before) == 33, "all thirty-three distinct joint-source and complete support inputs")
    save(out / "inputs-before.json", before)
    processes = []
    try:
        original_source_binding = _PORTABLE_SOURCE_BINDING(out, "before")
        save(out / "source-binding-before.json", original_source_binding)
        processes.append(run([*flags, str(HERE / "compose.py"),
            "--left3476", str(args.left3476.resolve()), "--right2962", str(args.parent.resolve()),
            "--base2960", str(args.base2960.resolve()), "--training3392", str(args.training3392.resolve()),
            "--basis", str(HERE / "basis-join3470.py"), "--checker", str(HERE / "basis-source-checker.py"),
            "--parser", str(HERE / "basis-full-parser.py"), "--output", str(out / "composed")],
            out / "processes/compose"))
        aggregate = (out / "composed/aggregate.hepta").read_bytes()
        (out / "aggregate.hepta").write_bytes(aggregate)
        admission_raw = (out / "composed/source-admission.json").read_bytes()
        (out / "source-admission.json").write_bytes(admission_raw)
        composition = json.loads(admission_raw)
        need(composition["status"] == "PASS_COMPLETE_3476_AND_2962_AND_3392_BYTE_INVERSES_ALL3478_SOURCE_ONLY"
             and composition["functions"] == 3478
             and all(composition[name] is True for name in ("complete3476_byte_inverse",
                 "complete2962_byte_inverse", "complete3392_byte_inverse",
                 "preserves_both_complete_parent_function_orders", "preserves_both_complete_parent_top_level_bytes"))
             and composition["all_functions_ssa_checked"] == 3478
             and type(composition["complete_call_arity_checks"]) is int and composition["complete_call_arity_checks"] > 0
             and composition["complete_call_graph_acyclic"] is True
             and composition["whole_training_changed_bodies_preserved"] == 40
             and composition["whole_training_added_bodies_preserved"] == 516
             and composition["whole_existing3392_unchanged_bodies"] == 3383
             and all(composition[name] is False for name in ("native_executed", "Torch_executed",
                 "build_executed", "runtime_qualified", "parent_numerical_qualification_transferred", "default_profile_changed"))
             and pin(out / "aggregate.hepta") == composition["source"] ==
                 {"bytes": 11522765, "sha256": "a7d96720b8d61387df347ca8c3508c64512d99fe0d51430f5ed802adddf595a1"},
             "all complete joint parent byte inverses, every source predicate and exact new3478 source")
        original_support_binding = support_reader.bind(support, native_support, out / "aggregate.hepta")
        need(original_support_binding["status"] == "PASS_COMPLETE_DENSE_SUPPORT_INVERSES_AND_ALL3478_UNITS_SOURCE_ONLY"
             and original_support_binding["source"] == composition["source"]
             and original_support_binding["whole_original_partition_inverse"] is True
             and original_support_binding["whole_original_owner_inverse"] is True
             and original_support_binding["all3478_complete_unit_bodies_and_signatures"] is True
             and original_support_binding["all_external_signatures_and_module_DAG"] is True,
             "complete dense support, original Owner inverse and all3478 external signatures")
        save(out / "native-support-before.json", original_support_binding)
        successor_source = _FACTORY3485_APPLY_SOURCE(out)
        processes.append(run([*flags, str(partitioner / "partition_portable.py"),
            "--runtime", str(out / "aggregate.hepta"), "--rng", str(partitioner / "rng03.hepta"),
            "--owners", str(partitioner / "owners.hepta"), "--name", "f64-autograd-factory3485-noalias-v1",
            "--prefix", "hiafactory3485noalias", "--output", str(out / "partition")],
            out / "processes/partition"))
        _PORTABLE_FLOOR(out, "before-native-tools", False)
        processes.append(run([*flags, str(builder), "--manifest", str(out / "partition/manifest.json"),
            "--source-root", str(out / "partition"), "--compiler", str(args.compiler.resolve()),
            "--linker", str(args.linker_image16.resolve()), "--output", str(out / "native")],
            out / "processes/cold-native", 1800))
        native = json.loads((out / "native/build.json").read_bytes())
        need(native["status"] == "PASS_NATIVE_BUILD_ONLY" and native["functions"] == 3485
             and native["source_sha256"] == successor_source["sha256"]
             and native["compiler_sha256"] == COMPILER and native["linker_sha256"] == LINKER
             and native["objects_reused"] is False and native["all_inputs_unchanged"] is True
             and native["link_exit"] == 0 and native["limits"]["image_bytes"] == 16777216,
             "whole actual cold compiler/object/linker/stack build receipt")
        need(len(native["units"]) == native["units_planned"]
             and len(native["processes"]) == len(native["units"]) + 1
             and all(row["started"] and row["exit_code"] == 0 and row["stdout_EOF"]
                     and row["stderr_EOF"] and row["stderr_bytes"] == 0
                     for row in native["processes"]), "every actual native compile and link completed")
        need(native["units_planned"] == original_support_binding["dense_partition_units"]
             and native["units"][-1]["name"] == "owners"
             and native["units"][-1]["source_sha256"] == support_reader.DENSE[support_reader.OWNERS]["sha256"],
             "all independently reconstructed dense units and complete training Owner body")
        need(pin(out / "native/heptatorch") == {"bytes": native["native_bytes"],
             "sha256": native["native_sha256"]}, "entire newly linked executable")
        _PORTABLE_FULL_NATIVE_CHECK(out)
        _PORTABLE_FLOOR(out, "after-native-tools", False)
        final_source_binding = _PORTABLE_SOURCE_BINDING(out, "after")
        need(same(final_source_binding, original_source_binding), "entire independently recomputed source closure unchanged with strict JSON scalar types")
        save(out / "source-binding-after.json", final_source_binding)
        final_support_binding = support_reader.bind(support, native_support, out / "parent-aggregate.hepta")
        need(same(final_support_binding, original_support_binding), "every complete support and original inverse unchanged")
        save(out / "native-support-after.json", final_support_binding)
        _FACTORY3485_SUPPORT(out, "after")
        after = {str(path): pin(path) for path in sources}
        need(after == before, "all complete build inputs unchanged")
        save(out / "inputs-after.json", after)
        def record(path):
            return {"path": str(Path(path).resolve()), **pin(path)}
        report = {
            "schema": "heptatorch.noalias3485.source-derived-cold.build.v1",
            "status": "PASS_SOURCE_DERIVED_NOALIAS3485_FRESH_COLD_BUILD_ONLY", "functions": 3485,
            "source_parent2962": record(args.parent),
            "source_parents": {"left3476": record(args.left3476), "common2960": record(args.base2960),
                               "original3392": record(args.training3392)},
            "source_join_basis": record(HERE / "basis-join3470.py"),
            "original_builder_basis": record(HERE / "basis-parent-build.py"),
            "complete_a7_parent_joint_source_inverses": {"3476": True, "2962": True, "3392": True},
            "historical_parent_reader": record(parent_reader),
            "source_binding_before": record(out / "source-binding-before.json"),
            "source_binding_after": record(out / "source-binding-after.json"),
            "complete_portable_source_closure_unchanged": True,
            "source": record(out / "aggregate.hepta"),
            "parent_source_admission": record(out / "source-admission.json"),
            "native": record(out / "native/heptatorch"),
            "native_build": record(out / "native/build.json"),
            "builder": record(_PORTABLE_BUILDER_PATH), "parent_composer": record(HERE / "compose.py"),
            "tools": {"compiler": record(args.compiler), "linker_image16": record(args.linker_image16)},
            "support_root": str(support), "native_support_root": str(native_support),
            "support_admission_reader": record(support_path),
            "parent_native_support_before": record(out / "native-support-before.json"),
            "parent_native_support_after": record(out / "native-support-after.json"),
            "complete_training_support_and_original_owner_inverses": True,
            "direct_inputs": 33, "processes": processes,
            "units": native["units_planned"], "native_processes": len(native["processes"]),
            "all_inputs_unchanged": True, "objects_reused": False,
            "native_executed": False, "Torch_executed": False, "runtime_qualified": False,
            "component_numerical_qualification_transferred": False,
            "full_pytorch_rewrite_complete": False,
        }
        additional = _PORTABLE_REPORT(out)
        need(not set(additional).intersection(report), "separate new-profile report fields")
        report.update(additional)
        save(out / "build.json", report)
        print(json.dumps({key: report[key] for key in ("status", "functions", "source", "native")}))
    except BaseException:
        save(out / "failure.json", {"status": "FAIL_SOURCE_DERIVED_NOALIAS3485_FRESH_COLD_BUILD",
                                   "traceback": traceback.format_exc(), "processes": processes})
        raise


if __name__ == "__main__":
    main()

