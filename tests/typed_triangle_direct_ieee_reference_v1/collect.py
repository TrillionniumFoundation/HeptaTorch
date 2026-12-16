#!/usr/bin/env python3
"""Fresh unchanged104 actual public graphs with a separately bound corrected IEEE consumer."""
import argparse
import json
from pathlib import Path
import sys
import traceback
import importlib.util
import hashlib

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REFERENCE_DIR = ROOT / "tests/typed_triangle_direct_layout_v1"
path = HERE / "reference_admission.py"
raw = path.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "8bd399690b370c59751d751846a984563b932e99947fca7cb277cbf97c8099b7"
spec = importlib.util.spec_from_file_location("typed_triangle3104_reference_admission", path)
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
    args = parser.parse_args()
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
    inputs = admission.Inputs()
    result = dict(schema="heptatorch.typed-triangle-direct-ieee.lifecycle-reference-collection.v1",
        status="FAIL", native_executed=False, torch_executed_by_collector=False,
        full_pytorch_rewrite_complete=False)
    try:
        current_consumer = admission.actual(globals())
        for path in admission.producer_paths():
            relative = path.relative_to(ROOT).as_posix()
            expected = admission.ORIGINAL_PINS.get(relative)
            inputs.read(path, None if expected is None else dict(sha256=expected))
        python_identity = admission.byte_identity(inputs.read(python))
        wheel_identity = admission.byte_identity(inputs.read(wheel, dict(
            bytes=209530490, sha256="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3")))
        inputs.read(lock)
        process_path = ROOT / "tests/current_runtime_process.py"
        supervisor = admission.load(process_path, "typed_triangle3104_actual_reference_supervisor",
            admission.ORIGINAL_PINS[process_path.relative_to(ROOT).as_posix()])
        original = REFERENCE_DIR / "reference.py"
        argv = [str(python), "-I", "-B", str(original), "--wheel", str(wheel),
                "--lock", str(lock), "--output", str(output / "observed")]
        receipt = supervisor.execute(argv, execution, 7200, cwd=ROOT)
        admission.need(receipt["timeout_seconds"] == 7200, "actual complete direct-layout reference host budget")
        process_identity = admission.completed(receipt, execution, inputs)
        fixtures = admission.load(REFERENCE_DIR / "cases.py",
            "typed_triangle3104_fresh_frozen_recipes",
            "6e973d1cac73c06bd9197a783e58a8892107bf4efb72fe80f0d94f2e732324e4")
        reader = admission.load(HERE / "reference_rows.py",
            "typed_triangle3104_fresh_complete_reference_reader",
            "fcfd5d2d08f0c59e8af691a7b318e7889d96dc88dca44c18a079e62b8f091f53")
        recipes = fixtures.cases()
        rows, provenance = reader.read(output / "observed", recipes)
        actual = inputs.json(output / "observed/report.json")
        admission.need(len(rows) == len(recipes) == actual["cases"] == 104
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
        admission.need(provenance["counts"] == dict(success=104, error=0, backward_success=832, backward_error=0)
                       and fixtures.digest(recipes) == actual["population_sha256"]
                       and actual["wheel_before"] == actual["wheel_after"] == wheel_identity,
                       "all104 direct lifetimes,832 actual backwards and entire fixed wheel")
        dump(output / "readback.json", provenance)
        admission.recheck(current_consumer, globals())
        result.update(status="PASS_FRESH_PRIVATE_ACTUAL_TYPED_DIRECT_IEEE104_LIFECYCLE_REFERENCE",
            cases=len(rows), counts=provenance["counts"],
            population_sha256=fixtures.digest(recipes),
            actual_torch_executed_by_full_derived_producer=True,
            complete_original_reference_custody_predicates_preserved=True,
            complete_lifecycle_reference_reader_executed=True,
            complete_current_collector_source_and_CodeTypes=current_consumer,
            actual_frozen_reference_producer_unchanged=True,
            explicit_current_mathematical_consumer=provenance["complete_current_mathematical_consumer"],
            original_reference_failure_reclassified=False,
            selected_private_python=str(python), selected_private_prefix=str(prefix),
            python=python_identity, wheel=wheel_identity,
            reference_report=admission.byte_identity(inputs.read(output / "observed/report.json")),
            reference_readback=admission.byte_identity(inputs.read(output / "readback.json")),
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
