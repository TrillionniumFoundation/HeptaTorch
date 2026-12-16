#!/usr/bin/env python3
"""Run all720 actual lifecycle cases, complete physical replay and the unchanged gradient corruption control."""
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
assert hashlib.sha256(_admission_raw).hexdigest() == "ea508d28b2efb1dca094d0665c303896c568a1715651afc5236c94d691d4bded"
_admission_spec = importlib.util.spec_from_file_location("f32_lifecycle_complete_admission", _admission_path)
admission = importlib.util.module_from_spec(_admission_spec)
exec(compile(_admission_raw, str(_admission_path), "exec", dont_inherit=True, optimize=0), admission.__dict__)
assert _admission_path.read_bytes() == _admission_raw

cases = admission.load(HERE / "cases.py", "f32_lifecycle_supervised_complete_plan",
                       "49d8e8a8abd6017f6fa0c3c94158948187f185e74c063d0eed389bab4d9b7242")


def plan(binary, candidate, reference, output):
    common = ["--runtime", str(binary), "--build-report", str(candidate),
              "--reference", str(reference)]
    return (
        ("native", "native.py", common + ["--output", str(output / "native")],
            "PASS_NATIVE_F32_V2_COMPLETE_LIFECYCLE720_EXPLICIT_OWNERSHIP_V4", 10800),
        ("replay", "replay.py", common + ["--native", str(output / "native"),
            "--output", str(output / "replay")], "PASS_COMPLETE_F32_V2_LIFECYCLE720_PHYSICAL_READBACK_EXPLICIT_OWNERSHIP_V4", 10800),
        ("gradient-control", "negative.py", common + ["--native", str(output / "native"),
            "--output", str(output / "gradient-control")], "PASS_CHANGED_GRADIENT_REJECTED", 2400),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("runtime", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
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
    result = dict(schema="heptatorch.f32-public-ad-v2.lifecycle720-supervision.v1", status="FAIL",
        stages=stages, coverage=cases.coverage(cases.cases()),
        full_pytorch_rewrite_complete=False, torch_executed_by_this_driver=False)
    try:
        build = admission.bind(binary, candidate)
        result["build"] = build
        for path in admission.producer_paths():
            inputs.read(path)
        supervisor = admission.load(ROOT / "tests/current_runtime_process.py",
            "f32_lifecycle_original_supervisor",
            admission.ORIGINAL_PINS["tests/current_runtime_process.py"])
        for name, script, arguments, status, timeout in plan(binary, candidate, reference, output):
            execution = process_root / name
            execution.mkdir()
            argv = [sys.executable, "-I", "-S", "-B", str(HERE / script), *arguments]
            receipt = supervisor.execute(argv, execution, timeout, cwd=ROOT)
            process_identity = admission.completed(receipt, execution, inputs)
            report_path = output / name / "report.json"
            report = inputs.json(report_path)
            admission.need(report["status"] == status, "entire required stage status: " + name)
            if name != "gradient-control":
                admission.need(report["build"] == build, "same complete acquire2440 source, ELF and cold pair")
            stages.append(dict(name=name, script=script, status=status,
                report=gate.identity(inputs.read(report_path)), process=process_identity,
                argv=argv, process_pid=receipt["pid"], timeout_seconds=timeout))
            print(json.dumps(dict(stage=name, status=status), sort_keys=True), flush=True)
        admission.need(admission.bind(binary, candidate) == build,
                       "entire source, objects and complete cold pair unchanged after every stage")
        result.update(status="PASS_F32_V2_LIFECYCLE720_THREE_COMPLETE_STAGES_EXPLICIT_OWNERSHIP_V4",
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
