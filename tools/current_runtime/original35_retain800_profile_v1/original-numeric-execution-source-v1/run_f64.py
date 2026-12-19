#!/usr/bin/env python3
"""Execute the complete original F64 view matrix and unchanged physical reader."""
import argparse
import fcntl
import hashlib
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
PROFILE = "6f29b2e1b1764748808d56d115bdda10782aff5040343f006468ae23f8d1cc55"
SUPERVISOR = "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("actual original F64 execution: " + message)


def load(path, raw, role):
    module = types.ModuleType(role)
    module.__file__ = str(path)
    sys.modules[role] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepared", type=Path, required=True)
    parser.add_argument("--source-gate", type=Path, required=True)
    parser.add_argument("--expected-source-gate-sha256", required=True)
    parser.add_argument("--torch-python", type=Path, required=True)
    parser.add_argument("--oracle-lock", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated -I -S -B coordinator")
    raw = (HERE / "profile.py").read_bytes()
    need(sha(raw) == PROFILE, "unchanged public physical input reader")
    common = load(HERE / "profile.py", raw, "successor_F64_actual_inputs")
    inputs = common.Inputs()
    inputs.bind(HERE / "profile.py", PROFILE)
    inputs.bind(Path(__file__).resolve())
    prepared = args.prepared.resolve(strict=True)
    repository = prepared / "candidate"
    runtime_path = repository / "tools/current_runtime/successor_admission/runtime.py"
    runtime = load(runtime_path, inputs.bind(runtime_path), "successor_F64_actual_source_runtime")
    profile = runtime.profile(inputs.bind)
    build = Path(profile["build_directory"])
    runtime.bind_actual_build(build, inputs)
    gate = json.loads(inputs.bind(args.source_gate.resolve(strict=True), args.expected_source_gate_sha256))
    need(gate["status"] == "PASS_SOURCE_ADMISSION_ONLY" and len(gate["stages"]) == 33
         and not gate["failures"] and gate["source_sha256"] == profile["source_sha256"]
         and gate["native_sha256"] == profile["native_sha256"]
         and gate["original_group_count"] == 35 and gate["original_case_count"] == 16365
         and gate["mandatory_f64_cases"] == 1124 and gate["mandatory_f64_sessions"] == 1175,
         "complete original source gates on this actual image")
    supervisor_path = repository / "tests/current_runtime_process.py"
    supervisor = load(supervisor_path, inputs.bind(supervisor_path, SUPERVISOR),
                      "successor_F64_original_process_supervisor")
    output = args.output.absolute()
    need(output.resolve() == output and not output.exists(), "new physical F64 execution directory")
    output.mkdir(parents=True)
    core = [sys.executable, "-I", "-S", "-B"]
    native = output / "native"
    stages = []

    def stage(name, command, timeout):
        directory = output / name
        directory.mkdir()
        print(json.dumps(dict(stage=name, state="starting", argv=command)), flush=True)
        receipt = supervisor.execute(command, directory, timeout, cwd=repository, mirror_stderr=False)
        receipt_path = directory / "process.json"
        with receipt_path.open("x") as stream:
            stream.write(json.dumps(receipt, indent=2, sort_keys=True, allow_nan=False) + "\n")
        stages.append(dict(name=name, argv=command, process_directory=str(directory),
                           process_sha256=sha(inputs.bind(receipt_path)), receipt=receipt))
        need(receipt["started"] and receipt["exit_code"] == 0
             and receipt["stdout_EOF"] and receipt["stderr_EOF"] and receipt["stderr_bytes"] == 0
             and not receipt.get("timed_out") and not receipt.get("forced_cleanup")
             and not receipt.get("cleanup_errors") and not receipt.get("running_descendants_after_cleanup"),
             "complete unchanged-supervisor stage: " + name)
        print(json.dumps(dict(stage=name, state="completed", exit_code=receipt["exit_code"])), flush=True)

    try:
        with args.oracle_lock.open("a+b") as lock:
            print(json.dumps(dict(stage="waiting-for-shared-oracle-lock")), flush=True)
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
            stage("strict-two-control-reference", core + [
                str(repository / "tests/f64_half_controls/run.py"),
                "--torch-python", str(args.torch_python.absolute()),
                "--output", str(output / "strict-two-controls")], 600)
            stage("native-process", core + [
                str(repository / "tests/f64_view/run.py"), "--build-directory", str(build),
                "--expected-build-sha256", profile["build_sha256"],
                "--torch-python", str(args.torch_python.absolute()), "--output", str(native)], 3600)
        stage("physical-readback", core + [
            str(repository / "tests/f64_view/qualify.py"), "--build-directory", str(build),
            "--expected-build-sha256", profile["build_sha256"], "--directory", str(native),
            "--output", str(native / "physical-qualification.json")], 3600)
        actual = json.loads(inputs.bind(native / "report.json"))
        physical = json.loads(inputs.bind(native / "physical-qualification.json"))
        need(actual["status"] == "PASS_NATIVE_F64_VIEW" and actual["cases"] == 1124
             and actual["native_sessions"] == 1175 and not actual["failures"]
             and actual["source_sha256"] == profile["source_sha256"]
             and actual["native_sha256"] == profile["native_sha256"]
             and actual["actual_build_sha256"] == profile["build_sha256"],
             "all actual original F64 numerical cases and process identities")
        need(physical["status"] == "PASS_PHYSICAL_F64_VIEW" and physical["cases"] == 1124
             and physical["native_sessions"] == 1175 and physical["complete_raw_physical_replay"] is True
             and physical["source_sha256"] == profile["source_sha256"]
             and physical["native_sha256"] == profile["native_sha256"]
             and physical["actual_build_sha256"] == profile["build_sha256"],
             "complete unchanged original physical replay on the same actual image")
        inputs.recheck()
        result = dict(status="PASS_ACTUAL_ORIGINAL_F64_VIEW_AND_COMPLETE_PHYSICAL_REPLAY",
                      cases=1124, native_sessions=1175)
    except BaseException:
        import traceback
        result = dict(status="FAIL_ACTUAL_ORIGINAL_F64_VIEW_CHAIN", error=traceback.format_exc())
        raise
    finally:
        result.update(schema="heptatorch.successor.original-F64-execution.v1",
                      source_sha256=profile["source_sha256"], native_sha256=profile["native_sha256"],
                      build_sha256=profile["build_sha256"], source_gate_sha256=args.expected_source_gate_sha256,
                      native_directory=str(native), stages=stages, inputs=inputs.records,
                      historical_numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
        with (output / "report.json").open("x") as stream:
            stream.write(json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n")
        print(json.dumps(dict(status=result["status"], stages=len(stages))), flush=True)


if __name__ == "__main__":
    main()
