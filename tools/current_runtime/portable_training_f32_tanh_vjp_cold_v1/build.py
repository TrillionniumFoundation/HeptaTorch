#!/usr/bin/env python3
"""Build and compare two fresh native images from an actual portable 3395 source."""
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
    R.need(restored == R.read(HERE / "basis-run-fma.py") and R.pin(restored) == inverse["original"]
           and inverse["whole_original_inverse"]
           and inverse["all_original_controller_byte_limit_product_and_process_gates_preserved"],
           "all original 3395 cold controller bytes and predicates preserved")
    policy_raw = R.read(HERE / "policy.json")
    policy = json.loads(policy_raw)
    fixed = json.loads(R.read(HERE / "builder-lock.json"))
    work = args.source_work.absolute()
    source = work / "aggregate.hepta"
    proof = work / "source/source-admission.json"
    portable_proof = work / "source-admission.json"
    R.need(R.pin(R.read(source)) == policy["source"], "exact admitted checkout-produced runtime")
    source_lock = ROOT / "tools/current_runtime/portable_training_f32_tanh_vjp_v1/inputs-lock.json"
    R.need(R.pin(R.read(source_lock)) == policy["portable_source_lock"], "exact 841-input FMA source policy")
    supervisor = ROOT / "tools/current_runtime/unified_profiles_r126_v1/process.py"
    R.need(R.pin(R.read(supervisor)) == policy["supervisor"], "entire original physical process helper")
    os.umask(0o022)
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    config = dict(builder=str(work / "parent3395/parent3335/predecessor3324/dense/builder"),
                  builder_pins=fixed["builder_pins"], compiler=str(args.compiler.absolute()),
                  linker=str(args.linker.absolute()), tool_pins=fixed["tool_pins"],
                  supervisor=str(supervisor), source=str(source), source_pin=policy["source"],
                  source_report=str(proof), source_report_pin=R.pin(R.read(proof)),
                  source_repository=str(ROOT), source_producer_inputs=policy["original9_source_inputs"],
                  portable_source_report=str(portable_proof),
                  portable_source_report_pin=R.pin(R.read(portable_proof)),
                  portable_inputs_lock_pin=policy["portable_source_lock"],
                  expected_native=policy["native"], output=str(output / "build"))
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
    result = dict(schema="heptatorch.portable-f32-tanh-vjp.paired-build.v1",
                  status="PASS_COMPLETE_CHECKOUT_PAIRED_NATIVE_BUILD", source=policy["source"],
                  native=policy["native"], functions=3395, units=29, products_per_build=94,
                  paired_report=R.pin(paired_raw), portable_source_report=R.pin(R.read(portable_proof)),
                  source_inputs=841, all_original825_source_inputs_unchanged=True,
                  all_original759_source_inputs_unchanged=True,
                  whole_original_cold_controller_inverse=True, whole_controller_inputs=controller_inputs,
                  actual_terminal=terminal, every_original_native_limit_unchanged=True,
                  complete_cold_products_and_modes_identical=True, runtime_application_executed=False,
                  numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    R.save(output / "report.json", result)
    print(json.dumps({k:result[k] for k in ("status", "source", "native", "functions", "units")}), flush=True)


if __name__ == "__main__":
    main()
