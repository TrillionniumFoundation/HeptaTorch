#!/usr/bin/env python3
"""Freeze the complete unfold CI producers and recipes without executing Torch or native code."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
POPULATION_SHA = "7d4a86af32784b87d23adc614f9029a48ae9ba48d57ae88561f473c697e25cf0"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def inventory():
    directories = (HERE, ROOT / "tests/rankn_unfold_v1", ROOT / "tools/current_runtime/rankn_unfold_v1",
                   ROOT / "tests/rankn_expand_v1", ROOT / "tests/rankn_repeat_v1")
    files = {path for directory in directories for path in directory.rglob("*") if path.is_file()}
    names = (
        ".github/workflows/hia-layout-chain2096.yml", "tests/layout_extensions_v1/final.py",
        "tests/native_extensions_v3/cold_pair.py", "tests/typed_chain2077_recovery_v1/archive_reference.py",
        "tests/rankn_views/observer.py", "tests/differentiable_view_native_review/protocol.py",
        "tests/rankn_index_views/support.py", "tests/rankn_shape_views/native_replay.py",
        "compatibility/pytorch-oracle-lock.json", "compatibility/pytorch-official-wheel-members.json",
        "tools/strict_private_reference_v1/dependencies.py",
    )
    files.update(ROOT / name for name in names)
    repeat = load(ROOT / "tests/rankn_repeat_v1/native.py", "unfold2102_parent_repeat_producers")
    files.update(ROOT / name for name in repeat.producer_sources())
    return sorted(files)


def check():
    archive = load(ROOT / "tests/typed_chain2077_recovery_v1/archive_reference.py", "unfold2102_input_custody")
    inputs = archive.WholeInputs()
    paths = inventory()
    for path in paths:
        inputs.read(path)
    cases = load(ROOT / "tests/rankn_unfold_v1/cases.py", "unfold2102_fixed_recipes")
    rows = cases.cases()
    need(len(rows) == 1800 and cases.digest(rows) == POPULATION_SHA, "complete frozen1800 input population")
    collector = load(ROOT / "tests/rankn_unfold_v1/reference.py", "unfold2102_actual_collector_api")
    for name in ("observe", "source_identities", "profile"):
        need(callable(getattr(collector, name)), "actual unfold collector API: " + name)
    cold = load(HERE / "cold_pair.py", "unfold2102_full_artifact_api")
    _, inverse = cold.reader()
    return dict(schema="heptatorch.unfold2102.source-preflight.v1",
        status="PASS_UNFOLD2102_SOURCE_INPUTS_AND_FIXED_POPULATION",
        input_paths=[str(path.resolve(strict=True)) for path in paths],
        complete_current_inputs=inputs.recheck(), population_cases=1800, population_sha256=POPULATION_SHA,
        coverage=cases.coverage(rows), original_artifact_reader_inverse=inverse,
        native_executed=False, fresh_Torch_execution=False, input_recipes_only=True,
        full_pytorch_rewrite_complete=False)


def recheck(report):
    need(report["status"] == "PASS_UNFOLD2102_SOURCE_INPUTS_AND_FIXED_POPULATION"
         and report["population_cases"] == 1800 and report["population_sha256"] == POPULATION_SHA,
         "complete current unfold source preflight")
    need(report["input_paths"] == [str(path.resolve(strict=True)) for path in inventory()],
         "entire producer file census unchanged")
    archive = load(ROOT / "tests/typed_chain2077_recovery_v1/archive_reference.py", "unfold2102_final_input_custody")
    inputs = archive.WholeInputs()
    for path, fact in report["complete_current_inputs"].items():
        inputs.read(path, fact["identity"])
        need(inputs.records[str(Path(path).resolve(strict=True))] == fact,
             "complete producer body and physical identity unchanged: " + path)
    return inputs.recheck()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B with assertions enabled")
    need(not args.output.exists(), "new input custody receipt")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    try:
        report = check()
    except BaseException as error:
        args.output.write_text(json.dumps(dict(status="FAIL_UNFOLD2102_SOURCE_PREFLIGHT",
            error_type=type(error).__name__, error=str(error)), sort_keys=True, indent=2) + "\n")
        raise
    args.output.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps(dict(status=report["status"], inputs=len(report["complete_current_inputs"]),
        population_cases=1800, native_executed=False, fresh_Torch_execution=False), sort_keys=True))


if __name__ == "__main__":
    main()
