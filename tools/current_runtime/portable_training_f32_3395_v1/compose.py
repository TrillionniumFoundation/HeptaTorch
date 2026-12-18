#!/usr/bin/env python3
"""Reconstruct the exact joined 3395 runtime from a complete repository checkout."""
import argparse
import hashlib
import importlib.util
import json
import os
import stat
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(),
         "complete ordinary input " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    need(len(raw) == before.st_size and all(getattr(before, k) == getattr(after, k)
         for k in ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")),
         "stable entire input " + str(path))
    return raw


def save(path, value):
    with Path(path).open("x") as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


def write(path, raw):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)


def module(path, name):
    raw = read(path)
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    spec.loader.exec_module(value)
    need(read(path) == raw, "whole imported module unchanged")
    return value


def inputs():
    raw = read(HERE / "inputs-lock.json")
    lock = json.loads(raw)
    for rel, wanted in lock["files"].items():
        path = Path(rel)
        need(not path.is_absolute() and ".." not in path.parts, "contained source input")
        need(pin(read(ROOT / path)) == wanted, "entire frozen source input " + rel)
    legacy = json.loads(read(ROOT / "tools/current_runtime/portable3335_r138_v1/inputs-lock.json"))
    need(len(legacy["files"]) == 759 and
         all(lock["files"].get(rel) == wanted for rel, wanted in legacy["files"].items()),
         "all 759 original source dependencies preserved")
    return raw, lock


def check_join_inverse():
    proof = json.loads(read(HERE / "join-inverse.json"))
    source = read(HERE / "join.py")
    need(pin(source) == proof["derived"], "complete relocated join")
    for edit in reversed(proof["edits"]):
        at = edit["offset"]
        before, after = edit["before"].encode(), edit["after"].encode()
        need(source[at:at + len(after)] == after, "exact whole join inverse position")
        source = source[:at] + before + source[at + len(after):]
    original = read(ROOT / proof["original_path"])
    need(source == original and pin(original) == proof["original"] and
         proof["whole_original_inverse"] and proof["semantic_checks_removed"] == 0,
         "every byte of the original 3395 join restored")
    return proof


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated original source checks")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    os.umask(0o022)
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    lock_raw, lock = inputs()
    policy_raw = read(HERE / "policy.json")
    policy = json.loads(policy_raw)
    join_inverse = check_join_inverse()
    process_path = ROOT / "tools/current_runtime/unified_profiles_r126_v1/process.py"
    need(pin(read(process_path)) == policy["supervisor"], "entire original process supervisor")
    process = module(process_path, "portable3395_original_process")
    phases = []

    def phase(label, script, arguments):
        logs = output / "processes" / label
        logs.mkdir(parents=True, exist_ok=False)
        argv = [sys.executable, "-I", "-S", "-B", str(script), *map(str, arguments)]
        save(logs / "request.json", dict(argv=argv, cwd=str(ROOT), timeout_seconds=2400))
        terminal = process.execute(argv, logs, 2400, cwd=ROOT, mirror_stderr=True)
        save(logs / "terminal.json", terminal)
        phases.append(dict(phase=label, terminal=terminal))
        for channel in ("stdout", "stderr"):
            need(pin(read(logs / ("runner." + channel))) ==
                 dict(bytes=terminal[channel + "_bytes"], sha256=terminal[channel + "_sha256"]),
                 "complete phase stream " + label + "/" + channel)
        need(terminal["started"] and terminal["exit_code"] == 0 and terminal["stdout_EOF"] and
             terminal["stderr_EOF"] and terminal["stderr_bytes"] == 0 and
             not any(terminal.get(k) for k in ("timed_out", "execution_error", "forced_cleanup",
                     "cleanup_errors", "terminated_process_groups", "running_descendants_after_cleanup")),
             "actual complete source phase " + label)
        print(json.dumps(dict(phase=label, exit_code=0)), flush=True)

    runtime = ROOT / "tools/current_runtime"
    parent = output / "parent3335"
    phase("complete-checkout3335", runtime / "portable3335_r138_v1/compose.py",
          ["--output", parent])
    parent_report_raw = read(parent / "source-admission.json")
    parent_report = json.loads(parent_report_raw)
    need(parent_report["status"] == "PASS_COMPLETE_CHECKOUT_SOURCE" and
         parent_report["source"] == policy["parents"]["private3335"] and
         parent_report["source_inputs"] == 759 and
         parent_report["source_from_complete_checkout_only"] and
         not parent_report["historical_aggregate_input_paths_used"] and
         parent_report["all_original633_inputs_unchanged"] and
         parent_report["all_original671_inputs_unchanged"] and
         parent_report["all727_predecessor_source_bindings_unchanged"] and
         parent_report["whole_parent_inverse"] and parent_report["all3335_function_SSA_checked"] and
         parent_report["complete_call_arities_and_DAG_checked"] and parent_report["all_inputs_unchanged"],
         "complete actual original 3335 checkout admission")
    common = read(parent / "predecessor3324/aggregate.hepta")
    ancestor = read(parent / "predecessor3324/baseline3294/common3227/aggregate.hepta")
    private = read(parent / "aggregate.hepta")
    need(pin(common) == policy["parents"]["common3324"] and
         pin(ancestor) == policy["parents"]["common3227"] and
         pin(private) == policy["parents"]["private3335"], "entire checkout-produced parents")
    write(output / "ancestral3227.hepta", ancestor)

    helper = module(runtime / "f64_training_joint3368_v2/basis-graft3271.py",
                    "portable3395_original_whole_graft")
    delta_raw = read(HERE / "training-delta.hepta")
    order = json.loads(read(HERE / "training-order.json"))
    need(pin(delta_raw) == order["source"] == policy["training_delta"], "entire training HIA source")
    delta = helper.bodies(helper.HEADER + delta_raw, 55)
    changed, added = order["changed"], order["added"]
    need(len(changed) == 11 and len(added) == 44 and
         list(delta) == changed + added and b"".join(delta.values()) == delta_raw,
         "all 55 whole training functions and exact source order")
    old_proof_raw = read(ROOT / "reports/f64_training_joint3368_v2/complete-source-admission.json")
    old_proof = json.loads(old_proof_raw)
    need(pin(old_proof_raw) == policy["original3368_source_admission"] and
         old_proof["source"] == policy["parents"]["training3368"] and
         old_proof["graft"]["changed_joint"] == changed and
         old_proof["graft"]["added_training"] == added,
         "complete original training source provenance")
    training_proofs = {}
    for label, raw, count, wanted in (
            ("training3271", ancestor, 3227, policy["parents"]["training3271"]),
            ("training", common, 3324, policy["parents"]["training3368"])):
        before = helper.bodies(raw, count)
        need(all(n in before for n in changed) and all(n not in before for n in added),
             "whole training replacement and addition populations")
        source = raw
        replacements = {}
        for name in changed:
            need(pin(before[name]) == old_proof["graft"]["changed_joint_bodies"][name]["original"] and
                 pin(delta[name]) == old_proof["graft"]["changed_joint_bodies"][name]["current"] and
                 source.count(before[name]) == 1, "whole original training replacement " + name)
            replacements[name] = dict(original=before[name].decode(), replacement=delta[name].decode())
            source = source.replace(before[name], delta[name], 1)
        suffix = b"".join(delta[name] for name in added)
        source += suffix
        need(pin(source) == wanted and helper.bodies(source, count + 44) == {**before, **delta},
             "entire original training source reproduced " + label)
        restored = source[:-len(suffix)]
        for name in reversed(changed):
            need(restored.count(delta[name]) == 1, "one whole training inverse body")
            restored = restored.replace(delta[name], before[name], 1)
        need(restored == raw, "all original training parent bytes recovered")
        write(output / label / "aggregate.hepta", source)
        proof = dict(parent=pin(raw), source=pin(source), functions=count + 44,
                     replacements=replacements, append_order=added, appended=pin(suffix),
                     whole_parent_inverse=True, source_from_complete_checkout_only=True)
        save(output / label / "whole-parent-inverse.json", proof)
        training_proofs[label] = dict(source=pin(source),
                                     proof=pin(read(output / label / "whole-parent-inverse.json")))

    phase("original-f32-nonleaf3348", runtime / "rankn_f32_nonleaf3348_v1/compose.py",
          ["--parent", parent / "aggregate.hepta", "--output", output / "f32-base"])
    phase("original-f32-integer-tanh3351", runtime / "rankn_f32_tanh3351_v1/compose.py",
          ["--parent", output / "f32-base/aggregate.hepta", "--output", output / "math-source"])
    need(pin(read(output / "f32-base/aggregate.hepta")) == policy["parents"]["f323348"] and
         pin(read(output / "math-source/aggregate.hepta")) == policy["parents"]["math3351"],
         "entire actual F32 component sources")
    phase("whole-original3395-join", HERE / "join.py", ["--work", output])
    source = read(output / "source/aggregate.hepta")
    report_raw = read(output / "source/source-admission.json")
    report = json.loads(report_raw)
    need(report["status"] == "PASS_COMPLETE_TRAINING_JOINT3395_SOURCE_ONLY" and
         report["source"] == pin(source) == policy["source"] and report["functions"] == 3395 and
         report["all3395_function_SSA_checked"] and report["all_complete_inputs_unchanged"] and
         report["original_native_highest_SSA_slot_limit"] == 2047 and
         report["actual_source_highest_SSA_slot"] <= 2047 and
         report["graft"]["joint_parent_complete_inverse"] and
         report["graft"]["training_parent_complete_ordered_projection"] and
         report["graft"]["complete_3392_parent_inverse"] and
         report["graft"]["complete_3348_math_parent_inverse"] and
         report["graft"]["complete_training_source_reproduced"] and
         report["graft"]["conflicts"] == [] and report["graft"]["added_name_collisions"] == [],
         "all original final source and inverse checks")
    need(inputs()[0] == lock_raw and read(HERE / "policy.json") == policy_raw and
         check_join_inverse() == join_inverse, "all frozen input bytes unchanged")
    write(output / "aggregate.hepta", source)
    result = dict(schema="heptatorch.portable-training-f32-3395.complete-source.v1",
                  status="PASS_COMPLETE_CHECKOUT_SOURCE", source=pin(source), functions=3395,
                  source_from_complete_checkout_only=True, historical_aggregate_input_paths_used=False,
                  all_original759_inputs_unchanged=True, source_inputs=len(lock["files"]),
                  inputs_lock=pin(lock_raw), original3335_source_admission=pin(parent_report_raw),
                  actual3395_source_admission=pin(report_raw), training_sources=training_proofs,
                  all_original3395_source_checks_preserved=True, whole_original_join_inverse=True,
                  whole_parent_inverse=True, all3395_function_SSA_checked=True,
                  complete_call_arities_and_DAG_checked=True, all_inputs_unchanged=True,
                  training_HIA_deltas_replayed_from_checkout=True,
                  historical_training_producers_rerun=False, processes=phases,
                  derived_builder=parent_report["derived_builder"], native_built=False,
                  native_executed=False, numerical_qualification_transferred=False,
                  full_pytorch_rewrite_complete=False)
    save(output / "source-admission.json", result)
    print(json.dumps({k:result[k] for k in ("status", "source", "functions", "source_inputs")}), flush=True)


if __name__ == "__main__":
    main()
