#!/usr/bin/env python3
"""Execute all original906 graphs through all six physical57/217v2/221v2 orders."""
import argparse
import json
import sys
import traceback

import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_admission_path = HERE / "admission.py"
_admission_raw = _admission_path.read_bytes()
assert hashlib.sha256(_admission_raw).hexdigest() == "789145481d3cf592dbf01d14a7b01f2ed4542dc9e64c2f907c99bace7262005b"
_admission_spec = importlib.util.spec_from_file_location("f32_public_interop_complete_admission", _admission_path)
admission = importlib.util.module_from_spec(_admission_spec)
exec(compile(_admission_raw, str(_admission_path), "exec", dont_inherit=True, optimize=0), admission.__dict__)
assert _admission_path.read_bytes() == _admission_raw

routing = admission.load(HERE / "routing.py", "f32_public_interop_actual_routing",
                         "97f03e600af0b6a60a32ba1782c8e850aa90a8bc0819178af2631fb519a67988")
plan = routing.plan
original = routing.original
s, reader, cases = original.s, original.reader, original.cases


def sources(output):
    result = {}
    for path in admission.producer_paths():
        raw = path.read_bytes()
        relative = path.relative_to(ROOT).as_posix()
        target = output / "producer" / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
        result[relative] = s.sha(raw)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("runtime", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    admission.need(__debug__ and sys.flags.isolated and sys.flags.no_site
                   and sys.flags.dont_write_bytecode, "host Python -I -S -B with assertions")
    binary = args.runtime.resolve(strict=True)
    candidate = args.build_report.resolve(strict=True)
    reference_path = args.reference.resolve(strict=True)
    output = args.output.absolute()
    admission.need(output == output.resolve(), "canonical fresh matrix output")
    output.mkdir(parents=True, exist_ok=False)
    build = admission.bind(binary, candidate)
    recipes = plan.recipes()
    observations, reference = reader.read(reference_path, recipes)
    admission.need(len(observations) == plan.ORIGINAL_CASES
                   and reference["counts"] == dict(success=906, error=0,
                       backward_success=3624, backward_error=0),
                   "complete actual original906 reference; no modeled expectations")
    census = routing.predicate_census()
    report = dict(schema="heptatorch.f32-public-ad-v2.same-graph-native.v1", status="RUNNING",
        build=build, reference=reference, sources=sources(output),
        original_predicate_code_census=census, coverage=plan.coverage(),
        planned_cases=plan.NATIVE_CASES, cases=0, native_executed=False,
        actual_torch_comparison=True, actual_torch_graphs=plan.ORIGINAL_CASES,
        torch_executed_by_this_process=False, full_pytorch_rewrite_complete=False,
        original_function_bodies_modified=False, physical_response_projection_used=False, sessions=[])
    run = None
    try:
        with (output / "cases.jsonl").open("x") as stream:
            for session in plan.sessions():
                label = session["directory"]
                directory = output / label
                directory.mkdir()
                run = routing.Runner(binary, directory, owner_cas=True)
                report["native_executed"] = True
                for index in range(session["start"], session["stop"]):
                    row = recipes[index]
                    report["current_case"] = dict(id=row["id"], schedule=session["schedule"])
                    run.begin_case(row, session["schedule"])
                    item = original.execute(run, row, observations[index])
                    item["physical_interface_route"] = run.end_case()
                    item["entry_schedule"] = session["schedule"]
                    item["source_index"] = index
                    item["session"] = label
                    stream.write(reader.canonical(item) + "\n")
                    stream.flush()
                    report["cases"] += 1
                admission.need(len(run.route_finished) == session["stop"] - session["start"]
                               and run.route_active is None, "whole completed physical route census")
                admission.need(not run.route_protocol_migrations,
                               "no protocol control migration in any original numerical session")
                run.finish()
                report["sessions"].append(dict(**session, frames=run.calls,
                    owner_observations=run.owners, rollback_frames=run.rollbacks,
                    owner_storage=run.cas.report()))
                run = None
                print(reader.canonical(dict(completed=report["cases"], planned=plan.NATIVE_CASES,
                    session=label)), flush=True)
        directory = output / "original-controls"
        directory.mkdir()
        run = routing.Runner(binary, directory, owner_cas=True)
        report["controls"] = original.controls(run)
        admission.need(report["controls"] == plan.CONTROL_TOTALS
                       and not run.route_finished and run.route_active is None,
                       "all unchanged original protocol, unsupported-domain and late-rollback controls")
        admission.need(len(run.route_protocol_migrations) == 1,
                       "the original control session contains exactly one explicit current-version migration")
        report["protocol_control_migrations"] = [routing.validate_protocol_migration(
            run.route_protocol_migrations[0], directory)]
        report["protocol_control_migration_totals"] = plan.PROTOCOL_MIGRATION_TOTALS
        run.finish()
        report["sessions"].append(dict(directory="original-controls", frames=run.calls,
            owner_observations=run.owners, rollback_frames=run.rollbacks,
            owner_storage=run.cas.report()))
        run = None
        report["post_execution_build"] = admission.bind(binary, candidate)
        report["post_execution_predicate_code_census"] = routing.predicate_census()
        report["complete_build_equal_after_execution"] = report["post_execution_build"] == build
        report["complete_predicate_code_equal_after_execution"] = \
            report["post_execution_predicate_code_census"] == census
        admission.need(report["complete_build_equal_after_execution"]
                       and report["complete_predicate_code_equal_after_execution"],
                       "entire source, cold products and all original predicate CodeTypes unchanged")
        admission.need(all(s.sha((ROOT / name).read_bytes()) == value
                           for name, value in report["sources"].items()),
                       "every complete original and current producer byte remains unchanged")
        admission.need(reader.read(reference_path, recipes)[1] == reference,
                       "entire actual reference remains unchanged")
        admission.need(report["cases"] == plan.NATIVE_CASES
                       and len(report["sessions"]) == plan.TOTAL_SESSIONS,
                       "entire5436 matrix plus every original control session")
        for key in ("frames", "owner_observations", "rollback_frames"):
            report[key] = sum(item[key] for item in report["sessions"])
        report.update(status=plan.SUCCESS, backward_successes=plan.BACKWARDS,
            native_backward_calls_per_entry={str(entry): plan.BACKWARDS_PER_ENTRY for entry in plan.ENTRIES},
            every_original_numerical_and_owner_predicate_executed=True,
            all_inputs_unchanged=True, full_physical_replay_still_required=True)
        report.pop("current_case", None)
    except BaseException as exc:
        report.update(status="FAIL_F32_PUBLIC_V2_SAME_GRAPH_MATRIX",
            exception_type=type(exc).__name__, message=str(exc), traceback=traceback.format_exc())
        raise
    finally:
        if run is not None:
            try:
                run.finish()
            except BaseException as exc:
                report["finish_error"] = repr(exc)
        (output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2,
                                                     allow_nan=False) + "\n")
    print(reader.canonical({key: report[key] for key in
        ("status", "cases", "backward_successes", "frames", "owner_observations", "rollback_frames")}))


if __name__ == "__main__":
    main()
