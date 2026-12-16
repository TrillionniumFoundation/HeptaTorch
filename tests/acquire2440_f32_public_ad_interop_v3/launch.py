#!/usr/bin/env python3
"""Run all5436 same-graph trajectories, their full reader and unchanged gradient corruption control."""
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
assert hashlib.sha256(_admission_raw).hexdigest() == "789145481d3cf592dbf01d14a7b01f2ed4542dc9e64c2f907c99bace7262005b"
_admission_spec = importlib.util.spec_from_file_location("f32_public_interop_complete_admission", _admission_path)
admission = importlib.util.module_from_spec(_admission_spec)
exec(compile(_admission_raw, str(_admission_path), "exec", dont_inherit=True, optimize=0), admission.__dict__)
assert _admission_path.read_bytes() == _admission_raw

plan_module = admission.load(HERE / "plan.py", "f32_public_interop_supervised_complete_plan",
                             "5ca767024ce7484f1f8be754f8a57bfa2680e85f128151415d947c8416b92653")


def plan(binary, candidate, reference, output):
    common = ["--runtime", str(binary), "--build-report", str(candidate),
              "--reference", str(reference)]
    return (
        ("native", "native.py", common + ["--output", str(output / "native")],
            plan_module.SUCCESS, 10800),
        ("replay", "replay.py", common + ["--native", str(output / "native"),
            "--output", str(output / "replay")], plan_module.REPLAY_SUCCESS, 10800),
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
    admission.need(output == output.resolve(), "canonical fresh interop qualification output")
    output.mkdir(parents=True, exist_ok=False)
    process_root = output / "processes"
    process_root.mkdir()
    gate = admission.current_binding()
    inputs = gate.Inputs()
    stages = []
    result = dict(schema="heptatorch.f32-public-ad-v2.same-graph-supervision.v1", status="FAIL",
        stages=stages, coverage=plan_module.coverage(),
        full_pytorch_rewrite_complete=False, torch_executed_by_this_driver=False)
    try:
        build = admission.bind(binary, candidate)
        result["build"] = build
        for path in admission.producer_paths():
            inputs.read(path)
        supervisor = admission.load(ROOT / "tests/current_runtime_process.py",
            "f32_public_interop_original_supervisor",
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
                admission.need(report["build"] == build, "same complete source, ELF and cold pair")
            stages.append(dict(name=name, script=script, status=status,
                report=gate.identity(inputs.read(report_path)), process=process_identity,
                argv=argv, process_pid=receipt["pid"], timeout_seconds=timeout))
            print(json.dumps(dict(stage=name, status=status), sort_keys=True), flush=True)
        admission.need(admission.bind(binary, candidate) == build,
                       "entire source, objects and complete cold pair unchanged after every stage")
        result.update(status="PASS_F32_PUBLIC_V2_SAME_GRAPH_THREE_COMPLETE_STAGES",
            stages_completed=len(stages), complete_inputs=inputs.recheck(), all_inputs_unchanged=True,
            original906_cross_six_orders_executed=True, complete_physical_reader_executed=True,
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
