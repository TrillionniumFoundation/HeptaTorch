#!/usr/bin/env python3
"""Append the complete original factory, Int32 mutation and pure-replay predicates."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PACKAGE = ROOT / "tests/nested_unary_dataflow_v1"
PINS = {
    "README.md": {
        "bytes": 4189,
        "sha256": "bb45d0d78a6aec389fed1622c9269d72597c84cbac7061972b9059a966be3ad0"
    },
    "cases.py": {
        "bytes": 4089,
        "sha256": "d7e885b506fab48569b967314eddeae2da738ab1b7a225fd8f0eaa9003ac0ebe"
    },
    "check.py": {
        "bytes": 8117,
        "sha256": "b60e53df393b7c7b63f4b6d73cdcb3a3239d007ef05fb074771980bb39b819a1"
    },
    "collect_reference.py": {
        "bytes": 1240,
        "sha256": "2fc0deff46fd3fa9d1941c15b11f9d24cd60f50bd5de0dbf56a476833cb5ebb7"
    },
    "native.py": {
        "bytes": 20516,
        "sha256": "f1d530c7ded1450701d4a8f15f720e6a3434db2c7bfef1c21aa306a9584473b7"
    },
    "reference.py": {
        "bytes": 9418,
        "sha256": "5f0996ad77c5d7b5182e2ae0c22496bc7d097beba22e2c2b5aa0ec0acce29c91"
    },
    "replay.py": {
        "bytes": 12383,
        "sha256": "9bc7ada443e7b1cfca2ff71501bb9866b1e431321a60b1876bc8e86bafca3150"
    },
    "source-edits.json": {
        "bytes": 11054,
        "sha256": "9d7fafda489a9dfbb6f4d3f5451b00a7f381d7cc4b7cfc7ac8962ff80ae0ed63"
    },
    "sources.py": {
        "bytes": 12982,
        "sha256": "47c36768162f1e8ab2a6389ee77cff3dd6742aaba8b31880c1a910b3d3494635"
    }
}
REQUIRED = {"reference-int32-dataflow", "native-int32-dataflow", "replay-int32-dataflow"}
COUNTS = dict(factory_cases=1940, original_six_dtype_factory_cases=1656,
    Int32_factory_cases=284, Int32_mutation_cases=284, successful_fill_calls=852,
    full_owner_mutation_deltas=852, late_mutation_rollbacks=852,
    fill_domain_refusals=1704, stale_query_and_fill_refusals=2556,
    complete_factory_refusal_suites=2, sessions=2226, frames=44958, owner_observations=72718)


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def source_check(inputs=None):
    records = {}
    for name, expected in PINS.items():
        path = PACKAGE / name
        raw = path.read_bytes()
        need(identity(raw) == expected, "whole fixed focused producer: " + name)
        records[str(path.resolve())] = expected
        if inputs is not None:
            inputs.read(path, expected)
    checker = load(PACKAGE / "check.py", "qualification2371_complete_focused_source_check")
    proof = checker.source_check()
    need(proof["status"] == "PASS_INT32_DATAFLOW_COMPLETE_SOURCE_PREFLIGHT"
         and proof["python_files"] == 7 and proof["factory_cases"] == 1940
         and proof["original_six_dtype_cases"] == 1656 and proof["Int32_cases"] == 284
         and proof["mutation_cases"] == 284 and proof["successful_fill_calls"] == 852
         and proof["native_sessions_planned"] == 2226
         and len(proof["source_counterexamples_rejected"]) == 17
         and not proof["native_executed"] and not proof["Torch_executed"],
         "all original focused predicates and the entire declared source population")
    for path, expected in proof["complete_source_proof"]["complete_inputs"].items():
        need(identity(Path(path).read_bytes()) == expected, "complete original focused source input")
        records[path] = expected
        if inputs is not None:
            inputs.read(path, expected)
    need(all(identity(Path(path).read_bytes()) == expected for path, expected in records.items()),
         "all focused source bytes unchanged")
    if inputs is not None:
        inputs.read(Path(__file__).resolve())
    return dict(complete_inputs=records, original_source_preflight=proof,
                original_source_inverses_preserved=True, native_executed=False)


def execute(stage, inputs, application, prefix, wheel, binary, baseline, references, native, output):
    need(__debug__ and len(REQUIRED) == 3 and baseline["functions"] == 2371,
         "exact complete2371 focused execution profile")
    proof = source_check(inputs)
    expected_image = baseline["artifacts"]["heptatorch"]
    need(binary == application / "native/heptatorch"
         and expected_image["sha256"] == baseline["native_sha256"],
         "same complete native image as all original54 stages")
    completed = set()

    def selected(label, *args, **kwargs):
        need(label in REQUIRED and label not in completed, "all three focused stages exactly once")
        result = stage(label, *args, **kwargs)
        completed.add(label)
        return result

    reference_path, native_path = references / "int32-dataflow", native / "int32-dataflow"
    reference = selected("reference-int32-dataflow", "tests/nested_unary_dataflow_v1/collect_reference.py",
        ["--python", prefix / "bin/python3.12", "--wheel", wheel, "--output", reference_path],
        reference_path / "report.json", "PASS_INT32_FACTORY_PINNED_TORCH_REFERENCE",
        {"cases": 1940, "full_matrix": True, "original_six_dtype_cases": 1656,
         "added_Int32_cases": 284, "mutation_cases": 284, "actual_successful_fill_calls": 852,
         "torch_version": "2.15.0+cpu", "torch_git": "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e",
         "installed_members": 12567, "complete_installed_members_unchanged": True,
         "cpu_capability": "AVX2", "native_executed": False})
    sources = load(PACKAGE / "sources.py", "qualification2371_complete_focused_reference")
    rows, reference_binding = sources.reference(reference_path)
    need(len(rows) == 1940 and reference_binding["mutation_cases"] == 284
         and reference_binding["fill_calls"] == 852 and reference_binding["complete_actual_Torch_custody"],
         "all fresh actual observations and mutation snapshots pass the whole original reader")
    actual = selected("native-int32-dataflow", "tests/nested_unary_dataflow_v1/native.py",
        ["--build", application, "--reference", reference_path, "--output", native_path],
        native_path / "report.json", "PASS_ALL_FACTORY1940_AND_INT32_MUTATION284_NATIVE",
        {**COUNTS, "functions": 2371, "native_executed": True,
         "actual_Torch_executed_separately": True, "original_six_dtype_population_preserved": True,
         "complete_original_factory_predicates_retained": True, "fill_success_required": True,
         "complete_owner_mutation_and_atomic_rollback_checked": True},
        image_path="native.sha256")
    need(actual["native"] == expected_image and actual["source_sha256"] == baseline["source_sha256"],
         "complete raw factories and all successful fills execute this one source/image")
    replay = output / "int32-dataflow-readback"
    replayed = selected("replay-int32-dataflow", "tests/nested_unary_qualification_v1/focused.py",
        ["--build", application, "--reference", reference_path, "--native", native_path, "--output", replay],
        replay / "report.json", "PASS_COMPLETE_FOCUSED_INT32_REPLAY_AND_FINAL",
        {**COUNTS, "functions": 2371, "complete_original_raw_replay_and_final": True,
         "native_executed_in_replay": False, "Torch_executed_in_replay": False,
         "native.sha256": baseline["native_sha256"], "source_sha256": baseline["source_sha256"],
         "original_replay.status": "PASS_ALL_FACTORY1940_AND_INT32_MUTATION284_RETAINED_RECORDS",
         "original_final.status": "PASS_INT32_FACTORY1940_MUTATION284_CURRENT_IMAGE"})
    need(replayed["native"] == expected_image
         and replayed["original_final"]["native_report"] == {
             key: inputs.records[str((native_path / "report.json").resolve())][key]
             for key in ("bytes", "sha256")}
         and completed == REQUIRED and source_check(inputs) == proof,
         "all focused stages, actual native report and complete source custody retained")
    return dict(required=sorted(completed), complete_source_preflight=proof,
        functions=2371, native=expected_image, source_sha256=baseline["source_sha256"],
        fresh_reference_cases=1940, native_factory_cases=1940, native_mutation_cases=284,
        native_input_cases_excluding_controls=2224, native_sessions=2226,
        native_refusal_suites=2, actual_mutation_reference_cases_embedded_in_factory_rows=284,
        successful_fill_calls=852, full_owner_mutation_deltas=852, late_mutation_rollbacks=852,
        frames=44958, owner_observations=72718,
        actual_reference=reference, full_native=actual, complete_replay_and_final=replayed,
        complete_original_source_inverses=True, original_six_dtype_factory_cases_preserved=1656,
        actual_successful_Int32_fill_required=True, old_image_qualification_transferred=False,
        general_Int32_arithmetic_qualified=False, full_pytorch_rewrite_complete=False)


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "use Python -I -S -B for the pure replay/final adapter")
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("build", "reference", "native", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    for name in ("build", "reference", "native"):
        setattr(args, name, getattr(args, name).resolve(strict=True))
    args.output = args.output.absolute()
    need(args.output == args.output.resolve() and not args.output.exists(), "new canonical pure replay directory")
    args.output.mkdir(parents=True)
    proof = source_check()
    own = Path(__file__).resolve().read_bytes()
    replay_path, final_path = args.output / "raw", args.output / "final"
    original_argv = sys.argv
    try:
        replay = load(PACKAGE / "replay.py", "qualification2371_original_focused_raw_replay")
        sys.argv = [str(PACKAGE / "replay.py"), "--build", str(args.build),
            "--reference", str(args.reference), "--native", str(args.native), "--output", str(replay_path)]
        replay.main()
        checker = load(PACKAGE / "check.py", "qualification2371_original_focused_final")
        sys.argv = [str(PACKAGE / "check.py"), "final", "--build", str(args.build),
            "--reference", str(args.reference), "--native", str(args.native),
            "--replay", str(replay_path), "--output", str(final_path)]
        checker.main()
    finally:
        sys.argv = original_argv
        need(Path(__file__).resolve().read_bytes() == own and source_check() == proof,
             "whole wrapper and all original predicate sources unchanged")
    replay_raw, final_raw = (replay_path / "report.json").read_bytes(), (final_path / "report.json").read_bytes()
    original_replay, original_final = json.loads(replay_raw), json.loads(final_raw)
    need(original_replay["status"] == "PASS_ALL_FACTORY1940_AND_INT32_MUTATION284_RETAINED_RECORDS"
         and original_final["status"] == "PASS_INT32_FACTORY1940_MUTATION284_CURRENT_IMAGE"
         and original_replay["native"] == original_final["native"]
         and original_replay["source_sha256"] == original_final["source_sha256"]
         and original_replay["functions"] == original_final["functions"] == 2371
         and original_replay["native_executed_in_replay"] is False
         and original_replay["Torch_executed_in_replay"] is False
         and original_final["replay_report"] == identity(replay_raw)
         and all(original_replay[key] == original_final[key] == value for key, value in COUNTS.items()),
         "both complete original replay/final gates and every counter are required")
    result = dict(schema="heptatorch.nested-int32-qualification.focused-replay.v1",
        status="PASS_COMPLETE_FOCUSED_INT32_REPLAY_AND_FINAL", **COUNTS, functions=2371,
        native=original_final["native"], source_sha256=original_final["source_sha256"],
        original_replay=original_replay, original_final=original_final,
        original_replay_report=identity(replay_raw), original_final_report=identity(final_raw),
        complete_source_preflight=proof, complete_original_raw_replay_and_final=True,
        native_executed_in_replay=False, Torch_executed_in_replay=False,
        full_pytorch_rewrite_complete=False)
    with (args.output / "report.json").open("x") as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(json.dumps(dict(status=result["status"], functions=2371, sessions=2226, frames=44958,
                         owner_observations=72718), sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
