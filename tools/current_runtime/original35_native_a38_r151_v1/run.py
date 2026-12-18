#!/usr/bin/env python3
"""Execute every original F64 view and focused35 gate on one admitted native image."""
import argparse
import json
from pathlib import Path
import sys
import time
import traceback

sys.path.insert(0, str(Path(__file__).resolve().parent))
import contract as C


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    args = parser.parse_args()
    config_path = args.config.resolve(strict=True)
    config_raw = C.read(config_path)
    config = json.loads(config_raw)
    candidate, build, scope = C.check_inputs(config)
    cases, groups = scope["cases"], scope["groups"]
    output = Path(config["output"]).resolve()
    C.need(all(output != path and not output.is_relative_to(path)
               for path in (candidate, build, Path(config["tool_build"]))), "independent fresh native output")
    output.mkdir(parents=True, exist_ok=False)
    result = dict(schema="heptatorch.original35-a38-native-execution-result.v1", status="RUNNING",
        source_sha256=C.SOURCE[1], native_sha256=C.NATIVE[1], functions=3397, units=29,
        required_suites=groups, required_cases=cases, required_cases_total=16365,
        required_f64_cases=1124, required_f64_sessions=1175,
        config=C.identity(config_raw), candidate=str(candidate), build=str(build),
        source33_report=config["source33_report_pin"],
        source33_execution_report=config["source33_execution_report_pin"], processes=[],
        native_and_reference_stage_requested=False, original35_qualified=False,
        full_pytorch_rewrite_complete=False, default_runtime_promoted=False)
    started = time.monotonic()
    C.save(output / "report.json", result)
    supervisor = C.module(config["supervisor"], "original35_complete_original_supervisor")

    def phase(name, command, timeout):
        directory = output / "processes" / name
        directory.mkdir(parents=True, exist_ok=False)
        record = supervisor.execute(command, directory, timeout, cwd=candidate)
        result["processes"].append(dict(name=name, directory=str(directory), **record))
        C.save(output / "report.json", result)
        C.need(record["started"] is True and record["exit_code"] == 0
               and record["stdout_EOF"] is True and record["stderr_EOF"] is True
               and not record.get("timed_out", False) and record["forced_cleanup"] is False
               and record["cleanup_errors"] == [] and record["running_descendants_after_cleanup"] == [],
               "complete original process terminal: " + name)
        for stream in ("stdout", "stderr"):
            C.pinned(directory / ("runner." + stream), dict(bytes=record[stream + "_bytes"],
                                                           sha256=record[stream + "_sha256"]))

    try:
        prefix = [config["python"], "-I", "-S", "-B"]
        phase("generator-source-and-tools", prefix + [str(C.HERE / "generator.py"),
              "--config", str(config_path), "--output", str(output / "generator-source")],
              config["timeouts"]["generator_source"])
        raw = C.read(output / "generator-source/report.json")
        C.need(json.loads(raw)["status"] == "PASS_COMPLETE_GENERATOR_SOURCE_AND_TOOL_READBACK",
               "actual complete generated Generator package and tool readback")
        result["generator_source"] = C.identity(raw)
        result["native_and_reference_stage_requested"] = True
        C.save(output / "report.json", result)
        f64 = output / "f64-view"
        phase("f64-view-native", prefix + [str(candidate / "tests/f64_view/run.py"),
              "--build-directory", str(build), "--expected-build-sha256", config["build_sha256"],
              "--torch-python", config["torch_python"], "--output", str(f64)], config["timeouts"]["f64_native"])
        raw = C.read(f64 / "report.json")
        view = json.loads(raw)
        C.need(view["status"] == "PASS_NATIVE_F64_VIEW" and view["failures"] == []
               and view["cases"] == 1124 and view["native_sessions"] == 1175
               and len(view["results"]) == 1175 and view["source_sha256"] == C.SOURCE[1]
               and view["native_sha256"] == C.NATIVE[1] and view["strict_reference_qualified"] is True
               and view["all_inputs_unchanged"] is True, "complete mandatory same-image F64 view execution")
        result["f64_native_report"] = C.identity(raw)
        phase("f64-view-physical", prefix + [str(candidate / "tests/f64_view/qualify.py"),
              "--build-directory", str(build), "--expected-build-sha256", config["build_sha256"],
              "--directory", str(f64), "--output", str(output / "f64-view-physical.json")],
              config["timeouts"]["f64_physical"])
        raw = C.read(output / "f64-view-physical.json")
        physical = json.loads(raw)
        C.need(physical["status"] == "PASS_PHYSICAL_F64_VIEW" and physical["cases"] == 1124
               and physical["native_sessions"] == 1175, "all original physical F64 view readers")
        result["f64_physical_report"] = C.identity(raw)
        phase("original35-native", prefix + [str(candidate / "tests/qualify_current_runtime.py"),
              "--build-directory", str(build), "--output", str(output / "original35"),
              "--torch-python", config["torch_python"], "--tool-build", config["tool_build"],
              "--stack-build", config["stack_build"], "--f64-view-directory", str(f64)],
              config["timeouts"]["original35"])
        raw = C.read(output / "original35/qualification.json")
        report = json.loads(raw)
        C.need(report["status"] == "PASS_CURRENT_RUNTIME_FOCUSED" and report["failures"] == []
               and report["source_sha256"] == C.SOURCE[1] and report["native_sha256"] == C.NATIVE[1]
               and report["required_suites"] == groups and report["required_cases"] == cases
               and report["required_cases_total"] == report["executed_cases_total"] == 16365
               and report["all_suites_executed"] is True and report["all_inputs_unchanged"] is True
               and report["input_recheck_errors"] == [], "actual original35 full execution and complete readers")
        C.need([row["name"] for row in report["suites"]] == groups
               and all(row["status"] == "PASS" and row["qualified"] is True
                       and row["cases"] == cases[row["name"]] for row in report["suites"]),
               "every ordered original suite with its original denominator")
        C.check_inputs(config)
        C.need(C.read(config_path) == config_raw, "execution configuration unchanged")
        result.update(status="PASS_ORIGINAL35_AND_F64_VIEW_ON_ACTUAL_A38", original35_qualified=True,
                      original35_report=C.identity(raw), all_bound_inputs_unchanged=True)
    except BaseException:
        result.update(status="FAIL_PRESERVED", error=traceback.format_exc())
    finally:
        result["elapsed_seconds"] = time.monotonic() - started
        C.save(output / "report.json", result)
    print(json.dumps({key: result[key] for key in ("status", "error", "elapsed_seconds", "original35_qualified")
                      if key in result}), flush=True)
    return 0 if result["status"] == "PASS_ORIGINAL35_AND_F64_VIEW_ON_ACTUAL_A38" else 1


if __name__ == "__main__":
    raise SystemExit(main())
