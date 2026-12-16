#!/usr/bin/env python3
"""Replay every physical request, raw response and complete Owner of the same-graph matrix."""
import argparse
import json
import sys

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

native = admission.load(HERE / "native.py", "f32_public_interop_native_predicates",
                        "80b0c26ffd16c6f4fbc3696a8aa1f31e4e2475e9c5553161a9c4f6fcd275707a")
routing, plan, original = native.routing, native.plan, native.original
s = native.s
inventory = routing.original_replay.inventory


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("native", "runtime", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    admission.need(__debug__ and sys.flags.isolated and sys.flags.no_site
                   and sys.flags.dont_write_bytecode, "host Python -I -S -B with assertions")
    root = args.native.resolve(strict=True)
    originals = inventory(root)
    report = json.loads((root / "report.json").read_bytes())
    admission.need(report["schema"] == "heptatorch.f32-public-ad-v2.same-graph-native.v1"
                   and report["status"] == plan.SUCCESS and report["native_executed"] is True
                   and report["actual_torch_comparison"] is True
                   and report["original_function_bodies_modified"] is False
                   and report["physical_response_projection_used"] is False,
                   "complete actual explicit-version2 matrix with unchanged original predicates")
    binary = args.runtime.resolve(strict=True)
    candidate = args.build_report.resolve(strict=True)
    reference_path = args.reference.resolve(strict=True)
    build = admission.bind(binary, candidate)
    admission.need(build == report["build"] == report["post_execution_build"],
                   "same complete acquire2440 source, exact ELF and both complete cold products")
    recipes = plan.recipes()
    observations, reference = native.reader.read(reference_path, recipes)
    admission.need(reference == report["reference"] and report["coverage"] == plan.coverage()
                   and report["cases"] == report["planned_cases"] == plan.NATIVE_CASES
                   and report["backward_successes"] == plan.BACKWARDS
                   and report["actual_torch_graphs"] == plan.ORIGINAL_CASES,
                   "complete fresh original906 observations and all5436 declared physical trajectories")
    census = routing.predicate_census()
    admission.need(census == report["original_predicate_code_census"]
                       == report["post_execution_predicate_code_census"]
                   and report["complete_build_equal_after_execution"] is True
                   and report["complete_predicate_code_equal_after_execution"] is True,
                   "every actual complete original callable CodeType")
    required = {path.relative_to(ROOT).as_posix() for path in admission.producer_paths()}
    admission.need(set(report["sources"]) == required, "complete current and original producer census")
    for relative, digest in report["sources"].items():
        raw = (root / "producer" / relative).read_bytes()
        admission.need(s.sha(raw) == digest and (ROOT / relative).read_bytes() == raw,
                       "retained complete actual producer equals the current admitted producer")
    planned = plan.sessions()
    expected_names = [row["directory"] for row in planned] + ["original-controls"]
    admission.need([row["directory"] for row in report["sessions"]] == expected_names
                   and len(report["sessions"]) == plan.TOTAL_SESSIONS,
                   "all175 complete original and matrix sessions in fixed order")
    records = routing.original_replay.json_lines(root / "cases.jsonl")
    admission.need(len(records) == plan.NATIVE_CASES, "every actual graph result has one complete record")
    sessions = []
    case_index = 0
    entry_backwards = {str(entry): 0 for entry in plan.ENTRIES}
    getter_entries = {str(entry): 0 for entry in plan.ENTRIES}
    for session, expected_session in zip(planned, report["sessions"][:-1]):
        admission.need(all(expected_session[key] == value for key, value in session.items()),
                       "exact original recipe interval and entry schedule for this process")
        run = routing.Replay(root / session["directory"], build)
        for index in range(session["start"], session["stop"]):
            run.begin_case(recipes[index], session["schedule"])
            actual = original.execute(run, recipes[index], observations[index])
            actual["physical_interface_route"] = run.end_case()
            actual["entry_schedule"] = session["schedule"]
            actual["source_index"] = index
            actual["session"] = session["directory"]
            admission.need(actual == records[case_index],
                           "all raw-owner, graph, gradient and numerical observations replay exactly")
            for row in actual["physical_interface_route"]["backward"]:
                entry_backwards[str(row["entry"])] += 1
            for row in actual["physical_interface_route"]["gradient_getters"]:
                for entry in row["entries"]:
                    getter_entries[str(entry)] += 1
            case_index += 1
        admission.need(run.route_active is None
                       and len(run.route_finished) == session["stop"] - session["start"],
                       "every original route was regenerated completely")
        admission.need(not run.route_protocol_migrations,
                       "no protocol-control migration in any complete replayed numerical session")
        actual_session = run.finish(expected_session)
        actual_session.update({key: value for key, value in session.items() if key != "directory"})
        sessions.append(actual_session)
        print(native.reader.canonical(dict(replayed=case_index, planned=plan.NATIVE_CASES,
            session=session["directory"])), flush=True)
    run = routing.Replay(root / "original-controls", build)
    controls = original.controls(run)
    admission.need(controls == report["controls"] == plan.CONTROL_TOTALS
                   and run.route_active is None and not run.route_finished,
                   "all unchanged original protocol and unsupported-domain controls replayed")
    admission.need(len(run.route_protocol_migrations) == 1
                   and type(report["protocol_control_migrations"]) is list
                   and len(report["protocol_control_migrations"]) == 1,
                   "one real two-frame migration in the entire original control process")
    migration = routing.validate_protocol_migration(run.route_protocol_migrations[0], root / "original-controls")
    admission.need(admission.canonical([migration]) == admission.canonical(report["protocol_control_migrations"])
                   and admission.canonical(report["protocol_control_migration_totals"]) ==
                       admission.canonical(plan.PROTOCOL_MIGRATION_TOTALS),
                   "all actual current-version physical frames and whole Owner witnesses replay exactly")
    sessions.append(run.finish(report["sessions"][-1]))
    admission.need(case_index == plan.NATIVE_CASES
                   and entry_backwards == report["native_backward_calls_per_entry"]
                       == {str(entry): plan.BACKWARDS_PER_ENTRY for entry in plan.ENTRIES},
                   "all21744 real backward requests and each declared public-entry denominator")
    for key in ("frames", "owner_observations", "rollback_frames"):
        admission.need(sum(row[key] for row in sessions) == report[key]
                       == sum(row[key] for row in report["sessions"]),
                       "all complete actual and replayed " + key)
    admission.need(inventory(root) == originals, "every original retained evidence byte unchanged")
    post_build = admission.bind(binary, candidate)
    post_census = routing.predicate_census()
    admission.need(post_build == build and post_census == census
                   and native.reader.read(reference_path, recipes)[1] == reference,
                   "all source, code, source/cold products and actual reference unchanged")
    args.output.mkdir(parents=True, exist_ok=False)
    result = dict(schema="heptatorch.f32-public-ad-v2.same-graph-physical-readback.v1",
        status=plan.REPLAY_SUCCESS, build=build, reference=reference, coverage=plan.coverage(),
        cases=case_index, backward_successes=plan.BACKWARDS, sessions=sessions,
        native_backward_calls_per_entry=entry_backwards, gradient_getter_calls_per_entry=getter_entries,
        original_report=native.reader.identity(root / "report.json"),
        original_inventory=originals, complete_original_files=len(originals),
        complete_original_bytes=sum(row["bytes"] for row in originals.values()),
        complete_owner_bytes_read=sum(row["complete_owner_bytes_read"] for row in sessions),
        original_predicate_code_census=census, post_execution_predicate_code_census=post_census,
        complete_build_equal_after_execution=post_build == build,
        complete_predicate_code_equal_after_execution=post_census == census, controls=controls,
        protocol_control_migrations=[migration], protocol_control_migration_totals=plan.PROTOCOL_MIGRATION_TOTALS,
        actual_torch_comparison=True, native_executed_by_reader=False, torch_executed_by_reader=False,
        original_evidence_modified=False, physical_response_projection_used=False,
        original_function_bodies_modified=False, all_inputs_unchanged=True,
        full_pytorch_rewrite_complete=False)
    for key in ("frames", "owner_observations", "rollback_frames"):
        result[key] = report[key]
    (args.output / "report.json").write_text(json.dumps(result, sort_keys=True, indent=2,
                                                     allow_nan=False) + "\n")
    print(native.reader.canonical({key: result[key] for key in
        ("status", "cases", "backward_successes", "frames", "owner_observations",
         "rollback_frames", "complete_owner_bytes_read")}))


if __name__ == "__main__":
    main()
