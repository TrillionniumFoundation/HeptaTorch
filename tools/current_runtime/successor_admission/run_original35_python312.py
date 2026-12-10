#!/usr/bin/env python3
"""Execute all 35 original groups after a fresh, complete F64 physical replay."""
import argparse
import fcntl
import hashlib
import json
from pathlib import Path
import sys
import time
import traceback
import types

HERE = Path(__file__).resolve().parent
PROFILE = "6f29b2e1b1764748808d56d115bdda10782aff5040343f006468ae23f8d1cc55"
SUPERVISOR = "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
GROUPS = (
    ("bool27", 27), ("original76", 76), ("integral24", 24), ("sum_f32_17", 17),
    ("current35", 35), ("base270", 270), ("sum32", 32), ("live32", 32),
    ("logical147", 147), ("resource7", 7), ("asstrided16", 16), ("cat4", 4),
    ("metadata10", 10), ("generator131", 131), ("public_f64_logical192", 192),
    ("f64_48", 48), ("half47", 47), ("half_logical264", 264), ("half_transactions12", 12),
    ("numeric_predicates", 485), ("bf16_copy", 280), ("half_mul", 312), ("half_neg", 371),
    ("half_addsub", 1006), ("wide_neg", 405), ("half_div", 1196),
    ("public_f64_arithmetic", 2541), ("same_f64_arithmetic", 5088), ("typed_relu", 776),
    ("signbit", 97), ("typed_index_select", 866), ("indexed_f32", 331),
    ("forward_nograd", 462), ("join_forward", 414), ("spatial_forward", 344),
)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("actual original35 execution: " + message)


def load(path, raw, role):
    module = types.ModuleType(role)
    module.__file__ = str(path)
    sys.modules[role] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def clean(receipt):
    return (receipt.get("started") is True and receipt.get("exit_code") == 0
            and receipt.get("stdout_EOF") is True and receipt.get("stderr_EOF") is True
            and receipt.get("stderr_bytes") == 0 and not receipt.get("timed_out")
            and not receipt.get("forced_cleanup") and not receipt.get("cleanup_errors")
            and not receipt.get("running_descendants_after_cleanup")
            and not receipt.get("execution_error"))


def identities(value, profile):
    need(value["source_sha256"] == profile["source_sha256"]
         and value["native_sha256"] == profile["native_sha256"]
         and value["actual_build_sha256"] == profile["build_sha256"],
         "one unchanged actual candidate source, ELF and physical build")


def verify_result(value, profile):
    need(len(GROUPS) == 35 and sum(count for _, count in GROUPS) == 16365,
         "fixed original denominator")
    identities(value, profile)
    need(value["schema"] == "heptatorch.current-runtime.qualification.v1"
         and value["status"] == "PASS_CURRENT_RUNTIME_FOCUSED"
         and value["functions"] == profile["functions"] and value["units"] == profile["units"],
         "complete current-source qualification")
    need(value["required_suites"] == [name for name, _ in GROUPS]
         and value["required_cases"] == dict(GROUPS)
         and value["required_cases_total"] == value["executed_cases_total"] == 16365,
         "all original groups and their exact individual case denominators")
    rows = value["suites"]
    need([row["name"] for row in rows] == [name for name, _ in GROUPS],
         "complete original group order")
    for row, (name, count) in zip(rows, GROUPS):
        need(row["status"] == "PASS" and row["qualified"] is True and row["cases"] == count
             and clean(row["runner"]), "complete original suite, raw process and census: " + name)
    need(value["all_suites_executed"] is True and value["all_inputs_unchanged"] is True
         and value["input_recheck_errors"] == [] and value["failures"] == []
         and value["full_pytorch_rewrite_complete"] is False and value["schema_closure"] is False
         and value["full_project_status"] == "HOLD", "complete custody and finite qualification scope")
    view = value["mandatory_public_f64_view"]
    identities(view, profile)
    need(view["status"] == "PASS_PHYSICAL_F64_VIEW"
         and view["original_case_denominator"] == 188 and view["new_gate_case_denominator"] == 1124
         and view["original35_case_denominator"] == 16365
         and view["same_build_and_strict_reference_required"] is True,
         "all original35 groups remain gated by the same complete F64 physical replay")
    return dict(groups=35, cases=16365, mandatory_F64_cases=1124, mandatory_F64_sessions=1175)


def main():
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12),
         "CPython 3.12 is required for the frozen AST identities and Half input corpus")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepared", type=Path, required=True)
    parser.add_argument("--source-gate", type=Path, required=True)
    parser.add_argument("--expected-source-gate-sha256", required=True)
    parser.add_argument("--f64-execution-report", type=Path, required=True)
    parser.add_argument("--expected-f64-execution-sha256", required=True)
    parser.add_argument("--tool-build", type=Path, required=True)
    parser.add_argument("--expected-tool-build-sha256", required=True)
    parser.add_argument("--stack-build", type=Path, required=True)
    parser.add_argument("--torch-python", type=Path, required=True)
    parser.add_argument("--oracle-lock", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated -I -S -B coordinator")
    raw = (HERE / "profile.py").read_bytes()
    need(sha(raw) == PROFILE, "unchanged public physical input reader")
    common = load(HERE / "profile.py", raw, "successor_original35_actual_inputs")
    inputs = common.Inputs()
    inputs.bind(HERE / "profile.py", PROFILE)
    inputs.bind(Path(__file__).resolve())
    prepared = args.prepared.resolve(strict=True)
    repository = prepared / "candidate"
    runtime_path = repository / "tools/current_runtime/successor_admission/runtime.py"
    runtime = load(runtime_path, inputs.bind(runtime_path), "successor_original35_actual_source_runtime")
    profile = runtime.profile(inputs.bind)
    build = Path(profile["build_directory"])
    runtime.bind_actual_build(build, inputs)
    gate = json.loads(inputs.bind(args.source_gate.resolve(strict=True), args.expected_source_gate_sha256))
    need(gate["status"] == "PASS_SOURCE_ADMISSION_ONLY" and len(gate["stages"]) == 33
         and not gate["failures"] and gate["source_sha256"] == profile["source_sha256"]
         and gate["native_sha256"] == profile["native_sha256"]
         and gate["original_group_count"] == 35 and gate["original_case_count"] == 16365
         and gate["mandatory_f64_cases"] == 1124 and gate["mandatory_f64_sessions"] == 1175,
         "all unchanged original source gates on this actual image")
    f64 = json.loads(inputs.bind(args.f64_execution_report.resolve(strict=True),
                                args.expected_f64_execution_sha256))
    need(f64["status"] == "PASS_ACTUAL_ORIGINAL_F64_VIEW_AND_COMPLETE_PHYSICAL_REPLAY"
         and f64["cases"] == 1124 and f64["native_sessions"] == 1175
         and f64["source_sha256"] == profile["source_sha256"]
         and f64["native_sha256"] == profile["native_sha256"]
         and f64["build_sha256"] == profile["build_sha256"]
         and f64["source_gate_sha256"] == args.expected_source_gate_sha256
         and f64["historical_numerical_qualification_transferred"] is False
         and [r["name"] for r in f64["stages"]] ==
             ["strict-two-control-reference", "native-process", "physical-readback"]
         and all(clean(r["receipt"]) for r in f64["stages"]),
         "fresh complete F64 execution and physical reader precede original35")
    f64_directory = Path(f64["native_directory"])
    actual = json.loads(inputs.bind(f64_directory / "report.json"))
    physical = json.loads(inputs.bind(f64_directory / "physical-qualification.json"))
    identities(actual, profile)
    identities(physical, profile)
    need(actual["status"] == "PASS_NATIVE_F64_VIEW" and actual["cases"] == 1124
         and actual["native_sessions"] == 1175 and actual["failures"] == []
         and physical["status"] == "PASS_PHYSICAL_F64_VIEW" and physical["cases"] == 1124
         and physical["native_sessions"] == 1175 and physical["complete_raw_physical_replay"] is True,
         "complete original F64 producer and independent raw physical reader")
    tool_build = args.tool_build.resolve(strict=True)
    inputs.bind(tool_build / "build.json", args.expected_tool_build_sha256)
    supervisor_path = repository / "tests/current_runtime_process.py"
    supervisor = load(supervisor_path, inputs.bind(supervisor_path, SUPERVISOR),
                      "successor_original35_original_process_supervisor")
    output = args.output.absolute()
    need(output.resolve() == output and not output.exists(), "new physical original35 execution directory")
    output.mkdir(parents=True)
    core = [sys.executable, "-I", "-S", "-B"]
    native = output / "native"
    result = dict(schema="heptatorch.successor.original35-execution.v1", status="RUNNING",
                  source_sha256=profile["source_sha256"], native_sha256=profile["native_sha256"],
                  build_sha256=profile["build_sha256"], source_gate_sha256=args.expected_source_gate_sha256,
                  f64_execution_sha256=args.expected_f64_execution_sha256,
                  native_directory=str(native), stages=[], original_groups=35, original_cases=16365,
                  mandatory_F64_cases=1124, mandatory_F64_sessions=1175,
                  original_per_group_deadlines_unchanged=True,
                  historical_numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)

    def save():
        (output / "report.json").write_text(json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n")

    def stage(name, command, timeout):
        directory = output / name
        directory.mkdir()
        print(json.dumps(dict(stage=name, state="starting", argv=command)), flush=True)
        if name == "complete-original35":
            receipt = supervisor.execute(command, directory, timeout, cwd=repository, mirror_stderr=False)
        else:
            with args.oracle_lock.open("a+b") as oracle_lock:
                print(json.dumps(dict(stage=name, state="waiting-for-shared-oracle-lock")), flush=True)
                fcntl.flock(oracle_lock.fileno(), fcntl.LOCK_EX)
                receipt = supervisor.execute(command, directory, timeout, cwd=repository, mirror_stderr=False)
        receipt_path = directory / "process.json"
        with receipt_path.open("x") as stream:
            stream.write(json.dumps(receipt, indent=2, sort_keys=True, allow_nan=False) + "\n")
        result["stages"].append(dict(name=name, argv=command, process_directory=str(directory),
                                    process_sha256=sha(inputs.bind(receipt_path)), receipt=receipt))
        save()
        need(clean(receipt), "complete unchanged-supervisor stage: " + name)
        print(json.dumps(dict(stage=name, state="completed", exit_code=receipt["exit_code"])), flush=True)

    failed = False
    try:
        save()
        stage("strict-two-sqrt-control-reference", core + [
            str(repository / "tests/public_f64_sqrt_controls/run.py"),
            "--torch-python", str(args.torch_python.absolute()),
            "--output", str(output / "strict-two-sqrt-controls")], 600)
        stage("strict-sixteen-semantic-reference", core + [
            str(repository / "tools/current_runtime/canonical927_integration/semantic_reference_runner.py"),
            "--torch-python", str(args.torch_python.absolute()),
            "--output", str(output / "strict-sixteen-semantics")], 600)
        stage("strict-ten-typed-control-reference", core + [
            str(repository / "tests/typed_relu_controls/run.py"),
            "--torch-python", str(args.torch_python.absolute()),
            "--output", str(output / "strict-ten-typed-controls")], 600)
        stage("complete-original35", core + [
            str(repository / "tests/qualify_current_runtime.py"), "--build-directory", str(build),
            "--torch-python", str(args.torch_python.absolute()), "--tool-build", str(tool_build),
            "--stack-build", str(args.stack_build.resolve(strict=True)),
            "--f64-view-directory", str(f64_directory), "--oracle-lock", str(args.oracle_lock.absolute()), "--output", str(native)], 43200)
        raw = inputs.bind(native / "qualification.json")
        result["qualification_sha256"] = sha(raw)
        result["census"] = verify_result(json.loads(raw), profile)
        runtime.bind_actual_build(build, inputs)
        inputs.recheck()
        result["status"] = "PASS_ACTUAL_ORIGINAL35_COMPLETE_PHYSICAL_QUALIFICATION"
    except BaseException:
        failed = True
        result.update(status="FAIL_ACTUAL_ORIGINAL35_CHAIN", error=traceback.format_exc())
        qualification = native / "qualification.json"
        if qualification.is_file():
            try:
                raw = inputs.bind(qualification)
                partial = json.loads(raw)
                result["qualification_sha256"] = sha(raw)
                result["failed_qualification_diagnostics"] = {
                    key: partial.get(key) for key in (
                        "status", "executed_cases_total", "all_suites_executed",
                        "all_inputs_unchanged", "input_recheck_errors", "failures")
                }
            except Exception:
                result["failed_qualification_read_error"] = traceback.format_exc()
    finally:
        result["inputs"] = inputs.records
        save()
        print(json.dumps(dict(status=result["status"], stages=len(result["stages"]),
                              qualification_sha256=result.get("qualification_sha256"))), flush=True)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
