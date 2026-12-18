#!/usr/bin/env python3
"""Build and compare two fresh double3395 images from an actual complete checkout source."""
import argparse
import importlib.util
import json
import os
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    spec.loader.exec_module(value)
    return value


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--source-work", type=Path, required=True)
    parser.add_argument("--parent-native", type=Path, required=True)
    parser.add_argument("--compiler", type=Path, required=True)
    parser.add_argument("--linker", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    R = module(HERE / "run.py", "portable3395_complete_cold_controller")
    R.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "isolated complete paired native build")
    lock_raw = R.read(HERE / "inputs-lock.json")
    lock = json.loads(lock_raw)
    for name, wanted in lock["files"].items():
        R.need(Path(name).name == name and R.pin(R.read(HERE / name)) == wanted,
               "entire frozen paired controller input " + name)
    inverse = json.loads(R.read(HERE / "controller-inverse.json"))
    restored = R.read(HERE / "run.py")
    R.need(R.pin(restored) == inverse["derived"], "entire current cold controller")
    for edit in reversed(inverse["edits"]):
        at = edit["offset"]
        before, after = edit["before"].encode(), edit["after"].encode()
        R.need(restored[at:at + len(after)] == after, "whole cold controller inverse position")
        restored = restored[:at] + before + restored[at + len(after):]
    R.need(restored == R.read(HERE / "basis-run-double3395.py") and R.pin(restored) == inverse["original"]
           and inverse["whole_original_inverse"]
           and inverse["all_original_controller_byte_limit_product_and_process_gates_preserved"],
           "all original 3395 cold controller bytes and predicates preserved")
    for proof_name, derived_name, basis_name in (
        ("double-admission-inverse.json", "double_admission.py", "basis-double_admission.py"),
        ("build-inverse.json", "build.py", "basis-build-fma.py"),
    ):
        complete_inverse = json.loads(R.read(HERE / proof_name))
        recovered = R.read(HERE / derived_name)
        R.need(R.pin(recovered) == complete_inverse["derived"], "whole additional derived controller")
        for edit in reversed(complete_inverse["edits"]):
            at = edit["offset"]
            before, after = edit["before"].encode(), edit["after"].encode()
            R.need(recovered[at:at + len(after)] == after, "entire additional controller inverse position")
            recovered = recovered[:at] + before + recovered[at + len(after):]
        R.need(recovered == R.read(HERE / basis_name) ==
               R.read(ROOT / complete_inverse["original_path"]) and
               R.pin(recovered) == complete_inverse["original"] and
               complete_inverse["whole_original_inverse"], "whole original helper/CLI recovered")
    policy_raw = R.read(HERE / "policy.json")
    policy = json.loads(policy_raw)
    fixed = json.loads(R.read(HERE / "builder-lock.json"))
    work = args.source_work.absolute()
    source = work / "aggregate.hepta"
    proof = work / "source/source-admission.json"
    portable_proof = work / "source-admission.json"
    portable_raw = R.read(portable_proof)
    portable = json.loads(portable_raw)
    R.need(portable["schema"] == "heptatorch.portable-double3395.complete-source.v1" and
           portable["status"] == "PASS_COMPLETE_CHECKOUT_SOURCE" and
           portable["source"] == policy["source"] and
           portable["source_inputs"] == policy["portable_double_source_inputs"] and
           portable["all_original841_inputs_unchanged"] and portable["all_original825_inputs_unchanged"],
           "actual complete successful portable double source")
    parent_work = Path(portable["parent_work"])
    R.need(parent_work.is_absolute() and parent_work != work, "separate admitted complete FMA parent")
    parent_source = parent_work / "aggregate.hepta"
    parent_proof = parent_work / "source/source-admission.json"
    parent_portable_proof = parent_work / "source-admission.json"
    R.need(R.pin(R.read(parent_source)) == policy["parent_source"] and
           R.pin(R.read(args.parent_native.absolute())) == policy["parent_native"],
           "exact entire successful FMA parent source and native image")
    double_lock = ROOT / "tools/current_runtime/portable_training_f32_double3395_v1/inputs-lock.json"
    R.need(R.pin(R.read(double_lock)) == policy["double_source_lock"] == portable["inputs_lock"],
           "entire frozen portable double source lock")
    R.need(R.pin(R.read(source)) == policy["source"], "exact admitted checkout-produced runtime")
    source_lock = ROOT / "tools/current_runtime/portable_training_f32_tanh_vjp_v1/inputs-lock.json"
    R.need(R.pin(R.read(source_lock)) == policy["portable_source_lock"], "exact 841-input FMA source policy")
    supervisor = ROOT / "tools/current_runtime/unified_profiles_r126_v1/process.py"
    R.need(R.pin(R.read(supervisor)) == policy["supervisor"], "entire original physical process helper")
    os.umask(0o022)
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    config = dict(builder=str(parent_work / "parent3395/parent3335/predecessor3324/dense/builder"),
                  builder_pins=fixed["builder_pins"], compiler=str(args.compiler.absolute()),
                  linker=str(args.linker.absolute()), tool_pins=fixed["tool_pins"],
                  supervisor=str(supervisor), source=str(parent_source), source_pin=policy["parent_source"],
                  source_report=str(parent_proof), source_report_pin=R.pin(R.read(parent_proof)),
                  source_repository=str(ROOT), source_producer_inputs=policy["original9_source_inputs"],
                  portable_source_report=str(parent_portable_proof),
                  portable_source_report_pin=R.pin(R.read(parent_portable_proof)),
                  portable_inputs_lock_pin=policy["portable_source_lock"],
                  expected_native=policy["parent_native"],
                  expected_double_native=policy["native"],
                  parent_native=str(args.parent_native.absolute()), double_source_root=str(work),
                  double_completion_report=str(portable_proof),
                  double_source_lock_pin=policy["double_source_lock"],
                  double_source_inputs=policy["portable_double_source_inputs"],
                  output=str(output / "build"))
    R.save(output / "config.json", config)
    controller_inputs = {str(HERE / "inputs-lock.json"): R.pin(lock_raw)}
    controller_inputs.update({str(HERE / name): want for name, want in lock["files"].items()})
    R.save(output / "controller-inputs.json", controller_inputs)
    process = module(supervisor, "portable3395_original_native_process")
    logs = output / "control"
    logs.mkdir(exist_ok=False)
    argv = [sys.executable, "-I", "-S", "-B", str(HERE / "run.py"),
            "--config", str(output / "config.json")]
    R.save(logs / "request.json", dict(argv=argv, cwd=str(ROOT), timeout_seconds=3600))
    terminal = process.execute(argv, logs, 3600, cwd=ROOT, mirror_stderr=True)
    R.save(logs / "terminal.json", terminal)
    for channel in ("stdout", "stderr"):
        R.need(R.pin(R.read(logs / ("runner." + channel))) ==
               dict(bytes=terminal[channel + "_bytes"], sha256=terminal[channel + "_sha256"]),
               "complete original native controller stream")
    R.need(terminal["started"] and terminal["exit_code"] == 0 and terminal["stdout_EOF"] and
           terminal["stderr_EOF"] and terminal["stderr_bytes"] == 0 and not any(terminal.get(k)
           for k in ("timed_out", "execution_error", "forced_cleanup", "cleanup_errors",
                     "terminated_process_groups", "running_descendants_after_cleanup")),
           "complete original native execution and cleanup predicate")
    paired_raw = R.read(output / "build/report.json")
    paired = json.loads(paired_raw)
    R.need(paired["status"] == "PASS_COMPLETE_PAIRED_COLD_BUILD" and paired["functions"] == 3395
           and paired["source"] == policy["source"] and paired["native"] == policy["native"]
           and paired["partition_units"] == 29 and paired["product_count"] == 94
           and paired["complete_products_identical"]
           and paired["complete_products_and_reports_reread_after_both_builds"]
           and paired["complete841_checkout_source_inputs_checked"]
           and paired["complete825_checkout_source_inputs_checked"]
           and paired["both_actual_successor_source_processes_and_streams_checked"]
           and paired["all_original759_source_inputs_preserved"]
           and paired["all_four_actual_source_processes_and_streams_checked"]
           and paired["all_inputs_unchanged"], "all actual complete paired source and native gates")
    R.need(R.read(HERE / "inputs-lock.json") == lock_raw and R.read(HERE / "policy.json") == policy_raw
           and all(R.pin(R.read(path)) == wanted for path, wanted in controller_inputs.items()),
           "all frozen native controller files unchanged")
    result = dict(schema="heptatorch.portable-double3395.paired-build.v1",
                  status="PASS_COMPLETE_CHECKOUT_PAIRED_NATIVE_BUILD", source=policy["source"],
                  native=policy["native"], functions=3395, units=29, products_per_build=94,
                  paired_report=R.pin(paired_raw), portable_source_report=R.pin(R.read(portable_proof)),
                  source_inputs=policy["portable_double_source_inputs"],
                  all_original841_source_inputs_unchanged=True,
                  all_original825_source_inputs_unchanged=True,
                  all_original759_source_inputs_unchanged=True,
                  whole_original_cold_controller_inverse=True, whole_controller_inputs=controller_inputs,
                  whole_original_double_admission_inverse=True, whole_original_portable_FMA_CLI_inverse=True,
                  actual_parent_source=policy["parent_source"], actual_parent_native=policy["parent_native"],
                  actual_terminal=terminal, every_original_native_limit_unchanged=True,
                  complete_cold_products_and_modes_identical=True, runtime_application_executed=False,
                  numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    R.save(output / "report.json", result)
    print(json.dumps({k:result[k] for k in ("status", "source", "native", "functions", "units")}), flush=True)


if __name__ == "__main__":
    main()
