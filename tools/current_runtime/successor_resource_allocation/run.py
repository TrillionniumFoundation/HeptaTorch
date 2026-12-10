#!/usr/bin/env python3
"""Run every original resource recipe, then the unchanged outer reader and raw domain proof."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PROFILE = "6f29b2e1b1764748808d56d115bdda10782aff5040343f006468ae23f8d1cc55"
SUPERVISOR = "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("resource7 execution: " + message)


def load(path, name, raw):
    value = types.ModuleType(name)
    value.__file__ = str(path)
    sys.modules[name] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def clean(receipt):
    return (receipt["started"] and receipt["exit_code"] == 0
            and receipt["stdout_EOF"] and receipt["stderr_EOF"] and receipt["stderr_bytes"] == 0
            and not receipt.get("forced_cleanup") and not receipt.get("timed_out")
            and not receipt.get("execution_error") and not receipt.get("cleanup_errors")
            and not receipt.get("running_descendants_after_cleanup"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepared", type=Path, required=True)
    parser.add_argument("--expected-preparation-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and __debug__ and not sys.flags.optimize
         and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12),
         "isolated CPython3.12 -I -S -B coordinator")
    common_path = ROOT / "tools/current_runtime/successor_admission/profile.py"
    raw = common_path.read_bytes()
    need(sha(raw) == PROFILE, "unchanged complete physical input reader")
    common = load(common_path, "resource7_run_inputs", raw)
    inputs = common.Inputs()
    inputs.bind(Path(__file__).resolve())
    contract = json.loads(inputs.bind(HERE / "source-contract.json"))
    for name, digest in contract["inputs"].items():
        inputs.bind(HERE / name, digest)
    prepared = args.prepared.resolve(strict=True)
    prep = json.loads(inputs.bind(prepared / "resource-preparation.json", args.expected_preparation_sha256))
    need(prep["status"] == "PREPARED_ALL206_INVERSES_AND_ACTUAL_MARKER_SPECIALIZATION_ONLY"
         and prep["all206_complete_source_inverses_verified"] is True
         and prep["allocation_thresholds_numeric_expected_values_and_owner_equations_changed"] is False,
         "complete declared source preparation, without inherited execution credit")
    repository = prepared / "candidate"
    runtime_path = repository / "tools/current_runtime/successor_admission/runtime.py"
    runtime = load(runtime_path, "resource7_run_runtime", inputs.bind(runtime_path))
    profile = runtime.profile(inputs.bind)
    runtime.bind_actual_build(Path(profile["build_directory"]), inputs)
    qualifier = repository / "tests/current_runtime_resources/qualify.py"
    runtime.restore_observer("tests/current_runtime_resources/qualify.py", inputs.bind(qualifier), inputs.bind)
    supervisor_path = repository / "tests/current_runtime_process.py"
    supervisor = load(supervisor_path, "resource7_original_supervisor", inputs.bind(supervisor_path, SUPERVISOR))
    output = args.output.absolute()
    need(output.resolve() == output and not output.exists(), "new physical execution directory")
    output.mkdir(parents=True)
    result = dict(schema="heptatorch.successor.resource7-execution.v1", status="RUNNING",
        source_sha256=profile["source_sha256"], native_sha256=profile["native_sha256"],
        actual_build_sha256=profile["build_sha256"], source_preparation_sha256=args.expected_preparation_sha256,
        stages=[], required_cases=7, original_thresholds_and_assertions_unchanged=True,
        original_per_worker_900_second_deadlines_unchanged=True,
        native_hia_or_elf_changed=False, historical_PASS_transferred=False, full_pytorch_rewrite_complete=False)

    def save():
        (output / "report.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")

    def stage(name, command, timeout):
        directory = output / name
        directory.mkdir()
        print(json.dumps(dict(stage=name, argv=command, state="starting")), flush=True)
        receipt = supervisor.execute(command, directory, timeout, cwd=repository, mirror_stderr=False)
        (directory / "process.json").write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n")
        result["stages"].append(dict(name=name, argv=command, receipt=receipt))
        save()
        need(clean(receipt), "complete original supervisor success and EOF: " + name)
        print(json.dumps(dict(stage=name, state="completed")), flush=True)

    code = 1
    try:
        save()
        core = [sys.executable, "-I", "-S", "-B"]
        native = output / "native"
        stage("actual-original-seven", core + [str(qualifier), "--repository", str(repository),
            "--build-directory", profile["build_directory"], "--expected-build-sha256", profile["build_sha256"],
            "--output", str(native), "--suite", "all"], 3600)
        native_raw = inputs.bind(native / "report.json")
        actual = json.loads(native_raw)
        need(actual["status"] == "PASS_CURRENT_RESOURCE7" and actual["cases"] == 7
             and actual["native_executed"] is True and actual["failures"] == [],
             "all seven original recipes really passed on the actual native image")
        result["native_report_sha256"] = sha(native_raw)
        stage("pure-outer-and-domain-readback", core + [str(HERE / "read_record.py"),
            "--prepared", str(prepared), "--directory", str(native),
            "--expected-report-sha256", sha(native_raw),
            "--expected-preparation-sha256", args.expected_preparation_sha256,
            "--output", str(output / "readback")], 1800)
        read_raw = inputs.bind(output / "readback/report.json")
        readback = json.loads(read_raw)
        need(readback["status"] == "PASS_ORIGINAL7_OUTER_AND_COMPLETE_MARKER_DOMAIN_READBACK"
             and readback["original_resource_census"]["cases"] == 7
             and readback["complete_marker_owner_bytes_consumed"] is True
             and readback["native_executed"] is False and readback["Torch_executed"] is False,
             "the original outer predicates and raw observed domains passed separately")
        result.update(status="PASS_ACTUAL_ORIGINAL7_AND_CONDITIONAL_SOURCE_DOMAIN_READBACK",
            cases=7, native_frames=actual["frames"], native_checks=actual["checks"],
            pure_readback_sha256=sha(read_raw), original_outer_census=readback["original_resource_census"],
            marker_domain_checks=readback["marker_domain_checks"], marker_owner_files=readback["marker_owner_files"])
        runtime.bind_actual_build(Path(profile["build_directory"]), inputs)
        inputs.recheck()
        code = 0
    except BaseException:
        result.update(status="FAIL", error=traceback.format_exc())
        traceback.print_exc()
    finally:
        result["inputs"] = inputs.records
        save()
    print(json.dumps({key:result.get(key) for key in ("status", "cases", "native_frames", "native_checks")}), flush=True)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
