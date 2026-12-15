#!/usr/bin/env python3
"""Execute all five unchanged numerical/resource gates against one fully admittedcapacity2409 image."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_path = HERE / "admission.py"
_raw = _path.read_bytes()
assert hashlib.sha256(_raw).hexdigest() == "cfea81d43124d0e0535d180e37d92d7dbe36aee0df4c4a4375f575ed18edcd21"
_spec = importlib.util.spec_from_file_location("trianglecapacity2409_actual_gate_admission", _path)
admission = importlib.util.module_from_spec(_spec)
exec(compile(_raw, str(_path), "exec", dont_inherit=True, optimize=0), admission.__dict__)
assert _path.read_bytes() == _raw


def plan(binary, candidate, reference, output):
    common = ["--runtime", str(binary), "--build-report", str(candidate)]
    return (
        ("native", "native.py", common + ["--reference", str(reference),
            "--output", str(output / "native")], "PASS_NATIVE_TRIANGLE_AUTOGRAD_ACTUAL_DIFFERENTIAL", 2400),
        ("replay", "replay.py", common + ["--native", str(output / "native"),
            "--reference", str(reference), "--output", str(output / "replay")],
            "PASS_COMPLETE_TRIANGLE_AUTOGRAD_ACTUAL_DIFFERENTIAL_READBACK", 2400),
        ("resource-native", "resources.py", ["--mode", "native"] + common +
            ["--output", str(output / "resource-native")],
            "PASS_NATIVE_TRIANGLE_AUTOGRAD_ALLOCATION_RECOVERY", 1200),
        ("resource-replay", "resources.py", ["--mode", "replay"] + common +
            ["--native", str(output / "resource-native"), "--output", str(output / "resource-replay")],
            "PASS_COMPLETE_TRIANGLE_AUTOGRAD_RESOURCE_REPLAY", 1200),
        ("gradient-control", "negative.py", common +
            ["--native", str(output / "native"), "--reference", str(reference),
             "--output", str(output / "gradient-control")],
            "PASS_CHANGED_GRADIENT_REJECTED", 900),
    )


def dump(path, value):
    with Path(path).open("x") as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")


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
    admission.need(output == output.resolve(), "canonical fresh qualification output")
    output.mkdir(parents=True, exist_ok=False)
    process_root = output / "processes"
    process_root.mkdir()
    gate = admission.current_binding()
    inputs = gate.Inputs()
    stages = []
    result = dict(schema="heptatorch.nested-triangle-autograd.actual-original-gates.v1",
        status="FAIL", stages=stages, new_native_population_introduced=False,
        whole_pytorch_contract_qualified=False, full_pytorch_rewrite_complete=False)
    try:
        build = admission.bind(binary, candidate)
        result["build"] = build
        for path in admission.producer_paths():
            inputs.read(path)
        supervisor = admission.load(ROOT / "tests/current_runtime_process.py",
            "trianglecapacity2409_original_complete_process_supervisor",
            admission.ORIGINAL_PINS["tests/current_runtime_process.py"])
        for name, script, arguments, expected_status, timeout in plan(binary, candidate, reference, output):
            execution = process_root / name
            execution.mkdir()
            argv = [sys.executable, "-I", "-S", "-B", str(HERE / script), *arguments]
            receipt = supervisor.execute(argv, execution, timeout, cwd=ROOT)
            process_identity = admission.completed(receipt, execution, inputs)
            report_path = output / name / "report.json"
            report = inputs.json(report_path)
            admission.need(report["status"] == expected_status,
                           "complete original gate status: " + name)
            if name != "gradient-control":
                admission.need(report["build"] == build, "same entire source and native image")
            stages.append(dict(name=name, script=script, status=report["status"],
                report=gate.identity(inputs.read(report_path)), process=process_identity,
                argv=argv, process_pid=receipt["pid"], timeout_seconds=timeout))
            print(json.dumps(dict(stage=name, status=report["status"]), sort_keys=True), flush=True)
        admission.need(admission.bind(binary, candidate) == build,
                       "entire source, objects, original processes and cold pair unchanged after all gates")
        result.update(status="PASS_ALL_FIVE_ORIGINAL_TRIANGLE_AUTOGRAD_GATES_ON_CAPACITY2409", stages_completed=len(stages),
            original_906_numerical_and_full_owner_reader_executed=True,
            original_12_allocation_sessions_and_full_reader_executed=True,
            original_changed_gradient_negative_reader_executed=True,
            complete_inputs=inputs.recheck(), all_inputs_unchanged=True,
            native_executed_by_original_gates=True, torch_executed_by_this_driver=False,
            complete_private_reference_custody_still_required=True,
            all_receiving_parent_numerical_regressions_completed=False)
    except BaseException:
        result["traceback"] = traceback.format_exc()
        raise
    finally:
        dump(output / "report.json", result)
    print(json.dumps({key: result[key] for key in ("status", "stages_completed")}, sort_keys=True))


if __name__ == "__main__":
    main()
