#!/usr/bin/env python3
"""Execute one bound original-method capture/native/compare pipeline; never build an image."""
import argparse
import json
from pathlib import Path
import sys

from common import (SCHEMA, check_inputs, check_ready, content_identity, enc, error_record,
                    pin, process_complete, put, read_pin, require, sha)

SUITE = Path(__file__).resolve().parent
ROOT = SUITE.parents[1]
sys.path.insert(0, str(ROOT / "tests"))
import current_runtime_process as supervisor
import pinned_reference_custody as custody

def bind(path, expected=None):
    raw = Path(path).read_bytes()
    if expected is not None:
        require(sha(raw) == expected, "complete fixed framework/readback input")
    return raw

def observed_reference(q, out, phase, capture_report=None, native_report=None):
    target = out / ("reference-" + phase)
    execution = out / ("execution-reference-" + phase)
    execution.mkdir()
    binding = {"phase": phase, "request": q}
    if phase == "compare":
        binding.update(capture_report=capture_report, native_report=native_report)
    put(target.with_name(target.name + ".binding.json"), binding)
    argv = [q["reference_python"]["path"], "-B", str(SUITE / "reference.py"), "--output", str(target)]
    result = custody.supervise(supervisor, argv, execution, 300, ROOT, bind)
    put(execution / "process.json", result)
    process_complete(execution, result)
    report_path = target / "report.json"
    report_raw = report_path.read_bytes()
    report = json.loads(report_raw)
    custody_result = custody.read(ROOT, target, execution, report, bind,
                                  "tests/f32_mean_original_cpu/reference.py", allow=False)
    put(execution / "READBACK.json", custody_result)
    require(report["phase"] == phase and report["production_oracle_qualified"] is True,
            "same strict actual original-method reference phase")
    return report, {"path": str(report_path), **pin(report_raw)}, result

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--request", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    a = parser.parse_args()
    q_raw = a.request.read_bytes()
    q = json.loads(q_raw)
    check_ready(q)
    require(Path.cwd().resolve() == ROOT and sys.flags.dont_write_bytecode
            and not sys.flags.optimize, "actual runner requires its prepared repository and -B")
    fixed, files, source, cold = check_inputs(q, ROOT, SUITE)
    out = a.output.resolve()
    require(not out.exists() and not out.is_symlink() and not out.is_relative_to(ROOT),
            "fresh full numerical observation directory outside the prepared repository")
    out.mkdir(parents=True)
    (out / "REQUEST.json").write_bytes(q_raw)
    result = {"schema": SCHEMA, "status": "RUNNING", "source": q["source"], "cold": q["cold"],
              "native": q["native"], "client_root": q["client_root"],
              "upstream_commit": fixed["upstream_commit"],
              "original_test_methods": q["methods"],
              "original_cases_generated_by_make_tensor": True,
              "custom_expected_values_or_tolerances": False,
              "compiler_source_or_cold_admission_executed": False,
              "previous_qualification_transferred": False, "stages": {}}
    try:
        capture, capture_pin, process = observed_reference(q, out, "capture")
        result["stages"]["reference_capture"] = {"report": capture_pin, "process": process}
        require(capture["status"] == "OBSERVED_ORIGINAL_MEAN_REFERENCE"
                and capture["passed_methods"] == 2 and capture["total_calls"] == 8,
                "all original reference calls captured, before native")
        native_out = out / "native"
        native_execution = out / "execution-native"
        native_execution.mkdir()
        nb = put(out / "NATIVE_BINDING.json", {"request": q, "capture_report": capture_pin})
        argv = [q["reference_python"]["path"], "-B", str(SUITE / "native.py"),
                "--binding", nb["path"], "--output", str(native_out)]
        process = supervisor.execute(argv, native_execution, 300, cwd=ROOT)
        put(native_execution / "process.json", process)
        process_complete(native_execution, process)
        native_raw = (native_out / "report.json").read_bytes()
        native = json.loads(native_raw)
        native_pin = {"path": str(native_out / "report.json"), **pin(native_raw)}
        result["stages"]["native"] = {"report": native_pin, "process": process}
        require(native["status"] == "OBSERVED_NATIVE_MEAN_CALLS"
                and native["captured_methods"] == 2 and native["total_calls"] == 8
                and native["capture_report"] == capture_pin
                and native["native_imported_oracle_modules"] == [],
                "complete native calls and untouched reference separation")
        for group in native["methods"]:
            require(group["owner"]["only_descriptor_pages_remain"] is True
                    and group["owner"]["all_eight_tables_checked"] is True
                    and group["replay"]["all_wire_bytes_equal"] is True,
                    "original full Owner contract and same-image whole-frame replay")
        comparison, comparison_pin, process = observed_reference(
            q, out, "compare", capture_report=capture_pin, native_report=native_pin)
        result["stages"]["original_comparison"] = {"report": comparison_pin, "process": process}
        require(comparison["status"] == "OBSERVED_ORIGINAL_MEAN_COMPARISON",
                "original method comparison completed with full custody")
        passed = comparison["comparison_status"] == "PASS"
        result.update(status=("PASS_ORIGINAL_MEAN_CPU_TWO_METHODS" if passed
                              else "FAIL_ORIGINAL_MEAN_CPU_TWO_METHODS"),
                      passed_methods=comparison["passed_methods"], expected_methods=2,
                      native_calls=8, comparison_calls=comparison["total_calls"],
                      owner_methods=2, replay_methods=2,
                      numerical_success=passed, original_comparison=comparison["comparison_status"])
        check_inputs(q, ROOT, SUITE)
        require(a.request.read_bytes() == q_raw, "original complete execution request unchanged")
    except BaseException as error:
        result.update(status="FAILED_EXECUTION_OR_CUSTODY", error=error_record(error))
    put(out / "REPORT.json", result)
    print(json.dumps({k: result.get(k) for k in ("status", "passed_methods", "expected_methods",
                                               "native_calls", "comparison_calls", "error")},
                     sort_keys=True), flush=True)
    return 0 if result["status"] == "PASS_ORIGINAL_MEAN_CPU_TWO_METHODS" else 1

if __name__ == "__main__":
    raise SystemExit(main())
