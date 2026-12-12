#!/usr/bin/env python3
"""Execute all original source gates, F64 views and all 35 physical suites.

The source and two-cold admission is specific to 1434. All numerical stages use
the unchanged preceding coordinators, process supervisor, groups and budgets.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types

SOURCE = "277323709c31f9ae4c863d290da9820541b7dcd7f604baae357dc8c2dcc5b8b7"
IMAGE = "69c5f7e735139a2eaef0c27834c37f565bd31b8e555b4bc095b5ad757cdafad7"
PROFILE = "6f29b2e1b1764748808d56d115bdda10782aff5040343f006468ae23f8d1cc55"
SUPERVISOR = "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
F64 = "36ac8b582f9f361060e2506c15fa643538b37de70d2722625a9b7da8612dc4c5"
FULL35 = "f72814fa7887521bcf0567d14cd2c0a862a6f38e11bc63766206720088956bb1"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(ok, message):
    if not ok:
        raise ValueError("actual 1434 original35: " + message)


def load(path, raw, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def clean(receipt):
    return (receipt.get("started") is True and receipt.get("exit_code") == 0
        and receipt.get("stdout_EOF") is True and receipt.get("stderr_EOF") is True
        and receipt.get("stderr_bytes") == 0 and not receipt.get("timed_out")
        and not receipt.get("forced_cleanup") and not receipt.get("cleanup_errors")
        and not receipt.get("running_descendants_after_cleanup") and not receipt.get("execution_error"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("prepared", "source-repository", "torch-python", "oracle-lock", "tool-build", "stack-build", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    for name in ("preparation", "tool-build"):
        parser.add_argument("--expected-" + name + "-sha256", required=True)
    args = parser.parse_args()
    need(sys.version_info[:2] == (3, 12) and sys.implementation.name == "cpython" and sys.flags.isolated
         and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and __debug__,
         "isolated CPython 3.12 -I -S -B with all original assertions enabled")
    root = args.source_repository.resolve(strict=True)
    prepared = args.prepared.resolve(strict=True)
    repository = prepared / "candidate"
    old_helpers = root / "tools/current_runtime/successor_admission"
    path = old_helpers / "profile.py"
    raw = path.read_bytes()
    need(sha(raw) == PROFILE, "unchanged preceding physical input reader")
    common = load(path, raw, "rankn_original35_physical_inputs")
    inputs = common.Inputs()
    inputs.bind(path, PROFILE)
    inputs.bind(Path(__file__).resolve())
    adapter_path = Path(__file__).resolve().with_name("verify.py")
    adapter = load(adapter_path, inputs.bind(adapter_path), "rankn1434_execution_adapter_derivation")
    adapter_proof = adapter.verify(inputs.bind)
    preparation = json.loads(inputs.bind(prepared / "rankn-preparation.json", args.expected_preparation_sha256))
    need(preparation["status"] == "PASS_PREPARED_1434_ORIGINAL206_SOURCE_ONLY"
         and preparation["source_sha256"] == SOURCE and preparation["native_sha256"] == IMAGE
         and preparation["original_files"] == 206 and preparation["all206_whole_file_inverses_verified"] is True
         and preparation["fixed_reference_unique_files"] == 12570
         and (preparation["original35_groups"], preparation["original35_cases"], preparation["mandatory_F64_cases"],
              preparation["mandatory_F64_sessions"], preparation["resource_groups"], preparation["original76_cases"])
             == (35, 16365, 1124, 1175, 7, 76)
         and preparation["actual_two_cold_original_build_predicates_replayed"] is True
         and preparation["numerical_qualification_granted"] is False,
         "complete specific source admission retains every original denominator")
    for spelling, row in preparation["inputs"].items():
        need(len(inputs.bind(Path(spelling), row["sha256"])) == row["bytes"], "complete preparation physical inputs")
    runtime_path = repository / "tools/current_runtime/successor_admission/runtime.py"
    runtime = load(runtime_path, inputs.bind(runtime_path), "rankn_original35_actual_runtime")
    profile = runtime.profile(inputs.bind)
    need(profile == preparation["actual_profile"] and profile["functions"] == 1434 and profile["units"] == 27,
         "one unchanged actual source/build profile")
    runtime.bind_actual_build(Path(profile["build_directory"]), inputs)
    supervisor_path = repository / "tests/current_runtime_process.py"
    supervisor = load(supervisor_path, inputs.bind(supervisor_path, SUPERVISOR), "rankn_original35_unchanged_supervisor")
    inputs.bind(old_helpers / "run_f64.py", F64)
    inputs.bind(old_helpers / "run_original35_python312.py", FULL35)
    inputs.bind(old_helpers / "prepare_reference.py")
    inputs.bind(args.tool_build.resolve(strict=True) / "build.json", args.expected_tool_build_sha256)
    out = args.output.absolute()
    need(out.resolve() == out and not out.exists(), "fresh execution output")
    out.mkdir(parents=True)
    result = dict(schema="heptatorch.rankn-original35.actual-execution.v1", status="RUNNING", source_sha256=SOURCE,
        native_sha256=IMAGE, build_sha256=profile["build_sha256"], prepared=str(prepared),
        preparation_sha256=args.expected_preparation_sha256, stages=[], original_groups=35, original_cases=16365,
        mandatory_F64_cases=1124, mandatory_F64_sessions=1175, original_resource_groups=7, original76_cases=76,
        original_numerical_coordinators_unchanged=True, original_stage_budgets_unchanged=True,
        exact_adapter_derivation=adapter_proof,
        historical_numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)

    def save():
        (out / "report.json").write_text(json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n")

    def stage(name, command, budget):
        command = [str(x) for x in command]
        directory = out / (name + "-execution")
        directory.mkdir()
        result["phase"] = name
        save()
        print(json.dumps(dict(stage=name, state="starting", budget_seconds=budget)), flush=True)
        receipt = supervisor.execute(command, directory, budget, cwd=repository, mirror_stderr=False)
        (directory / "process.json").write_text(json.dumps(receipt, sort_keys=True, indent=2) + "\n")
        result["stages"].append(dict(name=name, argv=command, budget_seconds=budget, receipt=receipt))
        save()
        need(clean(receipt), "actual unchanged-supervisor stage: " + name)
        print(json.dumps(dict(stage=name, state="completed")), flush=True)

    core = [sys.executable, "-I", "-S", "-B"]
    code = 1
    try:
        save()
        stage("strict-reference-custody", [args.torch_python.absolute(), "-I", "-B", old_helpers / "prepare_reference.py",
            "--source-repository", root, "--candidate", repository, "--oracle-lock", args.oracle_lock.absolute(),
            "--output", out / "reference-custody.json"], 1800)
        stage("all-original-source-gates", core + [repository / "tools/current_runtime/successor_admission/preflight_original.py",
            "--output", out / "source-gates"], 3600)
        gate_path = out / "source-gates/report.json"
        gate_raw = inputs.bind(gate_path)
        gate = json.loads(gate_raw)
        need(gate["status"] == "PASS_SOURCE_ADMISSION_ONLY" and len(gate["stages"]) == 33 and not gate["failures"],
             "all 33 original source gates actually pass")
        stage("F64-complete-native-and-physical", core + [old_helpers / "run_f64.py", "--prepared", prepared,
            "--source-gate", gate_path, "--expected-source-gate-sha256", sha(gate_raw),
            "--torch-python", args.torch_python.absolute(), "--oracle-lock", args.oracle_lock.absolute(), "--output", out / "F64"], 9000)
        f64_path = out / "F64/report.json"
        f64_raw = inputs.bind(f64_path)
        f64 = json.loads(f64_raw)
        need(f64["status"] == "PASS_ACTUAL_ORIGINAL_F64_VIEW_AND_COMPLETE_PHYSICAL_REPLAY"
             and f64["cases"] == 1124 and f64["native_sessions"] == 1175, "all fresh mandatory F64 cases and sessions")
        stage("all-original35-native-and-physical", core + [old_helpers / "run_original35_python312.py", "--prepared", prepared,
            "--source-gate", gate_path, "--expected-source-gate-sha256", sha(gate_raw), "--f64-execution-report", f64_path,
            "--expected-f64-execution-sha256", sha(f64_raw), "--tool-build", args.tool_build.resolve(strict=True),
            "--expected-tool-build-sha256", args.expected_tool_build_sha256, "--stack-build", args.stack_build.resolve(strict=True),
            "--torch-python", args.torch_python.absolute(), "--oracle-lock", args.oracle_lock.absolute(), "--output", out / "original35"], 45000)
        full_raw = inputs.bind(out / "original35/report.json")
        full = json.loads(full_raw)
        need(full["status"] == "PASS_ACTUAL_ORIGINAL35_COMPLETE_PHYSICAL_QUALIFICATION", "all 35 original groups and full physical readback")
        runtime.bind_actual_build(Path(profile["build_directory"]), inputs)
        need(adapter.verify(inputs.bind) == adapter_proof, "all adapter source bytes unchanged after actual original35 execution")
        inputs.recheck()
        result.update(status="PASS_ACTUAL_1434_ORIGINAL35_AND_F64", groups=35, cases=16365,
            source_gate_sha256=sha(gate_raw), f64_report_sha256=sha(f64_raw), original35_report_sha256=sha(full_raw), all_inputs_unchanged=True)
        code = 0
    except BaseException:
        result.update(status="FAIL_ACTUAL_1434_ORIGINAL35_AND_F64", error=traceback.format_exc())
        traceback.print_exc()
    finally:
        result["inputs"] = inputs.records
        save()
        print(json.dumps({k:result.get(k) for k in ("status", "phase", "groups", "cases")}), flush=True)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
