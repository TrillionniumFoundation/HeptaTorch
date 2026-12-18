#!/usr/bin/env python3
"""Exercise the actual checkout source graph and inspect its native invocation."""
import argparse
import collections
import hashlib
import json
from pathlib import Path
import shlex
import shutil
import subprocess
import sys

SOURCE = {"bytes": 11610531, "sha256": "44ccd9f062f180a3e9a540f9e83b04396ddf0b554a5e88e555f1431676002b15"}
PARENT = {"bytes": 11316532, "sha256": "5df78f18e9d8296457ecd1a226485342dd83ccb4a39f6af26b8ec751cad25c6f"}
TARGETS = (
    "rmsprop-math-source", "owned-rmsprop3532-source", "owned-rmsprop-default3542-source",
    "owned-rmsprop-f643582-source", "owned-rmsprop-f64-sqrt3583-source",
    "class-index-weighted3483-source", "class-index-weighted-saved3483-source",
    "weighted-rmsprop3595-basis-source", "weighted-rmsprop-saved3595-source",
)
OUTPUTS = {
    "UNIFIED3471_TRAINING_SOURCE_OUTPUT": "shared joint",
    "RMSPROP_MATH_SOURCE_OUTPUT": "rmsprop math",
    "OWNED_RMSPROP3532_SOURCE_OUTPUT": "rmsprop owned",
    "OWNED_RMSPROP_DEFAULT3542_SOURCE_OUTPUT": "rmsprop default",
    "OWNED_RMSPROP_F643582_SOURCE_OUTPUT": "rmsprop f64",
    "OWNED_RMSPROP_F64_SQRT3583_SOURCE_OUTPUT": "rmsprop sqrt",
    "CLASS_INDEX_WEIGHTED3483_SOURCE_OUTPUT": "weighted previous",
    "CLASS_INDEX_WEIGHTED_SAVED3483_SOURCE_OUTPUT": "weighted saved",
    "WEIGHTED_RMSPROP3595_BASIS_SOURCE_OUTPUT": "combined previous",
    "WEIGHTED_RMSPROP_SAVED3595_SOURCE_OUTPUT": "combined saved",
}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def commands(raw):
    lines = raw.decode().replace("\\\n", " ").splitlines()
    return [shlex.split(line) for line in lines if line.startswith("python3 ")]


def run(argv, root, output):
    result = subprocess.run(argv, cwd=root, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            timeout=1800, check=False)
    output.mkdir(parents=True, exist_ok=False)
    (output / "stdout.txt").write_bytes(result.stdout)
    (output / "stderr.txt").write_bytes(result.stderr)
    record = dict(argv=argv, cwd=str(root), exit_code=result.returncode,
                  stdout=pin(result.stdout), stderr=pin(result.stderr))
    (output / "process.json").write_text(json.dumps(record, sort_keys=True, indent=2) + "\n")
    need(result.returncode == 0, "actual make invocation: " + str(output))
    return result.stdout, record


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "invoke Python -I -S -B")
    ap = argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--repository", type=Path, required=True)
    ap.add_argument("--joint3471", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    a = ap.parse_args()
    root = a.repository.resolve(strict=True)
    output = a.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    parent = a.joint3471.read_bytes()
    need(pin(parent) == PARENT, "complete exact supplied joint3471 source")
    before = {str(p.relative_to(root)): pin(p.read_bytes()) for p in root.rglob("*") if p.is_file()}
    case_root = output / "paths with spaces"
    values = {k: str(case_root / v) for k, v in OUTPUTS.items()}
    joint = Path(values["UNIFIED3471_TRAINING_SOURCE_OUTPUT"]) / "aggregate.hepta"
    joint.parent.mkdir(parents=True)
    joint.write_bytes(parent)
    overrides = [k + "=" + v for k, v in values.items()]

    # A complete ordinary dry run includes the original upstream chain.
    dry, dry_record = run(["make", "--no-print-directory", "-n", "-j4",
        *TARGETS, "weighted-rmsprop-saved3595-runtime", *overrides,
        "WEIGHTED_RMSPROP_SAVED3595_BUILDER=tool chain/builder",
        "UNIFIED_COMPILER=tool chain/compiler", "UNIFIED_LINKER=tool chain/linker",
        "WEIGHTED_RMSPROP_SAVED3595_OUTPUT=native result/paired"], root, output / "full-graph-dry-run")
    dry_commands = commands(dry)
    population = collections.Counter(row[4] for row in dry_commands)
    need(all(v == 1 for v in population.values()), "parallel graph runs each complete producer once")
    need(len(dry_commands) == 16, "all fifteen source producers and the sampled native entry")
    native = dry_commands[-1]
    need(native[:5] == ["python3", "-I", "-S", "-B",
        "tools/current_runtime/weighted_rmsprop3595_saved_geometry_v2/resource_build.py"],
        "existing complete resource build driver")
    args = dict(zip(native[5::2], native[6::2]))
    expected = {
        "--parent": values["OWNED_RMSPROP_F64_SQRT3583_SOURCE_OUTPUT"] + "/aggregate.hepta",
        "--joint3471": str(joint),
        "--weighted3483": values["CLASS_INDEX_WEIGHTED_SAVED3483_SOURCE_OUTPUT"] + "/aggregate.hepta",
        "--previous3595": values["WEIGHTED_RMSPROP3595_BASIS_SOURCE_OUTPUT"] + "/aggregate.hepta",
        "--builder": "tool chain/builder", "--compiler": "tool chain/compiler",
        "--linker": "tool chain/linker", "--supervisor": str(root / "tools/current_runtime/unified_profiles_r126_v1/process.py"),
        "--repository": str(root), "--output": "native result/paired",
    }
    need(args == expected and len(native) == 25, "all native path arguments preserve spaces and complete parents")

    # Exercise every producer downstream of the supplied, already frozen joint3471.
    actual, actual_record = run(["make", "--no-print-directory", "-j4", "-o", "unified3471-training-source",
        *TARGETS, *overrides], root, output / "actual-parallel-source")
    actual_commands = commands(actual)
    need(len(actual_commands) == 9 and len({row[4] for row in actual_commands}) == 9,
         "all nine actual downstream producers execute once")
    source_output = Path(values["WEIGHTED_RMSPROP_SAVED3595_SOURCE_OUTPUT"])
    actual_source = (source_output / "aggregate.hepta").read_bytes()
    need(pin(actual_source) == SOURCE, "entire expected corrected3595 HIA source")
    source_report_raw = (source_output / "source-admission.json").read_bytes()
    source_report = json.loads(source_report_raw)
    need(source_report["status"] == "PASS_COMPLETE_WEIGHTED_AND_RMSPROP_SOURCE_COMPOSITION" and
         source_report["all_inputs_unchanged"] and source_report["functions"] == 3595,
         "entire original source admission succeeds")
    correction = source_report["proof"]["saved_geometry_correction"]
    need(correction["whole_previous3595_byte_inverse"] and correction["unchanged_previous_functions"] == 3593,
         "complete previous3595 inverse and all unaffected functions")
    need(all(row["status"] == "REJECTED" for row in source_report["rejection_controls"]),
         "original complete composition rejection controls")
    stages = {}
    for key, value in values.items():
        if key == "UNIFIED3471_TRAINING_SOURCE_OUTPUT":
            continue
        folder = Path(value)
        stages[key] = dict(source=pin((folder / "aggregate.hepta").read_bytes()),
                           admission=pin((folder / "source-admission.json").read_bytes()))
        shutil.copyfile(folder / "source-admission.json", output / (key.lower() + ".json"))

    replay, replay_record = run(["make", "--no-print-directory", "-n", "-j4",
        "weighted-rmsprop-saved3595-public63-replay", "weighted-ce-rmsprop-saved3595-public48-replay",
        "WEIGHTED_RMSPROP_SAVED3595_PUBLIC63_REPLAY_OUTPUT=replay result/public 63",
        "WEIGHTED_CE_RMSPROP_SAVED3595_PUBLIC48_REPLAY_OUTPUT=replay result/public 48"],
        root, output / "replay-entry-dry-run")
    replay_commands = commands(replay)
    need(len(replay_commands) == 2, "two separate saved comparison entries")
    need({dict(zip(row[5::2], row[6::2]))["--output"] for row in replay_commands} ==
         {"replay result/public 63", "replay result/public 48"}, "whole replay output paths")
    need({str(p.relative_to(root)): pin(p.read_bytes()) for p in root.rglob("*") if p.is_file()} == before,
         "complete Makefile, docs and every production input unchanged")
    need(a.joint3471.read_bytes() == joint.read_bytes() == parent, "whole original parent unchanged")
    report = dict(schema="heptatorch.saved3595.checkout-build-entries.v1",
        status="PASS_ACTUAL_DOWNSTREAM_SOURCE_AND_COMPLETE_BUILD_GRAPH",
        supplied_parent=PARENT, actual_source=SOURCE, complete_original_input_files=len(before),
        whole_inputs_unchanged=True, source_producers_actually_executed=9,
        full_graph_source_producers_dry_run=15, parallel_shared_dependencies_execute_once=True,
        paths_with_spaces_preserved=True, stages=stages, source_admission=pin(source_report_raw),
        processes=[dry_record, actual_record, replay_record], native_argv=native,
        native_resource_driver_unchanged=True, native_build_executed_here=False,
        supplied_joint3471_producer_reexecuted_here=False, saved_replays_executed_here=False,
        prior_actual_paired_native_and_saved_comparisons_are_separate=True,
        full_PyTorch_rewrite_complete=False)
    (output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: report[k] for k in ("status", "actual_source", "source_producers_actually_executed",
        "full_graph_source_producers_dry_run", "paths_with_spaces_preserved")}), flush=True)


if __name__ == "__main__":
    main()
