#!/usr/bin/env python3
"""Admit the complete checkout FMA parent and execute the unchanged double3395 source producer."""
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
    need(lock["schema"] == "heptatorch.portable-double3395.complete-inputs.v1", "complete source lock")
    for name, wanted in lock["files"].items():
        rel = Path(name)
        need(not rel.is_absolute() and ".." not in rel.parts, "contained complete input")
        need(pin(read(ROOT / rel)) == wanted, "entire frozen source input " + name)
    parent_raw = read(ROOT / "tools/current_runtime/portable_training_f32_tanh_vjp_v1/inputs-lock.json")
    parent = json.loads(parent_raw)
    need(len(parent["files"]) == 841 and
         all(lock["files"].get(name) == wanted for name, wanted in parent["files"].items()) and
         pin(parent_raw) == lock["original841_input_lock"], "all original 841 source inputs retained")
    ancestor_raw = read(ROOT / "tools/current_runtime/portable_training_f32_3395_v1/inputs-lock.json")
    ancestor = json.loads(ancestor_raw)
    need(len(ancestor["files"]) == 825 and pin(ancestor_raw) == lock["original825_input_lock"] and
         all(lock["files"].get(name) == wanted for name, wanted in ancestor["files"].items()),
         "all original 825 source inputs retained")
    return raw, lock
def inverse():
    raw = read(HERE / "compose-inverse.json")
    proof = json.loads(raw)
    source = read(HERE / "compose.py")
    need(pin(source) == proof["derived"], "whole portable double composer")
    for edit in reversed(proof["edits"]):
        at = edit["offset"]
        before, after = edit["before"].encode(), edit["after"].encode()
        need(source[at:at + len(after)] == after, "exact inverse edit position")
        source = source[:at] + before + source[at + len(after):]
    original = read(ROOT / proof["original_path"])
    need(source == original == read(HERE / "basis-compose-fma.py") and
         pin(original) == proof["original"] and proof["whole_original_inverse"] and
         proof["original_841_and825_inputs_preserved"] and proof["original_8_and4_controls_preserved"],
         "every byte of original portable FMA composer recovered")
    return pin(raw)

def double_producer_inverse():
    package = ROOT / "tools/current_runtime/rankn_f32_double3395_v1"
    index_raw = read(package / "source-index.json")
    need(pin(index_raw) == dict(bytes=2767, sha256="4542c92c4d91a533fcc7916a6d9f0ce81c7065f6633de0a174a62f0754df4abf"),
         "entire original double20 source index")
    index = json.loads(index_raw)
    need(len(index["files"]) == 19 and
         {p.name for p in package.iterdir()} == set(index["files"]) | {"source-index.json"},
         "whole original double20 source census")
    for name, wanted in index["files"].items():
        need(Path(name).name == name and pin(read(package / name)) == wanted,
             "entire original double input " + name)
    chains = (
        ("retarget-inverse.json", "basis3351-compose.py", "basis-compose.py",
         "original_compose", None),
        ("retarget3353-inverse.json", "basis3353-compose.py", "basis3351-compose.py",
         "original", "derived"),
        ("retarget3395-inverse.json", "compose.py", "basis3353-compose.py",
         "original", "current"),
    )
    result = []
    for contract_name, current_name, basis_name, old_key, current_key in chains:
        contract_raw = read(package / contract_name)
        contract = json.loads(contract_raw)
        current = read(package / current_name)
        recovered = current
        if current_key:
            need(pin(current) == contract[current_key], "whole current producer pin")
        for edit in reversed(contract["edits"]):
            before, after = edit["before"].encode(), edit["after"].encode()
            if "offset" in edit:
                at = edit["offset"]
                need(recovered[at:at + len(after)] == after, "whole original producer inverse position")
                recovered = recovered[:at] + before + recovered[at + len(after):]
            else:
                need(recovered.count(after) == edit["count"], "whole original producer inverse count")
                recovered = recovered.replace(after, before)
        need(recovered == read(package / basis_name) and pin(recovered) == contract[old_key],
             "every byte of the original producer recovered")
        result.append(dict(contract=contract_name, contract_identity=pin(contract_raw),
                           current=pin(current), restored=pin(recovered), complete_inverse=True))
    return dict(source_index=pin(index_raw), original_source_files=20,
                complete_three_generation_producer_inverses=result)
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated original source checks")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--parent-work", type=Path, required=True)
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

    parent = args.parent_work.absolute()
    need(parent != output and output not in parent.parents and parent not in output.parents,
         "separate immutable successful parent and new source output")
    phase("complete-fma-parent-revalidation", HERE / "parent_admission.py",
          ["--parent-work", parent, "--output", output / "parent-admission"],
          policy["original_source_phase_timeout_seconds"])
    parent_report_raw = read(output / "parent-admission/report.json")
    parent_report = json.loads(parent_report_raw)
    need(parent_report["status"] == "PASS_COMPLETE_CHECKOUT_FMA_PARENT_REVALIDATED" and
         parent_report["source"] == policy["parent"] and
         parent_report["original_source_inputs"] == 841 and parent_report["all_inputs_unchanged"] and
         parent_report["all_original841_and825_inputs_checked"] and
         parent_report["all_six_actual_parent_processes_checked"] and
         parent_report["whole_original_fma_source_and_proof_reproduced"] and
         parent_report["all_original8_source_controls_reexecuted"] and
         parent_report["all_original4_parent_controls_reexecuted"] and
         parent_report["parent_producer_reexecuted"] is False,
         "entire current FMA parent, original controls and physical process custody")
    controls8 = parent_report["original_source_corruption_controls"]
    controls4 = parent_report["original_parent_corruption_controls"]
    need([row["name"] for row in controls8] == policy["original_corruption_controls"] and
         len(controls8) == 8 and all(row["status"] == "PASS_EXPECTED_REJECTION" for row in controls8),
         "all eight actual original source controls")
    need([row["name"] for row in controls4] ==
         ["changed-parent-source", "missing-original-phase", "false-original-exit",
          "false-original-stdout-EOF"] and
         all(row["status"] == "PASS_EXPECTED_REJECTION" for row in controls4),
         "all four actual original parent controls")
    producer_inverse = double_producer_inverse()
    phase("complete-double-admission",
          ROOT / "tools/current_runtime/rankn_f32_double3395_v1/compose.py",
          ["--parent", parent / "aggregate.hepta", "--output", output / "source"],
          policy["original_double_source_timeout_seconds"])
    source = read(output / "source/aggregate.hepta")
    report_raw = read(output / "source/source-admission.json")
    report = json.loads(report_raw)
    need(report["status"] == "PASS_COMPLETE_SOURCE_INVERSE" and
         report["source"] == pin(source) == policy["source"] and
         report["parent"] == policy["parent"] and report["functions"] == 3395 and
         report["untouched_functions"] == 3393 and
         report["changed"] == ["ranknf64double_inner", "ranknf64double_inner_node"] and
         report["added"] == [] and report["all_inputs_unchanged"] and
         report["all3395_function_SSA_checked"] and report["whole_call_arities_and_DAG_checked"] and
         report["original_native_highest_SSA_slot_limit"] == 2047 and
         report["actual_source_highest_SSA_slot"] <= 2047,
         "complete original double3395 source admission")
    for name in ("complete_parent_inverse", "original_dtype4_admission_preserved",
                 "dtype0_now_admitted",
                 "all_other_dtype_geometry_Saved_lifetime_incoming_census_conditions_preserved",
                 "all3393_other_function_bodies_unchanged",
                 "F32_contraction_uses_existing_mulf_addf_and_actual_dtype_width",
                 "no_F64_compute_then_final_cast_added", "no_expected_tensor_words_embedded",
                 "prior_qualification_not_transferred_to_new_domain"):
        need(report[name] is True, "complete original double source predicate " + name)
    need(pin(report_raw) == policy["original_double_source_report"],
         "whole independently reproduced original double source report")
    inverse_raw = read(output / "source/whole-parent-inverse.json")
    delta_raw = read(output / "source/complete-delta.hepta")
    need(pin(inverse_raw) == report["whole_parent_inverse"] and
         pin(delta_raw) == report["whole_delta"], "complete original double inverse and delta")
    need(inputs()[0] == lock_raw and read(HERE / "policy.json") == policy_raw and
         inverse() == inverse_pin and double_producer_inverse() == producer_inverse,
         "all full input bytes and complete composer inverses unchanged")
    with (output / "aggregate.hepta").open("xb") as stream:
        stream.write(source)
    captured = {str(ROOT / name): wanted for name, wanted in lock["files"].items()}
    captured[str(HERE / "inputs-lock.json")] = pin(lock_raw)
    for name, wanted in parent_report["inputs"].items():
        need(captured.setdefault(name, wanted) == wanted, "same complete parent input")
    for path in (parent / "aggregate.hepta", output / "parent-admission/report.json",
                 output / "source/aggregate.hepta", output / "source/source-admission.json",
                 output / "source/whole-parent-inverse.json", output / "source/complete-delta.hepta",
                 output / "aggregate.hepta"):
        captured[str(path)] = pin(read(path))
    for entry in phases:
        logs = output / "processes" / entry["phase"]
        for name in ("request.json", "terminal.json", "runner.stdout", "runner.stderr"):
            captured[str(logs / name)] = pin(read(logs / name))
    need(all(pin(read(path)) == wanted for path, wanted in captured.items()),
         "every complete source, parent and process input reread")
    result = dict(schema="heptatorch.portable-double3395.complete-source.v1",
                  status="PASS_COMPLETE_CHECKOUT_SOURCE", source=pin(source), parent=policy["parent"],
                  parent_work=str(parent), functions=3395, source_inputs=len(lock["files"]),
                  inputs_lock=pin(lock_raw), source_from_complete_checkout_only=True,
                  historical_aggregate_input_paths_used=False,
                  all_original841_inputs_unchanged=True, all_original825_inputs_unchanged=True,
                  whole_original_portable_fma_composer_inverse=True,
                  whole_original_double_producer_inverses=producer_inverse,
                  actual_parent_revalidation=pin(parent_report_raw),
                  actual_parent_custody=parent_report["complete_original_fma_custody"],
                  actual_double_source_admission=pin(report_raw), composer_inverse=inverse_pin,
                  all_original8_source_controls_reexecuted=True,
                  all_original4_parent_controls_reexecuted=True,
                  actual_original_fma_corruption_controls=controls8,
                  actual_parent_corruption_controls=controls4,
                  all3395_function_SSA_checked=True, complete_call_arities_and_DAG_checked=True,
                  entire_corrected_tanh_vjp_retained=True,
                  all_inputs_unchanged=True, inputs=captured, processes=phases,
                  original_double_source_timeout_seconds=600,
                  native_built=False, native_executed=False, numerical_qualification_transferred=False,
                  full_pytorch_rewrite_complete=False)
    save(output / "source-admission.json", result)
    print(json.dumps({k: result[k] for k in ("status", "source", "functions", "source_inputs")}), flush=True)

if __name__ == "__main__":
    main()
