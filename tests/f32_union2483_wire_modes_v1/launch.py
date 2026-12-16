#!/usr/bin/env python3
"""Supervise full720 explicit-wire lifetimes, complete replay and the original gradient mutation control."""
import argparse
import json
import sys
import traceback

import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_admission_path = HERE / "admission.py"
_admission_raw = _admission_path.read_bytes()
assert hashlib.sha256(_admission_raw).hexdigest() == "546f9b51c28f46130ac993ecf01ea33adfe5d677b3182f97f4bdb98d6632998b"
_admission_spec = importlib.util.spec_from_file_location("union2483_f32_lifecycle_complete_admission", _admission_path)
admission = importlib.util.module_from_spec(_admission_spec)
exec(compile(_admission_raw, str(_admission_path), "exec", dont_inherit=True, optimize=0), admission.__dict__)
assert _admission_path.read_bytes() == _admission_raw

cases = admission.lifecycle.fixtures
adapter = admission.adapter


def plan(binary, candidate, reference, output, factory_mode):
    common = ["--runtime", str(binary), "--build-report", str(candidate),
              "--reference", str(reference), *adapter.mode_arguments(factory_mode)]
    return (
        ("native", "native.py", common + ["--output", str(output / "native")],
            "PASS_NATIVE_UNION2483_EXPLICIT_WIRE_MODE720_COMPLETE_LIFECYCLE", 10800),
        ("replay", "replay.py", common + ["--native", str(output / "native"),
            "--output", str(output / "replay")], "PASS_COMPLETE_UNION2483_EXPLICIT_WIRE_MODE720_PHYSICAL_REPLAY", 10800),
        ("gradient-control", "negative.py", common + ["--native", str(output / "native"),
            "--output", str(output / "gradient-control")], "PASS_CHANGED_GRADIENT_REJECTED", 2400),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("runtime", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    adapter.add_mode_arguments(parser)
    args = parser.parse_args()
    factory_mode = adapter.mode_from_values(args.deterministic_algorithms, args.fill_uninitialized_memory)
    admission.need(__debug__ and sys.flags.isolated and sys.flags.no_site
                   and sys.dont_write_bytecode, "host Python -I -S -B")
    binary = args.runtime.resolve(strict=True)
    candidate = args.build_report.resolve(strict=True)
    reference = args.reference.resolve(strict=True)
    output = args.output.absolute()
    admission.need(output == output.resolve(), "canonical fresh lifecycle qualification output")
    output.mkdir(parents=True, exist_ok=False)
    process_root = output / "processes"
    process_root.mkdir()
    gate = admission.current_binding()
    inputs = gate.Inputs()
    stages = []
    result = dict(schema="heptatorch.f32-union2483-wire-modes.supervision720.v1", status="FAIL",
        stages=stages, recipe_coverage=cases.coverage(cases.cases()),
        factory_mode=factory_mode, actual_backward_interface=adapter.INTERFACE,
        full_pytorch_rewrite_complete=False, torch_executed_by_this_driver=False)
    try:
        build = admission.bind(binary, candidate)
        result["build"] = build
        for path in admission.producer_paths():
            inputs.read(path)
        supervisor = admission.load(ROOT / "tests/current_runtime_process.py",
            "f32_lifecycle_original_supervisor",
            admission.ORIGINAL_PINS["tests/current_runtime_process.py"])
        for name, script, arguments, status, timeout in plan(binary, candidate, reference, output, factory_mode):
            execution = process_root / name
            execution.mkdir()
            argv = [sys.executable, "-I", "-S", "-B", str(HERE / script), *arguments]
            receipt = supervisor.execute(argv, execution, timeout, cwd=ROOT)
            process_identity = admission.completed(receipt, execution, inputs)
            report_path = output / name / "report.json"
            report = inputs.json(report_path)
            admission.need(report["status"] == status and report["factory_mode"] == factory_mode
                           and report["actual_backward_interface"] == adapter.INTERFACE,
                           "entire required stage status, explicit mode and actual interface: " + name)
            if name != "gradient-control":
                admission.need(report["build"] == build, "same complete2483 source, ELF and cold pair")
            stages.append(dict(name=name, script=script, status=status,
                report=gate.identity(inputs.read(report_path)), process=process_identity,
                argv=argv, process_pid=receipt["pid"], timeout_seconds=timeout))
            print(json.dumps(dict(stage=name, status=status), sort_keys=True), flush=True)
        admission.need(admission.bind(binary, candidate) == build,
                       "entire source, objects and complete cold pair unchanged after every stage")
        result.update(status="PASS_UNION2483_EXPLICIT_WIRE_MODE720_THREE_COMPLETE_STAGES",
            stages_completed=len(stages), complete_inputs=inputs.recheck(), all_inputs_unchanged=True,
            complete720_actual_lifecycle_cases_executed=True, complete_physical_reader_executed=True,
            unchanged_original_gradient_corruption_control_executed=True,
            original_resource12_executed=False, complete_private_reference_custody_still_required=True)
    except BaseException:
        result["traceback"] = traceback.format_exc()
        raise
    finally:
        with (output / "report.json").open("x") as stream:
            json.dump(result, stream, sort_keys=True, indent=2, allow_nan=False)
            stream.write("\n")
    print(json.dumps({key: result[key] for key in ("status", "stages_completed")}, sort_keys=True))


if __name__ == "__main__":
    main()
