#!/usr/bin/env python3
"""Run the frozen original fill44 gate and physical replay on exact current1952.

Only matrix.bind selects a different fully verified image. Original numerical,
Owner, alias, Version, lifetime, rollback and replay functions stay unchanged.
"""
import argparse
import contextlib
import hashlib
import inspect
import json
from pathlib import Path
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_SHARED_SHA = "fc49213b0dc0283d92d8e1862e13ee36038d78f5779cb0f6b6fe18e0f3561ccd"
raw = (HERE / "inherited_build.py").read_bytes()
assert hashlib.sha256(raw).hexdigest() == _SHARED_SHA, "whole explicit 1952 admission adapter"
shared = types.ModuleType("fill1952_complete_admission")
shared.__file__ = str(HERE / "inherited_build.py")
exec(compile(raw, shared.__file__, "exec", dont_inherit=True, optimize=0), shared.__dict__)
legacy = shared.legacy
need, read, identity = shared.need, shared.read, shared.identity
sha, document, save, load = shared.sha, shared.document, shared.save, shared.load
current_inventory, bind_current = shared.current_inventory, shared.bind_current
original_inventory = legacy.original_inventory
MATRIX, MATRIX_SHA = legacy.MATRIX, legacy.MATRIX_SHA
ORIGINAL_INVENTORY_SHA = legacy.ORIGINAL_INVENTORY_SHA
SOURCE_SHA, NATIVE_SHA = shared.SOURCE_SHA, shared.NATIVE_SHA


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated full original gate and replay with assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--original-root", type=Path, default=ROOT,
                        help="checkout containing all byte-pinned original producer files")
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    original_root = args.original_root.resolve(strict=True)
    binary, build_report = args.binary.resolve(strict=True), args.build_report.resolve(strict=True)
    reference = args.reference.resolve(strict=True)
    try:
        original_sources = original_inventory(original_root)
        selected_sources = current_inventory()
        for name, entry in selected_sources.items():
            destination = output / "current-producer" / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            raw = read(ROOT / name)
            need(identity(ROOT / name) == entry, "stable current admission source snapshot")
            destination.open("xb").write(raw)
        original = load(original_root / MATRIX, "whole_original_scalar1893_matrix", MATRIX_SHA)
        reference_report, rows = original.a.reference.verify(reference)
        need(len(rows) == 48, "entire original48 reference before the new native execution")
        current_build = bind_current(build_report, binary)
        before_functions = {name: value for name, value in original.__dict__.items()
                            if isinstance(value, types.FunctionType)}
        original_bind_source = inspect.getsource(original.bind)
        admission_calls = []

        def selected_build_admission(path, executable):
            need(Path(path).resolve(strict=True) == build_report
                 and Path(executable).resolve(strict=True) == binary,
                 "original gate requests the declared selected image")
            result = bind_current(path, executable)
            need(result == current_build, "entire current build unchanged at original admission boundary")
            admission_calls.append(dict(report=str(build_report), binary=str(binary)))
            return result

        # One declared dependency substitution. No original function body, case,
        # arithmetic predicate, physical reader or replay implementation changes.
        original.bind = selected_build_admission
        save(output / "admission.json", dict(original_matrix=dict(path=str(original_root / MATRIX), sha256=MATRIX_SHA),
            original_source_inventory_sha256=ORIGINAL_INVENTORY_SHA, original_source_files=original_sources,
            replaced_dependency="matrix.bind", original_bind_source=original_bind_source,
            original_bind_sha256=sha(original_bind_source.encode()), original_python_source_edits=0,
            numerical_owner_case_predicates_rewritten=False, original42_admission_reused_unchanged=True,
            original_main_and_complete_replay_unchanged=True, current_build=current_build,
            current_sources=selected_sources, complete_original_population=48,
            native_cases=44, held_original_cases=[36, 37, 38, 39], prior_native_acceptance_transferred=False))
        previous_argv = sys.argv
        sys.argv = [str(original_root / MATRIX), "--binary", str(binary), "--build-report", str(build_report),
                    "--reference", str(reference), "--output", str(output / "original")]
        try:
            with (output / "original.stdout").open("w") as stdout, (output / "original.stderr").open("w") as stderr:
                with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                    original.main()
        finally:
            sys.argv = previous_argv
        need(len(admission_calls) == 2 and all(original.__dict__[name] is value
             for name, value in before_functions.items() if name != "bind"),
             "exactly two original build admissions; every other original function unchanged")
        need(read(output / "original.stderr") == b"", "complete original gate emitted no stderr")
        result = document(read(output / "original/report.json"))
        native = document(read(output / "original/native-report.json"))
        inputs = document(read(output / "original/inputs.json"))
        need(result["status"] == "PASS_DECIMAL_PARSER_FILL44_AND_COMPLETE_PHYSICAL_REPLAY"
             and result["original_cases"] == 48 and result["implemented_cases"] == 44
             and result["held_cases"] == [36, 37, 38, 39]
             and result["fill_calls"] == 108 and result["full17_snapshots"] == 1480,
             "entire unmodified original fill44 execution and complete physical replay")
        need(inputs["sources"] == original_sources and result["build"] == native["build"] == current_build,
             "whole original retained producer and actual current image identity")
        need(len(native["cases"]) == 44 and [case["index"] for case in native["cases"]]
             == [index for index in range(48) if index not in (36, 37, 38, 39)]
             and all(case["all_original_alias_version_control_lifetime_predicates_checked"]
                     and case["whole_owner_fill_mutation_and_refusal_checked"]
                     and case["all_owners_reclaimed"] for case in native["cases"]),
             "every complete original supported case and all alias/Version/lifetime/Owner predicates")
        need(original_inventory(original_root) == original_sources
             and current_inventory() == selected_sources and bind_current(build_report, binary) == current_build,
             "all original/current code and entire selected build unchanged after execution and replay")
        need(original.a.reference.verify(reference)[0] == reference_report,
             "complete fixed48 semantic and historical installation-custody evidence unchanged")
        need("torch" not in sys.modules, "native gate and physical replay do not import Torch")
        report = dict(schema="heptatorch.native-extensions.inherited-fill44.v3",
            status="PASS_CURRENT1952_ORIGINAL_FILL44_AND_COMPLETE_PHYSICAL_REPLAY",
            native_sha256=NATIVE_SHA, source_sha256=SOURCE_SHA, functions=1952,
            original_matrix_sha256=MATRIX_SHA, original_source_inventory_sha256=ORIGINAL_INVENTORY_SHA,
            original_cases=48, implemented_cases=44, held_cases=[36, 37, 38, 39],
            fill_calls=108, full17_snapshots=1480, parsed=result["parsed"],
            decimal_scalar_fill_calls=result["decimal_scalar_fill_calls"],
            frames=result["frames"], owner_observations=result["owner_observations"], sessions=result["sessions"],
            owner_manifests=result["owner_manifests"], owner_blocks=result["owner_blocks"],
            original_report=identity(output / "original/report.json"),
            original_native_report=identity(output / "original/native-report.json"),
            original_reference_report=identity(reference / "report.json"),
            admission=identity(output / "admission.json"), original_build_admission_calls=admission_calls,
            original_python_source_edits=0, numerical_owner_case_predicates_rewritten=False,
            complete_original_alias_version_control_lifetime_predicates_preserved=True,
            complete_current_image_wire_and_owner_records_replayed=True,
            all_original_reference_custody_predicates_rechecked=True,
            original_reference_collected_again=False, current_private_prefix_scanned=False,
            prior_native_acceptance_transferred=False, native_executed=True, torch_executed=False,
            complete_original48_native_qualification=False, full_autograd=False,
            full_pytorch_rewrite_complete=False)
        save(output / "report.json", report)
        print(json.dumps(report, sort_keys=True))
    except BaseException:
        save(output / "failure.json", dict(status="FAIL_CURRENT1952_ORIGINAL_FILL44",
            traceback=traceback.format_exc(), complete=False, full_pytorch_rewrite_complete=False))
        raise



if __name__ == "__main__":
    main()
