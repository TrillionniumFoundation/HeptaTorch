#!/usr/bin/env python3
"""Run the full Int32 triangle and true225 expansion populations before resource qualification."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


native = module(HERE / "native.py", "retained_complete_current_execution")
admission = native.current_admission
source_check = module(HERE / "sources.py", "retained_complete_source_preflight")
REQUIRED = ("reference-triangle", "native-triangle", "replay-triangle",
            "reference-expand", "native-expand", "replay-expand")


def plan(application, python, wheel, output):
    common = ["--runtime", str(application / "native/heptatorch"),
              "--build-report", str(application / "candidate.json")]
    reference = lambda kind: str(output / ("reference-" + kind) / "observed")
    return (
        ("reference-triangle", "collect.py", ["--kind", "triangle", "--python", str(python),
            "--wheel", str(wheel), "--output", str(output / "reference-triangle")],
            "PASS_FRESH_PRIVATE_INT32_TRIANGLE804_REFERENCE", 2400),
        ("native-triangle", "native.py", common + ["--reference", reference("triangle"),
            "--output", str(output / "native-triangle")],
            "PASS_NATIVE_TRIANGLE_ACTUAL_DIFFERENTIAL", 3600),
        ("replay-triangle", "replay.py", common + ["--native", str(output / "native-triangle"),
            "--reference", reference("triangle"), "--output", str(output / "replay-triangle")],
            "PASS_COMPLETE_TRIANGLE_RAW_REPLAY", 3600),
        ("reference-expand", "collect.py", ["--kind", "expand", "--python", str(python),
            "--wheel", str(wheel), "--output", str(output / "reference-expand")],
            "PASS_FRESH_PRIVATE_EXPAND3836_REFERENCE", 2400),
        ("native-expand", "expand_native.py", common + ["--reference", reference("expand"),
            "--output", str(output / "native-expand")],
            "PASS_COMPLETE_EXPAND3997_AND_MIXED_TRUE_VIEW_LIFECYCLES", 7200),
        ("replay-expand", "expand_replay.py", common + ["--native", str(output / "native-expand"),
            "--reference", reference("expand"), "--output", str(output / "replay-expand")],
            "PASS_COMPLETE_EXPAND3997_TRUE_VIEW_RAW_REPLAY", 7200),
    )


def dump(path, value):
    with Path(path).open("x") as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")


def main():
    admission.need(__debug__ and sys.flags.isolated and sys.flags.no_site
                   and sys.dont_write_bytecode, "host Python -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("application", "python", "wheel", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    application = args.application.resolve(strict=True)
    python, wheel = args.python.resolve(strict=True), args.wheel.resolve(strict=True)
    output = args.output.absolute()
    admission.need(output == output.resolve(), "canonical fresh execution output")
    output.mkdir(parents=True, exist_ok=False)
    (output / "processes").mkdir()
    gate = admission.current_binding()
    inputs = gate.Inputs()
    stages, attempts = [], []
    active = None
    result = dict(schema="heptatorch.int32-retained-triangle.actual-stages.v1",
        status="FAIL", stages=stages, attempts=attempts,
        actual_native_gate_processes_started=0, actual_native_gates_completed=0,
        pure_replays_completed=0, actual_reference_gates_completed=0,
        original4944_and_resource12_still_required=True,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)
    try:
        build = admission.bind(application / "native/heptatorch", application / "candidate.json")
        result["build"] = build
        for path in native.producer_paths():
            inputs.read(path)
        source = source_check.check()
        dump(output / "source-preflight.json", source)
        for path, fact in source["complete_inputs"].items():
            inputs.read(path, fact)
        supervisor = admission.load(ROOT / "tests/current_runtime_process.py",
            "retained_actual_complete_supervisor",
            admission.ORIGINAL_PINS["tests/current_runtime_process.py"])
        planned = plan(application, python, wheel, output)
        admission.need(tuple(row[0] for row in planned) == REQUIRED, "complete six-stage plan")
        for name, script, arguments, expected_status, timeout in planned:
            active = output / "processes" / name
            active.mkdir()
            argv = [sys.executable, "-I", "-S", "-B", str(HERE / script), *arguments]
            attempt = dict(name=name, argv=argv, child_started=None, completed=False)
            attempts.append(attempt)
            receipt = supervisor.execute(argv, active, timeout, cwd=ROOT)
            attempt.update(child_started=receipt["started"], pid=receipt.get("pid"),
                           exit_code=receipt.get("exit_code"))
            if name.startswith("native-") and receipt["started"]:
                result["actual_native_gate_processes_started"] += 1
            process_identity = admission.completed(receipt, active, inputs)
            report_path = output / name / "report.json"
            report = inputs.json(report_path)
            admission.need(report["status"] == expected_status, "complete child verdict: " + name)
            if name.startswith(("native-", "replay-")):
                admission.need(report["build"] == build, "same complete current source and ELF")
            if name.startswith("native-"):
                admission.need(report["native_executed"] is True, "actual selected native image executed")
                result["actual_native_gates_completed"] += 1
            elif name.startswith("replay-"):
                admission.need(report["actual_native_execution_in_this_reader"] is False
                               and report["torch_execution_in_this_reader"] is False,
                               "pure physical readback launches no native or Torch process")
                result["pure_replays_completed"] += 1
            else:
                admission.need(report["actual_torch_executed_by_complete_producer"] is True
                               and report["native_executed"] is False,
                               "complete fresh actual reference process")
                result["actual_reference_gates_completed"] += 1
            attempt["completed"] = True
            stages.append(dict(name=name, script=script, status=report["status"],
                report=gate.identity(inputs.read(report_path)), process=process_identity,
                argv=argv, process_pid=receipt["pid"], timeout_seconds=timeout))
            print(json.dumps(dict(stage=name, status=report["status"]), sort_keys=True), flush=True)
            active = None
        admission.need(admission.bind(application / "native/heptatorch",
                                      application / "candidate.json") == build,
                       "complete source/cold-pair/ELF admission unchanged after all six stages")
        admission.need(source_check.check() == source, "entire original source preflight unchanged")
        result.update(status="PASS_COMPLETE_INT32_TRIANGLE804_AND_EXPAND3997_STAGES",
            stages_completed=6, triangle_native_cases=804, expand_native_cases=3997,
            triangle_actual_reference_cases=804, expand_actual_reference_cases=3836,
            actual_native_sessions=153, mixed_lifecycle_controls=36, mixed_AD_refusals=24,
            source_preflight=gate.identity(inputs.read(output / "source-preflight.json")),
            complete_inputs=inputs.recheck(), all_inputs_unchanged=True,
            actual_native_execution_by_this_driver=False, actual_Torch_execution_by_this_driver=False,
            ordinary_populations_complete_original_resource_gate_still_required=True)
    except BaseException:
        result["traceback"] = traceback.format_exc()
        print(result["traceback"], file=sys.stderr, flush=True)
        if active is not None:
            for channel in ("stdout", "stderr"):
                path = active / ("runner." + channel)
                if path.is_file():
                    raw = path.read_bytes()
                    print(json.dumps(dict(failed_stage=active.name, channel=channel,
                        retained_bytes=len(raw), retained_sha256=admission.sha(raw),
                        final_16384_bytes=raw[-16384:].decode("utf-8", errors="replace")),
                        ensure_ascii=True), file=sys.stderr, flush=True)
        raise
    finally:
        dump(output / "report.json", result)
    print(json.dumps({key: result[key] for key in ("status", "stages_completed",
        "actual_native_gate_processes_started", "actual_native_gates_completed",
        "pure_replays_completed", "actual_reference_gates_completed", "actual_native_sessions")},
        sort_keys=True))


if __name__ == "__main__":
    main()
