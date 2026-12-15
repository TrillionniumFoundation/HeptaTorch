#!/usr/bin/env python3
"""Collect complete current-domain actual references in the fixed private interpreter."""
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


native = module(HERE / "native.py", "retained_reference_complete_native_admission")
admission = native.current_admission
expand = module(HERE / "expand_native.py", "retained_reference_complete_expand_reader")


def dump(path, value):
    with Path(path).open("x") as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")


def main():
    admission.need(__debug__ and sys.flags.isolated and sys.flags.no_site
                   and sys.dont_write_bytecode, "unoptimized host Python -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kind", choices=("triangle", "expand"), required=True)
    for name in ("python", "wheel", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    python, wheel = args.python.resolve(strict=True), args.wheel.resolve(strict=True)
    prefix = python.parent.parent
    lock = prefix / "strict-oracle.lock"
    admission.need(python == prefix / "bin/python3.12"
                   and wheel == prefix / "pytorch-reference-wheel.whl",
                   "one fully copied private interpreter and original wheel")
    output = args.output.absolute()
    admission.need(output == output.resolve(), "canonical fresh reference output")
    output.mkdir(parents=True, exist_ok=False)
    execution = output / "execution"
    execution.mkdir()
    gate = admission.current_binding()
    inputs = gate.Inputs()
    result = dict(schema="heptatorch.int32-retained-triangle.reference-collection.v1",
        status="FAIL", kind=args.kind, native_executed=False, torch_executed_by_collector=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)
    try:
        for path in native.producer_paths():
            relative = path.relative_to(ROOT).as_posix()
            expected = admission.ORIGINAL_PINS.get(relative)
            inputs.read(path, None if expected is None else dict(sha256=expected))
        python_identity = gate.identity(inputs.read(python))
        wheel_identity = gate.identity(inputs.read(wheel, dict(
            bytes=209530490, sha256="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3")))
        inputs.read(lock)
        supervisor = admission.load(ROOT / "tests/current_runtime_process.py",
            "retained_reference_original_complete_process_supervisor",
            admission.ORIGINAL_PINS["tests/current_runtime_process.py"])
        script = HERE / ("reference.py" if args.kind == "triangle" else "expand_reference.py")
        argv = [str(python), "-I", "-B", str(script), "--wheel", str(wheel),
                "--lock", str(lock), "--output", str(output / "observed")]
        receipt = supervisor.execute(argv, execution, 1800, cwd=ROOT)
        process_identity = admission.completed(receipt, execution, inputs)
        actual = inputs.json(output / "observed/report.json")
        admission.need(actual["process"]["pid"] == receipt["pid"]
                       and actual["process"]["argv"] == receipt["argv"] == argv
                       and actual["process"]["executable"] == str(python)
                       and actual["process"]["python"] == python_identity,
                       "entire fresh reference in the selected supervised actual process")
        info = lock.stat()
        lock_key = "operation" if args.kind == "triangle" else "flock"
        expected_lock = dict(path=str(lock), device=info.st_dev, inode=info.st_ino,
                             held_before_torch_import=True)
        expected_lock[lock_key] = "LOCK_EX|LOCK_NB"
        admission.need(actual["lock"] == expected_lock,
                       "actual private lock held before Torch import")
        admission.need(actual["wheel_before"] == actual["wheel_after"] == wheel_identity,
                       "same entire fixed wheel before and after actual Torch")
        if args.kind == "triangle":
            recipes = native.cases.cases()
            rows, provenance = native.reader.read(output / "observed", recipes)
            counts, population = provenance["counts"], native.cases.digest(recipes)
            admission.need(len(rows) == actual["cases"] == 804
                           and actual["process"]["prefix"] == str(prefix)
                           and counts == dict(success=786, error=18)
                           and population == native.scope.TRIANGLE_POPULATION,
                           "complete actual804 Int32 triangle recipes and outcomes")
            status = "PASS_FRESH_PRIVATE_INT32_TRIANGLE804_REFERENCE"
        else:
            rows, provenance = expand.read_reference(output / "observed")
            counts, population = provenance["review"]["counts"], provenance["population_sha256"]
            admission.need(len(rows) == actual["count"] == 3836
                           and counts == native.scope.EXPAND_REFERENCE_COUNTS
                           and population == native.scope.EXPAND_REFERENCE_POPULATION
                           and actual["process"]["script"] == gate.identity(inputs.read(script)),
                           "complete actual3836 expansion recipes and outcomes")
            status = "PASS_FRESH_PRIVATE_EXPAND3836_REFERENCE"
        dump(output / "readback.json", provenance)
        result.update(status=status, cases=len(rows), counts=counts, population_sha256=population,
            actual_torch_executed_by_complete_producer=True,
            complete_original_reference_predicates_preserved=True,
            complete_reference_reader_executed=True,
            selected_private_python=str(python), selected_private_prefix=str(prefix),
            python=python_identity, wheel=wheel_identity,
            reference_report=gate.identity(inputs.read(output / "observed/report.json")),
            reference_readback=gate.identity(inputs.read(output / "readback.json")),
            process=process_identity, actual_process_pid=receipt["pid"], argv=argv,
            complete_inputs=inputs.recheck(), all_inputs_unchanged=True,
            complete_private_installation_custody_requires_separate_before_and_after=True)
    except BaseException:
        result["traceback"] = traceback.format_exc()
        raise
    finally:
        dump(output / "report.json", result)
    print(json.dumps({key: result[key] for key in ("status", "kind", "cases", "counts")},
                     sort_keys=True))


if __name__ == "__main__":
    main()
