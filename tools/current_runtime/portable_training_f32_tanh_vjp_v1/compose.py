#!/usr/bin/env python3
"""Rebuild the complete 3395 parent and apply its one-function HIA tanh VJP successor."""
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
    need(lock["schema"] == "heptatorch.portable-f32-tanh-vjp.complete-inputs.v1", "complete source lock")
    for name, wanted in lock["files"].items():
        rel = Path(name)
        need(not rel.is_absolute() and ".." not in rel.parts, "contained complete input")
        need(pin(read(ROOT / rel)) == wanted, "entire frozen source input " + name)
    parent_raw = read(ROOT / "tools/current_runtime/portable_training_f32_3395_v1/inputs-lock.json")
    parent = json.loads(parent_raw)
    need(len(parent["files"]) == 825 and
         all(lock["files"].get(name) == wanted for name, wanted in parent["files"].items()) and
         pin(parent_raw) == lock["original825_input_lock"], "all original 825 source inputs retained")
    return raw, lock

def inverse():
    raw = read(HERE / "apply-inverse.json")
    proof = json.loads(raw)
    source = read(HERE / "apply.py")
    need(pin(source) == proof["derived"], "whole derived FMA composer")
    for edit in reversed(proof["edits"]):
        at = edit["offset"]
        before, after = edit["before"].encode(), edit["after"].encode()
        need(source[at:at + len(after)] == after, "exact inverse edit position")
        source = source[:at] + before + source[at + len(after):]
    original = read(ROOT / proof["original_path"])
    need(source == original and pin(original) == proof["original"] and
         proof["whole_original_inverse"] and proof["structural_checker_calls_removed"] == 0 and
         proof["whole_corruption_controls_removed"] == 0 and proof["HIA_function_edits"] == 0,
         "every byte of original FMA source checker recovered")
    return pin(raw)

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
    inverse_pin = inverse()
    supervisor_path = ROOT / "tools/current_runtime/unified_profiles_r126_v1/process.py"
    need(pin(read(supervisor_path)) == policy["supervisor"], "entire original process supervisor")
    supervisor = module(supervisor_path, "portable_fma_original_process")
    phases = []

    def phase(label, script, arguments, seconds):
        logs = output / "processes" / label
        logs.mkdir(parents=True, exist_ok=False)
        argv = [sys.executable, "-I", "-S", "-B", str(script), *map(str, arguments)]
        save(logs / "request.json", dict(argv=argv, cwd=str(ROOT), timeout_seconds=seconds))
        terminal = supervisor.execute(argv, logs, seconds, cwd=ROOT, mirror_stderr=True)
        save(logs / "terminal.json", terminal)
        phases.append(dict(phase=label, terminal=terminal))
        for channel in ("stdout", "stderr"):
            need(pin(read(logs / ("runner." + channel))) ==
                 dict(bytes=terminal[channel + "_bytes"], sha256=terminal[channel + "_sha256"]),
                 "entire phase stream " + label + "/" + channel)
        need(terminal["started"] and terminal["exit_code"] == 0 and terminal["stdout_EOF"] and
             terminal["stderr_EOF"] and terminal["stderr_bytes"] == 0 and
             not any(terminal.get(k) for k in ("timed_out", "execution_error", "forced_cleanup",
                     "cleanup_errors", "terminated_process_groups", "running_descendants_after_cleanup")),
             "actual complete source phase " + label)
        print(json.dumps(dict(phase=label, exit_code=0)), flush=True)

    parent = output / "parent3395"
    phase("complete-checkout3395",
          ROOT / "tools/current_runtime/portable_training_f32_3395_v1/compose.py",
          ["--output", parent], policy["original_parent_timeout_seconds"])
    phase("complete-tanh-vjp-fma", HERE / "apply.py",
          ["--parent", parent / "aggregate.hepta",
           "--parent-proof", parent / "source/source-admission.json", "--output", output / "source"],
          policy["original_source_phase_timeout_seconds"])
    source = read(output / "source/aggregate.hepta")
    report_raw = read(output / "source/source-admission.json")
    report = json.loads(report_raw)
    need(report["status"] == "PASS_COMPLETE_F32_TANH_VJP_FMA_SOURCE_ONLY" and
         report["source"] == pin(source) == policy["source"] and
         report["parent"] == policy["parent"] and report["functions"] == 3395 and
         report["all_complete_inputs_unchanged"] and report["all3395_function_SSA_checked"] and
         report["original_native_highest_SSA_slot_limit"] == 2047 and
         report["actual_source_highest_SSA_slot"] <= 2047,
         "complete original FMA successor source admission")
    controls = report["corruption_controls"]
    need([entry["name"] for entry in controls] == policy["original_corruption_controls"] and
         all(entry["status"] == "PASS_EXPECTED_REJECTION" for entry in controls),
         "all eight actual original whole-body corruption rejections")
    parent_checker = module(HERE / "parent_admission.py", "portable_fma_parent_readback")
    parent_proof_raw = read(parent / "source/source-admission.json")
    custody = parent_checker.admit(parent / "aggregate.hepta",
                                  parent / "source/source-admission.json", parent_proof_raw, read)
    need(custody == report["portable_parent_admission"], "complete physical parent custody reread")
    controls = []
    top_path = parent / "source-admission.json"
    top_raw = read(top_path)
    original_top = json.loads(top_raw)
    mutations = (
        ("changed-parent-source", lambda value: value["source"].update(sha256="0" * 64)),
        ("missing-original-phase", lambda value: value["processes"].pop()),
        ("false-original-exit", lambda value: value["processes"][0]["terminal"].update(exit_code=1)),
        ("false-original-stdout-EOF", lambda value: value["processes"][0]["terminal"].update(stdout_EOF=False)),
    )
    for label, mutate in mutations:
        damaged = json.loads(top_raw)
        mutate(damaged)
        bad_raw = (json.dumps(damaged, sort_keys=True, indent=2) + "\n").encode()
        need(damaged != original_top, "real parent evidence corruption " + label)
        def altered_reader(path):
            return bad_raw if Path(path) == top_path else read(path)
        try:
            parent_checker.admit(parent / "aggregate.hepta", parent / "source/source-admission.json",
                                 parent_proof_raw, altered_reader)
        except ValueError as error:
            controls.append(dict(name=label, status="PASS_EXPECTED_REJECTION", error=str(error)))
        else:
            raise ValueError("corrupt actual parent evidence accepted: " + label)
    need(inputs()[0] == lock_raw and read(HERE / "policy.json") == policy_raw and
         inverse() == inverse_pin, "all full input bytes and exact composer inverse unchanged")
    with (output / "aggregate.hepta").open("xb") as stream:
        stream.write(source)
    result = dict(schema="heptatorch.portable-f32-tanh-vjp.complete-source.v1",
                  status="PASS_COMPLETE_CHECKOUT_SOURCE", source=pin(source), parent=policy["parent"],
                  functions=3395, source_inputs=len(lock["files"]), inputs_lock=pin(lock_raw),
                  source_from_complete_checkout_only=True, historical_aggregate_input_paths_used=False,
                  all_original825_inputs_unchanged=True, whole_original_fma_composer_inverse=True,
                  original_fma_semantic_checks_preserved=True, actual_parent_custody=custody,
                  actual_fma_source_admission=pin(report_raw), composer_inverse=inverse_pin,
                  all3395_function_SSA_checked=True, complete_call_arities_and_DAG_checked=True,
                  all_inputs_unchanged=True, actual_parent_corruption_controls=controls, processes=phases,
                  native_built=False, native_executed=False, numerical_qualification_transferred=False,
                  full_pytorch_rewrite_complete=False)
    save(output / "source-admission.json", result)
    print(json.dumps({k: result[k] for k in ("status", "source", "functions", "source_inputs")}), flush=True)

if __name__ == "__main__":
    main()
