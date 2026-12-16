#!/usr/bin/env python3
"""Fresh actual720 F32 view/clear/private-graph lifetimes in the complete private interpreter."""
import argparse
import json
from pathlib import Path
import sys
import traceback
import importlib.util
import hashlib

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
path = HERE / "admission.py"
raw = path.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "8f8c20d1819aca13ee444a470e613e86fd27e45b5f37fbff43395ee57322bead"
spec = importlib.util.spec_from_file_location("f32_lifecycle720_reference_admission", path)
admission = importlib.util.module_from_spec(spec)
exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), admission.__dict__)
assert path.read_bytes() == raw


def dump(path, value):
    with Path(path).open("x") as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("python", "wheel", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--deterministic-algorithms", type=int, choices=(0,1), required=True)
    parser.add_argument("--fill-uninitialized-memory", type=int, choices=(0,1), required=True)
    args = parser.parse_args()
    expected_mode = dict(deterministic_algorithms=bool(args.deterministic_algorithms),
        fill_uninitialized_memory=bool(args.fill_uninitialized_memory), warn_only=False)
    admission.need(__debug__ and sys.flags.isolated and sys.flags.no_site
                   and sys.dont_write_bytecode, "host Python -I -S -B")
    python = args.python.resolve(strict=True)
    wheel = args.wheel.resolve(strict=True)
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
    result = dict(schema="heptatorch.f32-explicit-factory-modes.reference-collection.v1",
        status="FAIL", native_executed=False, torch_executed_by_collector=False,
        factory_mode=expected_mode,
        full_pytorch_rewrite_complete=False)
    try:
        for path in admission.producer_paths():
            relative = path.relative_to(ROOT).as_posix()
            expected = admission.ORIGINAL_PINS.get(relative)
            inputs.read(path, None if expected is None else dict(sha256=expected))
        python_identity = gate.identity(inputs.read(python))
        wheel_identity = gate.identity(inputs.read(wheel, dict(
            bytes=209530490, sha256="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3")))
        inputs.read(lock)
        process_path = ROOT / "tests/current_runtime_process.py"
        supervisor = admission.load(process_path, "f32_lifecycle720_actual_reference_supervisor",
            admission.ORIGINAL_PINS[process_path.relative_to(ROOT).as_posix()])
        original = HERE / "reference.py"
        argv = [str(python), "-I", "-B", str(original), "--wheel", str(wheel),
                "--lock", str(lock), "--output", str(output / "observed"),
                "--deterministic-algorithms", str(args.deterministic_algorithms),
                "--fill-uninitialized-memory", str(args.fill_uninitialized_memory)]
        receipt = supervisor.execute(argv, execution, 3600, cwd=ROOT)
        process_identity = admission.completed(receipt, execution, inputs)
        fixtures = admission.load(HERE / "cases.py",
            "f32_lifecycle720_fresh_frozen_recipes",
            "49d8e8a8abd6017f6fa0c3c94158948187f185e74c063d0eed389bab4d9b7242")
        reader = admission.load(HERE / "reference_rows.py",
            "f32_lifecycle720_fresh_complete_reference_reader",
            "2c33e8d83b23e2a0a777e35550659b78875b3d8ec0dac376daab6487c196d765")
        recipes = fixtures.cases()
        rows, provenance = reader.read(output / "observed", recipes, expected_mode)
        actual = inputs.json(output / "observed/report.json")
        admission.need(len(rows) == len(recipes) == actual["cases"] == 720
                       and actual["process"]["pid"] == receipt["pid"]
                       and actual["process"]["argv"] == receipt["argv"] == argv
                       and actual["process"]["executable"] == str(python)
                       and actual["process"]["prefix"] == str(prefix)
                       and actual["process"]["python"] == python_identity,
                       "entire fresh original population in the selected supervised process")
        info = lock.stat()
        admission.need(actual["lock"] == dict(path=str(lock), device=info.st_dev,
                           inode=info.st_ino, operation="LOCK_EX|LOCK_NB",
                           held_before_torch_import=True),
                       "original producer held the actual private lock before Torch import")
        admission.need(provenance["counts"] == dict(success=720, error=0, backward_success=4320, backward_error=0)
                       and fixtures.digest(recipes) == fixtures.POPULATION
                       and actual["wheel_before"] == actual["wheel_after"] == wheel_identity,
                       "all720 lifecycle outcomes,4320 actual backwards and entire fixed wheel")
        dump(output / "readback.json", provenance)
        result.update(status="PASS_FRESH_PRIVATE_ACTUAL_EXPLICIT_FACTORY_MODE_LIFECYCLE720_REFERENCE",
            cases=len(rows), counts=provenance["counts"],
            population_sha256=fixtures.digest(recipes),
            actual_torch_executed_by_full_derived_producer=True,
            complete_original_reference_custody_predicates_preserved=True,
            complete_lifecycle_reference_reader_executed=True,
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
    print(json.dumps({key: result[key] for key in ("status", "cases", "counts")}, sort_keys=True))


if __name__ == "__main__":
    main()
