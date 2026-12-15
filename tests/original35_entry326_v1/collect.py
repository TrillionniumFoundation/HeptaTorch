#!/usr/bin/env python3
"""Capture the complete original shared references needed by the two entry suites.

All original reference producers and numerical predicates remain unchanged.
The six earlier arithmetic readers keep their complete original eleven-check
and process contracts. The view custody reader explicitly admits this actual
collector's parent role through a whole-source inverse; sqrt and semantic
retain their original runner roles. All three preserve strict raw-wheel capsules. The workflow independently verifies the complete private installation
before and after this collection. No native image is launched by this driver.
"""
import argparse
import hashlib
import importlib
import importlib.util
import json
from pathlib import Path
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PINS = {
    "tests/pinned_reference_custody.py": "fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e",
    "tests/public_f64_sqrt_controls/run.py": "12562cb164c873a938f4e8fd3c4e5112f342a9c7b1d270939c4c909b8744b3ae",
    "tools/current_runtime/canonical927_integration/semantic_reference_runner.py": "2051e7480b6d16701a4bb0638c223e4bb360599d4c0cd0c60ca3140e0068b90b",
    "tests/f64_view/evidence.py": "01dfce8c8b580241fb84ab2df62fa0d69343990ac4e93bde4dd29d5dd3104415",
    "tests/f64_view/reference.py": "e956be929dba86755cd386fec67ec6456df06507079211630386fe7a237c53a7",
    "tests/numeric_predicates/run.py": "e9fe4a7361cef25aca14c24ecd17c5413f058e5ccb3c35190d66b0be3b479991",
    "tests/half_mul/reference.py": "33fb836f2a1b556a3a4575f0f99d2e416b2c2ed1fdc525e9b7468001c766765b",
    "tests/half_neg/reference.py": "b6f7ee4cd1ec107800abb650ce0aabbd63fd7edbbbb642a2290c5ae4d178a2bf",
    "tests/half_addsub/reference.py": "32e026c2447610afd1f5128d827c02f8f47ae85c3bad596c9f8969224bddfdf9",
    "tests/half_div/reference.py": "d662b6146d7e4b5191a1130d3c567ec4ade0114ec2655f72864564e2f7e4eb66",
    "tests/wide_neg/reference.py": "b40d811d0d3a030f45a8d086b6cf7df1e549cb1be778a6f7ea430346ec342ba3",
    "tests/public_f64_arithmetic/reference.py": "6d7972a92978f6319cb69a4ba08ad3edfa4a8ee8bfcba0143b0773728e2a1664"
}
POPULATIONS = (
    ("half_mul", 312, "OBSERVED_HALF_MUL", 300),
    ("half_neg", 371, "OBSERVED_HALF_NEG", 300),
    ("half_addsub", 1006, "OBSERVED_HALF_ADDSUB", 300),
    ("half_div", 1196, "OBSERVED_HALF_DIV", 300),
    ("wide_neg", 405, "OBSERVED_WIDE_NEG", 300),
    ("public_f64_arithmetic", 2541, "OBSERVED_PUBLIC_F64_ARITHMETIC", 600),
)


def need(value, message):
    if not value:
        raise ValueError("complete original entry references: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def dump(path, value):
    path = Path(path)
    with path.open("x") as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")


def import_bound(name, inputs):
    module = importlib.import_module(name)
    path = Path(module.__file__).resolve(strict=True)
    need(path.is_relative_to(ROOT / "tests"), "original helper imported from this repository")
    inputs.bind(path, PINS.get(path.relative_to(ROOT).as_posix()))
    return module


def module_bound(path, name, inputs):
    path = Path(path).resolve(strict=True)
    raw = inputs.bind(path, PINS.get(path.relative_to(ROOT).as_posix()))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def completed(process, directory, inputs):
    need(process["started"] is True and process["exit_code"] == 0
         and process["stdout_EOF"] is True and process["stderr_EOF"] is True
         and process["forced_cleanup"] is False and not process.get("timed_out")
         and not process.get("error") and not process.get("execution_error")
         and not process["cleanup_errors"] and not process["running_descendants_after_cleanup"]
         and not process["terminated_process_groups"],
         "actual child completed with both EOFs and no cleanup")
    for channel in ("stdout", "stderr"):
        raw = inputs.bind(directory / ("runner." + channel), process[channel + "_sha256"])
        need(len(raw) == process[channel + "_bytes"], "complete actual child stream")
    need(inputs.bind(directory / "runner.stderr") == b"", "empty actual child stderr")


def collect(prefix, output):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "unoptimized Python -I -S -B")
    prefix = Path(prefix).resolve(strict=True)
    python = prefix / "bin/python3.12"
    need(python.is_file(), "complete selected private interpreter")
    output = Path(output).absolute()
    output.mkdir(parents=True, exist_ok=False)
    saved_path = list(sys.path)
    sys.path.insert(0, str(ROOT / "tests"))
    report = dict(schema="heptatorch.original326.shared-reference-collection.v1",
        status="FAIL", populations={}, additional={}, failures=[], native_executed=False,
        compiler_executed=False, original47_48_complete=False, original35_qualified=False,
        full_pytorch_rewrite_complete=False)
    inputs = None
    started = time.monotonic()
    try:
        from numeric_predicates.run import Inputs
        inputs = Inputs()
        inputs.bind(Path(__file__).resolve())
        inputs.bind(python.resolve(strict=True))
        inputs.bind(Path(sys.executable).resolve(strict=True))
        for relative, digest in PINS.items():
            inputs.bind(ROOT / relative, digest)
        custody = import_bound("pinned_reference_custody", inputs)
        supervisor = import_bound("current_runtime_process", inputs)
        for population, count, expected_status, timeout in POPULATIONS:
            root, execution = output / population, output / (population + "-execution")
            execution.mkdir()
            script = ROOT / "tests" / population / "reference.py"
            argv = [str(python), "-B", str(script), "--output", str(root)]
            process = custody.supervise(supervisor, argv, execution, timeout, ROOT, inputs.bind)
            dump(execution / "process.json", process)
            completed(process, execution, inputs)
            reader = import_bound(population + ".run", inputs)
            observed = reader.read_reference(root, execution, inputs)
            value = observed["report"]
            need(value["cases"] == value["expected_cases"] == len(value["rows"]) == count
                 and value["status"] == expected_status, "complete original reference population")
            need(Path(value["actual_process"]["python"]["path"]) == python.resolve(strict=True),
                 "actual original reference uses the selected private interpreter")
            report["populations"][population] = dict(root=str(root), execution=str(execution),
                cases=count, status=value["status"], report_sha256=observed["report_sha256"],
                process_sha256=sha(inputs.bind(execution / "process.json")),
                complete_original_reader_reexecuted=True,
                original_eleven_provenance_checks_preserved=True)
            print(json.dumps(dict(stage=population, cases=count, status=value["status"])), flush=True)

        # The unchanged producer additionally emits every family-reference row.
        # All complete readers run, even though the entry gate later selects only
        # the three original companion lifetimes from the fixed188 population.
        root, execution = output / "f64_view", output / "f64_view-execution"
        execution.mkdir()
        argv = [str(python), "-B", str(ROOT / "tests/f64_view/reference.py"), "--output", str(root)]
        process = custody.supervise(supervisor, argv, execution, 300, ROOT, inputs.bind)
        dump(execution / "process.json", process)
        completed(process, execution, inputs)
        reader = module_bound(HERE / "references.py", "entry326_actual_view_reference", inputs)
        original, families, role_proof = reader.read_view(root, execution, inputs, create=True)
        need(original["strict_reference_qualified"] is families["strict_reference_qualified"] is True,
             "complete original view and family raw-wheel custody")
        need(len(original["report"]["rows"]) == 188, "all original188 view rows")
        report["populations"]["f64_view"] = dict(root=str(root), execution=str(execution),
            cases=188, report_sha256=original["report_sha256"],
            families_report_sha256=families["report_sha256"],
            process_sha256=sha(inputs.bind(execution / "process.json")),
            complete_original_and_family_predicates_reexecuted=True, strict_raw_wheel_custody=True,
            explicit_actual_collector_role=role_proof)
        print(json.dumps(dict(stage="f64_view", cases=188,
            status="PASS_ORIGINAL_VIEW_AND_FAMILY_PREDICATES_WITH_ACTUAL_COLLECTOR_ROLE")), flush=True)

        for name, relative, locator_relative, status, count in (
            ("sqrt2", "tests/public_f64_sqrt_controls/run.py",
             "build/canonical972-f64-sqrt-control-reference.json",
             "OBSERVED_STRICT_F64_SQRT_REFERENCE2_ONLY", 2),
            ("semantic16", "tools/current_runtime/canonical927_integration/semantic_reference_runner.py",
             "build/canonical933-semantic-reference.json", "OBSERVED_STRICT_TORCH16_ONLY", 16),
        ):
            target, execution = output / name, output / (name + "-execution")
            execution.mkdir()
            argv = [sys.executable, "-I", "-S", "-B", str(ROOT / relative),
                    "--torch-python", str(python), "--output", str(target)]
            process = supervisor.execute(argv, execution, 1200, cwd=ROOT)
            dump(execution / "process.json", process)
            completed(process, execution, inputs)
            if name == "sqrt2":
                original_reader = import_bound("public_f64_sqrt_controls.reader", inputs)
                observation = original_reader.read_locator(ROOT, inputs)
                observed_sha = observation["report_sha256"]
                locator_relative = import_bound("public_f64_sqrt_controls.cases", inputs).LOCATOR
            else:
                original_reader = module_bound(
                    ROOT / "tools/current_runtime/canonical927_integration/semantic_reference_reader.py",
                    "entry326_semantic_original_reader", inputs)
                observation = original_reader.read_locator(ROOT, inputs)
                observed_sha = observation["report_sha256"]
                locator_relative = original_reader.LOCATOR
            locator_path = ROOT / locator_relative
            locator = json.loads(inputs.bind(locator_path))
            need(locator["status"] == status and locator["reference_sha256"] == observed_sha,
                 "complete separately admitted original successor locator")
            report["additional"][name] = dict(cases=count, locator_path=str(locator_path),
                locator_sha256=sha(inputs.bind(locator_path)), locator=locator,
                supervisor_process_sha256=sha(inputs.bind(execution / "process.json")),
                complete_original_reader_reexecuted=True, strict_raw_wheel_custody=True)
            print(json.dumps(dict(stage=name, cases=count, status=status)), flush=True)
        inputs.recheck()
        need("torch" not in sys.modules, "collection coordinator never imports Torch")
        report.update(status="PASS_COMPLETE_ORIGINAL_ENTRY_SHARED_REFERENCES",
            earlier_shared_cases=sum(row[1] for row in POPULATIONS),
            original_view_cases=188, additional_sqrt_cases=2, additional_semantic_cases=16,
            fresh_Torch_observations=True, all_inputs_unchanged=True, inputs=inputs.records)
    except BaseException as error:
        report["failures"].append(dict(type=type(error).__name__, message=str(error),
                                      traceback=traceback.format_exc()))
        print(report["failures"][-1]["traceback"], file=sys.stderr, flush=True)
    finally:
        sys.path[:] = saved_path
        report["seconds"] = time.monotonic() - started
        if inputs is not None:
            report["inputs"] = inputs.records
        dump(output / "collection.json", report)
    print(json.dumps(dict(status=report["status"], output=str(output)), sort_keys=True), flush=True)
    return 0 if report["status"] == "PASS_COMPLETE_ORIGINAL_ENTRY_SHARED_REFERENCES" else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prefix", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    return collect(args.prefix, args.output)


if __name__ == "__main__":
    raise SystemExit(main())
