#!/usr/bin/env python3
"""Run the original fill44 matrix and every physical replay on common1988."""
import argparse
import contextlib
import inspect
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import admission as a


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--repository", type=Path, default=a.ROOT)
    args = parser.parse_args()
    a.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
           "isolated original full fill44 gate and replay")
    root, binary, build_report, reference = (p.resolve(strict=True) for p in
                                            (args.repository, args.binary, args.build_report, args.reference))
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    report = dict(schema="heptatorch.common1988-regressions.fill44.v1", status="FAIL",
        old_historical_custody_wrapper_executed=False, prior_native_acceptance_inherited=False,
        complete_original48_native_qualification=False, full_pytorch_rewrite_complete=False)
    try:
        legacy = a.pinned(root, a.LEGACY, "common1988_original_fill_inventory")
        original_sources = legacy.original_inventory(root)
        selected_sources = a.current_inventory(root)
        a.retain(root, output / "current-producer", selected_sources)
        original = a.load(root / legacy.MATRIX, "common1988_unchanged_original_fill44_matrix", a.MATRIX_SHA)
        reference_module = original.a.reference
        current_build = a.bind(root, build_report, binary)
        fresh_report, rows = a.fresh_reference(root, reference, reference_module)
        original_functions = a.definitions(original)
        original_reference_functions = a.definitions(reference_module)
        original_bind = inspect.getsource(original.bind)
        original_verify = inspect.getsource(reference_module.verify)
        build_calls, reference_calls = [], []

        def selected_build(path, executable):
            a.need(Path(path).resolve(strict=True) == build_report
                   and Path(executable).resolve(strict=True) == binary, "original gate selects the declared current image")
            value = a.bind(root, path, executable)
            a.need(value == current_build, "whole current build unchanged at original admission boundary")
            build_calls.append(dict(report=str(build_report), binary=str(binary)))
            return value

        def selected_reference(directory):
            a.need(Path(directory).resolve(strict=True) == reference, "original gate selects the declared fresh reference")
            value, actual_rows = a.fresh_reference(root, directory, reference_module)
            a.need(value == fresh_report and actual_rows == rows, "entire fresh48 admission unchanged")
            reference_calls.append(str(reference))
            return value, actual_rows

        original.bind = selected_build
        reference_module.verify = selected_reference
        a.save(output / "admission.json", dict(
            dependencies_replaced=["matrix.bind", "matrix.a.reference.verify"],
            original_matrix=dict(path=legacy.MATRIX, sha256=a.MATRIX_SHA),
            original_source_inventory_sha256=legacy.ORIGINAL_INVENTORY_SHA,
            original_source_files=original_sources, current_sources=selected_sources,
            original_bind_source=original_bind, original_bind_sha256=a.sha(original_bind.encode()),
            original_reference_verify_source=original_verify,
            original_reference_verify_sha256=a.sha(original_verify.encode()),
            current_build=current_build, fresh_reference=fresh_report,
            original_python_source_edits=0, original_main_original42_and_replay_functions_unchanged=True,
            numerical_owner_case_predicates_rewritten=False,
            old_historical_custody_wrapper_executed=False,
            complete_original_population=48, native_cases=44, held_original_cases=[36, 37, 38, 39]))
        previous_argv = sys.argv
        sys.argv = [str(root / legacy.MATRIX), "--binary", str(binary), "--build-report", str(build_report),
                    "--reference", str(reference), "--output", str(output / "original")]
        try:
            with (output / "original.stdout").open("x") as stdout, (output / "original.stderr").open("x") as stderr:
                with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                    original.main()
        finally:
            sys.argv = previous_argv
        a.preserved(original, original_functions, ("bind",))
        a.preserved(reference_module, original_reference_functions, ("verify",))
        a.need(len(build_calls) == 2 and len(reference_calls) == 1,
               "two original build admissions and one original reference admission")
        a.need(a.read(output / "original.stderr") == b"", "whole original gate stderr empty")
        result = a.document(a.read(output / "original/report.json"))
        native = a.document(a.read(output / "original/native-report.json"))
        inputs = a.document(a.read(output / "original/inputs.json"))
        a.need(result["status"] == "PASS_DECIMAL_PARSER_FILL44_AND_COMPLETE_PHYSICAL_REPLAY"
               and result["original_cases"] == 48 and result["implemented_cases"] == 44
               and result["held_cases"] == [36, 37, 38, 39] and result["fill_calls"] == 108
               and result["full17_snapshots"] == 1480 and result["sessions"] == 45,
               "complete original fill44, parser session and physical replay denominators")
        a.need(inputs["sources"] == original_sources and result["build"] == native["build"] == current_build,
               "entire original retained producer and actual current image")
        a.need(len(native["cases"]) == 44 and [case["index"] for case in native["cases"]]
               == [i for i in range(48) if i not in (36, 37, 38, 39)]
               and all(case["all_original_alias_version_control_lifetime_predicates_checked"]
                       and case["whole_owner_fill_mutation_and_refusal_checked"]
                       and case["all_owners_reclaimed"] for case in native["cases"]),
               "every original case and complete alias, Version, lifetime, refusal and Owner predicates")
        a.need(legacy.original_inventory(root) == original_sources
               and a.current_inventory(root) == selected_sources
               and a.bind(root, build_report, binary) == current_build, "all original/current source and build inputs unchanged")
        a.recheck_retained(root, output / "current-producer", selected_sources)
        a.need(a.fresh_reference(root, reference, reference_module) == (fresh_report, rows),
               "whole fresh48 evidence unchanged after actual native execution and replay")
        a.need("torch" not in sys.modules, "native gate and physical replay never imported Torch")
        report.update(status="PASS_COMMON1988_ORIGINAL_FILL44_AND_COMPLETE_PHYSICAL_REPLAY",
            native_sha256=a.NATIVE_SHA, source_sha256=a.SOURCE_SHA, functions=1988,
            original_cases=48, implemented_cases=44, held_cases=[36, 37, 38, 39],
            fill_calls=108, full17_snapshots=1480, parsed=result["parsed"],
            decimal_scalar_fill_calls=result["decimal_scalar_fill_calls"],
            frames=result["frames"], owner_observations=result["owner_observations"],
            sessions=result["sessions"], owner_manifests=result["owner_manifests"], owner_blocks=result["owner_blocks"],
            original_report=a.identity(output / "original/report.json"),
            original_native_report=a.identity(output / "original/native-report.json"),
            admission=a.identity(output / "admission.json"), actual_build=current_build,
            actual_fresh_reference=fresh_report, build_admission_calls=build_calls,
            fresh_reference_admission_calls=reference_calls, original_python_source_edits=0,
            original_main_original42_and_all_numeric_owner_functions_preserved=True,
            complete_original_wire_and_owner_replay_executed=True,
            fresh48_actually_recollected=True, all_original48_observation_bytes_equal=True,
            native_executed=True, torch_imported=False)
    except BaseException as error:
        report.update(error_type=type(error).__name__, error=str(error), traceback=traceback.format_exc())
    finally:
        a.save(output / "report.json", report)
        print(json.dumps(dict(status=report["status"], report=str(output / "report.json")), sort_keys=True), flush=True)
    return 0 if report["status"] == "PASS_COMMON1988_ORIGINAL_FILL44_AND_COMPLETE_PHYSICAL_REPLAY" else 1


if __name__ == "__main__":
    raise SystemExit(main())
