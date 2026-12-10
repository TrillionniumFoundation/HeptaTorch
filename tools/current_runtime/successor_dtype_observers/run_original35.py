#!/usr/bin/env python3
"""Run every original source gate, F64 view case and all35 groups on one fresh unified candidate."""
import argparse
import hashlib
import json
from pathlib import Path
import stat
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PROFILE = "6f29b2e1b1764748808d56d115bdda10782aff5040343f006468ae23f8d1cc55"
SUPERVISOR = "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
FULL35 = "f72814fa7887521bcf0567d14cd2c0a862a6f38e11bc63766206720088956bb1"
F64 = "36ac8b582f9f361060e2506c15fa643538b37de70d2722625a9b7da8612dc4c5"

def need(value, message):
    if not value:
        raise ValueError("fresh unified original35 execution: " + message)
def sha(raw):
    return hashlib.sha256(raw).hexdigest()
def load(path, role, expected=None):
    raw = Path(path).read_bytes()
    need(expected is None or sha(raw) == expected, "complete helper: " + str(path))
    value = types.ModuleType(role)
    value.__file__ = str(path)
    sys.modules[role] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value
def clean(receipt):
    return (receipt.get("started") is True and receipt.get("exit_code") == 0
        and receipt.get("stdout_EOF") is True and receipt.get("stderr_EOF") is True
        and receipt.get("stderr_bytes") == 0 and not receipt.get("timed_out")
        and not receipt.get("forced_cleanup") and not receipt.get("cleanup_errors")
        and not receipt.get("running_descendants_after_cleanup") and not receipt.get("execution_error"))
def dump(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("prepared", "source-repository", "torch-python", "oracle-lock", "tool-build", "stack-build", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    for name in ("unified-preparation", "source-contract", "tool-build"):
        parser.add_argument("--expected-" + name + "-sha256", required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12),
         "isolated unoptimized CPython3.12 -I -S -B")
    common = load(ROOT / "tools/current_runtime/successor_admission/profile.py", "unified35_run_inputs", PROFILE)
    inputs = common.Inputs()
    contract_raw = inputs.bind(HERE / "original35-source-contract.json", args.expected_source_contract_sha256)
    contract = json.loads(contract_raw)
    for name, digest in contract["inputs"].items():
        inputs.bind(HERE / name, digest)
    prepared = args.prepared.resolve(strict=True)
    repository = prepared / "candidate"
    preparation = json.loads(inputs.bind(prepared / "unified-preparation.json",
                                         args.expected_unified_preparation_sha256))
    need(preparation["status"] == "PREPARED_UNIFIED_ALL206_RESOURCE_F64_AND_UNIQUE_HALF_ONLY"
         and preparation["original_files"] == 206 and preparation["all206_whole_file_inverses_verified"] is True
         and preparation["fixed_reference_unique_files"] == 12570
         and preparation["source_contract_sha256"] == args.expected_source_contract_sha256
         and preparation["original35_groups"] == 35 and preparation["original35_cases"] == 16365
         and preparation["mandatory_F64_cases"] == 1124 and preparation["mandatory_F64_sessions"] == 1175
         and preparation["numerical_qualification_granted"] is False,
         "complete unified source preparation grants no inherited numerical PASS")
    for row in preparation["predecessor_preparations"].values():
        raw = inputs.bind(Path(row["path"]), row["sha256"])
        need(len(raw) == row["bytes"] and json.loads(raw)["status"] == row["status"],
             "all exact predecessor stage receipts")
    physical = json.loads(inputs.bind(prepared / "unique-reference-preparation.json"))
    need(physical["candidate"] == str(repository), "fixed physical custody belongs to this candidate")
    for row in physical["physical_copies"]:
        path = Path(row["destination_path"])
        raw = inputs.bind(path, row["sha256"])
        need(len(raw) == row["bytes"] and stat.S_IMODE(path.stat().st_mode) == row["mode"]
             and path.lstat().st_nlink == 1, "complete ordinary unique reference bytes before execution")
    runtime_path = repository / "tools/current_runtime/successor_admission/runtime.py"
    runtime = load(runtime_path, "unified35_run_runtime")
    profile = runtime.profile(inputs.bind)
    need(profile == preparation["actual_profile"], "one unchanged actual source/image/build profile")
    runtime.bind_actual_build(Path(profile["build_directory"]), inputs)
    inputs.bind(ROOT / "tools/current_runtime/successor_admission/run_f64.py", F64)
    inputs.bind(ROOT / "tools/current_runtime/successor_admission/run_original35_python312.py", FULL35)
    inputs.bind(ROOT / "tools/current_runtime/successor_admission/prepare_reference.py")
    inputs.bind(repository / "tools/current_runtime/successor_admission/preflight_original.py")
    inputs.bind(args.tool_build.resolve(strict=True) / "build.json", args.expected_tool_build_sha256)
    supervisor = load(repository / "tests/current_runtime_process.py", "unified35_original_supervisor", SUPERVISOR)
    output = args.output.absolute()
    need(output.resolve() == output and not output.exists(), "new complete execution output")
    output.mkdir(parents=True)
    core = [sys.executable, "-I", "-S", "-B"]
    result = dict(schema="heptatorch.unified-original35.execution.v1", status="RUNNING",
        source_sha256=profile["source_sha256"], native_sha256=profile["native_sha256"],
        build_sha256=profile["build_sha256"], prepared=str(prepared),
        unified_preparation_sha256=args.expected_unified_preparation_sha256,
        source_contract_sha256=args.expected_source_contract_sha256, stages=[],
        old_failed_run_rewritten=False, historical_numerical_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)

    def save():
        dump(output / "report.json", result)
    def step(name, command, timeout):
        command = [str(item) for item in command]
        directory = output / (name + "-execution")
        directory.mkdir()
        result["phase"] = name
        save()
        print(json.dumps(dict(stage=name, state="starting", argv=command)), flush=True)
        receipt = supervisor.execute(command, directory, timeout, cwd=repository, mirror_stderr=False)
        result["stages"].append(dict(name=name, argv=command, receipt=receipt))
        save()
        need(clean(receipt), "actual complete original supervisor stage: " + name)
        print(json.dumps(dict(stage=name, state="completed")), flush=True)
    code = 1
    try:
        save()
        step("strict-reference-custody", [
            args.torch_python.absolute(), "-I", "-B",
            ROOT / "tools/current_runtime/successor_admission/prepare_reference.py",
            "--source-repository", args.source_repository.resolve(strict=True),
            "--candidate", repository, "--oracle-lock", args.oracle_lock.absolute(),
            "--output", output / "reference-custody.json"], 1800)
        step("all-original-source-gates", core + [
            repository / "tools/current_runtime/successor_admission/preflight_original.py",
            "--output", output / "source-gates"], 3600)
        gate_path = output / "source-gates/report.json"
        gate_raw = inputs.bind(gate_path)
        gate = json.loads(gate_raw)
        need(gate["status"] == "PASS_SOURCE_ADMISSION_ONLY" and len(gate["stages"]) == 33
             and not gate["failures"], "all33 original source admission gates actually passed")
        step("F64-complete-native-and-physical", core + [
            ROOT / "tools/current_runtime/successor_admission/run_f64.py",
            "--prepared", prepared, "--source-gate", gate_path,
            "--expected-source-gate-sha256", sha(gate_raw),
            "--torch-python", args.torch_python.absolute(), "--oracle-lock", args.oracle_lock.absolute(),
            "--output", output / "F64"], 9000)
        f64_path = output / "F64/report.json"
        f64_raw = inputs.bind(f64_path)
        f64 = json.loads(f64_raw)
        need(f64["status"] == "PASS_ACTUAL_ORIGINAL_F64_VIEW_AND_COMPLETE_PHYSICAL_REPLAY"
             and f64["cases"] == 1124 and f64["native_sessions"] == 1175,
             "fresh complete mandatory F64 native execution and pure physical replay")
        step("all-original35-native-and-physical", core + [
            ROOT / "tools/current_runtime/successor_admission/run_original35_python312.py",
            "--prepared", prepared, "--source-gate", gate_path,
            "--expected-source-gate-sha256", sha(gate_raw),
            "--f64-execution-report", f64_path, "--expected-f64-execution-sha256", sha(f64_raw),
            "--tool-build", args.tool_build.resolve(strict=True),
            "--expected-tool-build-sha256", args.expected_tool_build_sha256,
            "--stack-build", args.stack_build.resolve(strict=True),
            "--torch-python", args.torch_python.absolute(), "--oracle-lock", args.oracle_lock.absolute(),
            "--output", output / "original35"], 45000)
        original_raw = inputs.bind(output / "original35/report.json")
        original = json.loads(original_raw)
        need(original["status"] == "PASS_ACTUAL_ORIGINAL35_COMPLETE_PHYSICAL_QUALIFICATION",
             "all original35 complete native and physical qualification")
        inputs.recheck()
        runtime.bind_actual_build(Path(profile["build_directory"]), inputs)
        result.update(status="PASS_ACTUAL_UNIFIED_ORIGINAL35_AND_F64",
            groups=35, cases=16365, mandatory_f64_cases=1124, mandatory_f64_sessions=1175,
            source_gate_sha256=sha(gate_raw), f64_report_sha256=sha(f64_raw),
            original35_report_sha256=sha(original_raw), all_inputs_unchanged=True)
        code = 0
    except BaseException:
        result.update(status="FAIL_ACTUAL_UNIFIED_ORIGINAL35_AND_F64", error=traceback.format_exc())
        traceback.print_exc()
    finally:
        result["inputs"] = inputs.records
        save()
        print(json.dumps({key:result.get(key) for key in ("status", "phase", "groups", "cases")}), flush=True)
    return code

if __name__ == "__main__":
    raise SystemExit(main())
