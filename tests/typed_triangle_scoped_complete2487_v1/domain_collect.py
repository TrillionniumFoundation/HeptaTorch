#!/usr/bin/env python3
"""Fresh eight auxiliary raw16 original/companion lifetimes in the complete private interpreter."""
import argparse
import json
from pathlib import Path
import sys
import traceback
import importlib.util
import hashlib

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
path = HERE.parent / "typed_triangle60011_v2/reference_admission.py"
raw = path.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "b5fa0c40d973926c880dc520c8f8f5c67d875a81031e96393f4957114eaef8de"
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
    result = dict(schema="heptatorch.typed-triangle.complete2487-noncontiguous-reference-collection.v1",
        status="FAIL", native_executed=False, torch_executed_by_collector=False,
        full_pytorch_rewrite_complete=False)
    try:
        for path in admission.producer_paths():
            relative = path.relative_to(ROOT).as_posix()
            expected = admission.ORIGINAL_PINS.get(relative)
            inputs.read(path, None if expected is None else dict(sha256=expected))
        for name in ("domain_cases.py", "domain_model.py", "domain_reference.py",
                     "domain_reference_rows.py", "domain_collect.py", "domain_custody.py",
                     "domain-source-edits.json"):
            inputs.read(HERE / name)
        python_identity = admission.byte_identity(inputs.read(python))
        wheel_identity = admission.byte_identity(inputs.read(wheel, dict(
            bytes=209530490, sha256="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3")))
        inputs.read(lock)
        process_path = ROOT / "tests/current_runtime_process.py"
        supervisor = admission.load(process_path, "typed_triangle3104_actual_reference_supervisor",
            admission.ORIGINAL_PINS[process_path.relative_to(ROOT).as_posix()])
        original = HERE / "domain_reference.py"
        argv = [str(python), "-I", "-B", str(original), "--wheel", str(wheel),
                "--lock", str(lock), "--output", str(output / "observed")]
        receipt = supervisor.execute(argv, execution, 3600, cwd=ROOT)
        process_identity = admission.completed(receipt, execution, inputs)
        fixtures = admission.load(HERE / "domain_cases.py",
            "typed_current_domain_fresh_frozen_recipes",
            "230b360dd505d36eeafe4b4d9173581e6f9d1b50ca1a88f0a60a09fbbc3bdbaf")
        reader = admission.load(HERE / "domain_reference_rows.py",
            "typed_current_domain_fresh_complete_reference_reader",
            "d1f29fdff79325904c3222c7a0891c2b040f1a9205f98fcd32bd12f8c7b8c359")
        recipes = fixtures.cases()
        rows, provenance = reader.read(output / "observed", recipes)
        actual = inputs.json(output / "observed/report.json")
        admission.need(len(rows) == len(recipes) == actual["cases"] == 8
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
        admission.need(provenance["counts"] == dict(success=8, error=0, backward_success=48, backward_error=0)
                       and fixtures.digest(recipes) == actual["population_sha256"]
                       and actual["wheel_before"] == actual["wheel_after"] == wheel_identity,
                       "all8 original/companion lifetimes,48 actual backwards and the entire fixed wheel")
        dump(output / "readback.json", provenance)
        result.update(status="PASS_FRESH_PRIVATE_ACTUAL_TYPED_NONCONTIGUOUS8_REFERENCE",
            cases=len(rows), counts=provenance["counts"], coverage=fixtures.coverage(recipes),
            population_sha256=fixtures.digest(recipes),
            actual_torch_executed_by_full_derived_producer=True,
            complete_original_reference_custody_predicates_preserved=True,
            complete_lifecycle_reference_reader_executed=True,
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
