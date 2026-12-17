#!/usr/bin/env python3
"""Read every original typed3104 gate on the explicit positive-depth64 image with complete source, four-cold and private custody."""
import argparse
import ast
import collections
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
import traceback

FIX_HERE = Path(__file__).resolve().parent
HERE = FIX_HERE
ROOT = HERE.parents[1]
_path = HERE / "native.py"
_raw = _path.read_bytes()
if hashlib.sha256(_raw).hexdigest() != "d27a3b0f33492dd1d9b30ba76124260846e16c460ec1f728a72e897a7b91862d":
    raise ValueError("whole current typed3104 native producer")
_spec = importlib.util.spec_from_file_location("typed3104_complete_auxiliary_native", _path)
core_native = importlib.util.module_from_spec(_spec)
exec(compile(_raw, str(_path), "exec", dont_inherit=True, optimize=0), core_native.__dict__)
if _path.read_bytes() != _raw:
    raise ValueError("complete typed3104 native producer changed during import")
program = core_native.program
admission, need = program.admission, program.need
identity, canonical = core_native.identity, core_native.canonical
s, native, storage = program.s, program.original, program.original_replay.cas

STATUSES = {
    "native": "PASS_NATIVE_ACQUIRE2440_TYPED_TRIANGLE3104_COMPLETE_LIFETIMES",
    "replay": "PASS_COMPLETE_ACQUIRE2440_TYPED_TRIANGLE3104_PHYSICAL_READBACK",
    "negative-native": "PASS_NATIVE_TYPED2440_NONCONTIGUOUS_DIRECT4_ATOMIC_REFUSALS",
    "negative-replay": "PASS_COMPLETE_TYPED2440_NONCONTIGUOUS_DIRECT4_PHYSICAL_READBACK",
    "resources-native": "PASS_NATIVE_TYPED2440_RESOURCE12_COMPLETE_LIFETIMES",
    "resources-replay": "PASS_COMPLETE_TYPED2440_RESOURCE12_PHYSICAL_READBACK",
}


def inventory(root):
    result = {}
    for path in sorted(root.rglob("*")):
        need(not path.is_symlink(), "no redirected numerical or physical evidence path")
        if path.is_file():
            result[path.relative_to(root).as_posix()] = identity(path)
    return result


def bind_stream(path, expected, inputs):
    path = Path(path).resolve(strict=True)
    actual = identity(path)
    need(actual == expected and (str(path) not in inputs.rows or inputs.rows[str(path)] == actual),
         "all streamed file bytes and every repeated original identity match")
    inputs.rows[str(path)] = actual
    return actual


def bind_inventory(root, expected, inputs):
    actual = inventory(root)
    need(actual == expected, "every original replayed file and full input census still match")
    for name, fact in expected.items():
        path = (root / name).resolve(strict=True)
        need(path.is_relative_to(root), "bounded entire evidence path")
        bind_stream(path, fact, inputs)
    return dict(files=len(actual), bytes=sum(row["bytes"] for row in actual.values()),
                complete_inventory_sha256=admission.sha(canonical(actual).encode()))


def final_case_stream(directory, recipes, actual_rows, report):
    path = directory / "cases.jsonl"
    before = identity(path)
    total = collections.Counter()
    with path.open("rb") as stream:
        for index, (row, observed) in enumerate(zip(recipes, actual_rows, strict=True)):
            raw = stream.readline()
            need(raw and raw.endswith(b"\n"), "one complete retained original native result per actual reference")
            value = json.loads(raw)
            need(raw == (canonical(value) + "\n").encode()
                 and value["id"] == row["id"] and value["index"] == index
                 and value["session"] == "batch-" + format(index // 16, "04d")
                 and value["recipe_sha256"] == program.fixtures.digest(row)
                 and value["actual_reference_row_sha256"] == program.digest(observed)
                 and value["status"] == "PASS",
                 "full canonical native result and exact fresh actual reference row identity")
            need([phase["label"] for phase in value["phases"]] == program.fixtures.phase_names(row)
                 and len(value["phases"]) == 16
                 and value["all84_descriptor_words_and_all8_tables_checked"] is True
                 and value["all_public_and_private_tensor_owners_reclaimed"] is True
                 and value["all_actual_response_bytes_retained_without_projection"] is True,
                 "every original complete physical lifetime and actual public response obligation")
            total.update(value["counts"])
        need(stream.read() == b"", "no omitted or extra original native result")
    need(identity(path) == before and dict(sorted(total.items())) == report["counts"],
         "entire result bytes and all original count denominators match")
    return before


def supervise(suite, launch, reports, inputs, launcher, binary, candidate, reference):
    planned = launcher.stages(binary, candidate, reference, suite)
    need(len(planned) == len(launch["stages"]) == launch["planned_stages"] == 6,
         "all six original actual numerical/physical processes")
    records = {}
    for item, stage in zip(planned, launch["stages"], strict=True):
        name, file, args, timeout = item
        directory = suite / "processes" / name
        receipt = inputs.json(directory / "runner.json")
        full = [sys.executable, "-I", "-S", "-B", str(HERE / file), *args]
        need(stage["name"] == name and stage["argv"] == receipt["argv"] == full
             and stage["timeout_seconds"] == timeout and stage["actual_pid"] == receipt["pid"]
             and stage["actual_status"] == STATUSES[name]
             and stage["result"] == identity(suite / name / "report.json")
             and reports[name]["status"] == STATUSES[name],
             "actual original supervised entry, complete arguments, PID, status and whole result")
        need(admission.reference.completed(receipt, directory, inputs) == stage["receipt"],
             "every original process receipt, both EOFs, empty stderr and no unfinished descendant")
        records[name] = stage
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "candidate", "reference", "suite", "reference-custody", "reference-budget", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "unoptimized host Python -I -S -B")
    binary, candidate, reference, suite = [getattr(args, name).resolve(strict=True)
                                          for name in ("binary", "candidate", "reference", "suite")]
    inputs = admission.reference.Inputs()
    build = admission.bind(binary, candidate)
    census = program.predicate_census(program)
    entry = program.predicates.assert_actual_module(sys.modules[__name__])
    launch = inputs.json(suite / "report.json")
    need(launch["status"] == "PASS_SUPERVISED_COMPLETE_SCOPED_POSITIVE64_TYPED3104_AND_AUXILIARIES"
         and launch["build"] == launch["post_execution_build"] == build
         and launch["all_inputs_unchanged"] is True,
         "entire successful original source-bound six-stage native and physical execution")
    for path, fact in launch["complete_inputs"].items():
        bind_stream(path, fact, inputs)
    reports = {name:inputs.json(suite / name / "report.json") for name in STATUSES}
    for name, value in reports.items():
        need(value["status"] == STATUSES[name] and value["build"] == build,
             "each complete successful gate names the identical actual source, cold products and ELF")
    launcher = admission.load(FIX_HERE / "launch.py", "typed3104_entire_corrected_actual_launch_plan", "23aacbb649e60e1b555c1c8b73b0f4b08d192fc283bea8fb471773d43d3fd78b")
    source_fix = launcher.fix_source.bind(inputs)
    actual_launcher = program.predicates.assert_actual_module(launcher)
    actual_source_guard = program.predicates.assert_actual_module(launcher.fix_source)
    need(launch["launcher_source_fix"] == source_fix
         and launch["actual_launcher_entry"] == actual_launcher
         and launch["actual_launcher_source_guard"] == actual_source_guard
         and launch["original_failed_run"] == 49723453428
         and launch["original_failure_reclassified"] is False,
         "whole actual corrected launcher, live CodeTypes and complete original source inverses")
    page_fix = launcher.page_source.check(inputs)
    actual_page_guard = program.predicates.assert_actual_module(launcher.page_source)
    need(launch["initial_page_source_fix"] == page_fix["complete_original_initial_page_source"]
         and launch["actual_initial_page_source_guard"] == page_fix["complete_original_initial_page_guard_CodeTypes"]
         and launch["canonical_leaf_source_fix"] == page_fix["complete_original_canonical_source"]
         and launch["actual_canonical_leaf_source_guard"] == page_fix["complete_original_canonical_guard_CodeTypes"]
         and launch["scoped_positive64_source_fix"] == page_fix
         and launch["actual_scoped_positive64_source_guard"] == actual_page_guard
         and launch["scoped_positive64_failed_run"] == 49912204253
         and launch["scoped_positive64_failure_reclassified"] is False
         and launch["separate_parent88_and_boundary_controls_required"] is True
         and launch["canonical_leaf_failed_run"] == 49804650246
         and launch["canonical_leaf_diagnostic_run"] == 49854344872
         and launch["canonical_leaf_failure_reclassified"] is False
         and launch["initial_page_failed_run"] == 49744537836
         and launch["initial_page_failure_reclassified"] is False
         and launch["native_HIA_changed"] is True,
         "whole unused-first-page source correction and actual code graph are bound to this new execution")
    stage_receipts = supervise(suite, launch, reports, inputs, launcher, binary, candidate, reference)
    recipes = program.fixtures.cases()
    actual_rows, provenance = program.reader.read(reference, recipes)
    need(len(recipes) == len(actual_rows) == 3104, "entire actual raw16 reference population")
    native, replay = reports["native"], reports["replay"]
    need(native["cases"] == replay["cases"] == 3104
         and native["planned_sessions"] == replay["native_sessions"] == len(native["sessions"]) == 194
         and native["reference"] == replay["reference"] == provenance
         and native["post_execution_build"] == build
         and native["actual_predicates_before"] == native["actual_predicates_after"] ==
             replay["actual_predicates"] == census
         and native["actual_entry_predicates_before"] == native["actual_entry_predicates_after"] ==
             replay["original_native_entry_predicates"] == program.predicates.assert_actual_module(core_native)
         and native["population_sha256"] == replay["population_sha256"] == program.fixtures.digest(recipes)
         and native["coverage"] == replay["coverage"] == program.fixtures.coverage(recipes)
         and native["counts"] == replay["counts"],
         "every complete numerical, actual-source, actual-CodeType and original population predicate")
    need(native["native_executed"] is True and native["actual_Torch_compared"] is True
         and replay["all_complete_original_frames_and_Owners_consumed"] is True
         and replay["all_raw16_values_layouts_Versions_lifetimes_and_controls_replayed"] is True
         and replay["native_executed_by_reader"] is False
         and replay["actual_Torch_executed_by_reader"] is False
         and replay["original_evidence_modified"] is False,
         "actual native execution and complete pure physical replay retain their separate provenance")
    counts = native["counts"]
    need(counts["backwards"] == 24832 and counts["new_typed_backwards"] == 18624
         and counts["original221_backwards"] == 6208 and counts["lifetime_phases"] == 49664
         and counts["clears"] == 3104 and counts["gradients_published"] == 6208
         and counts["old_domain_refusals"] == 6208 and counts["original217_format_refusals"] == 3104
         and counts["format_and_output_view_refusals"] == 2910
         and counts["actual_owner_byte_corruptions"] == 102 and counts["observer_corruption_phases"] == 2,
         "all original complete mathematical, physical and refusal denominators")
    cases = final_case_stream(suite / "native", recipes, actual_rows, native)
    native_inventory = bind_inventory(suite / "native", replay["original_inventory"], inputs)
    need(replay["original_report"] == identity(suite / "native" / "report.json")
         and replay["complete_original_files"] == native_inventory["files"]
         and replay["complete_original_bytes"] == native_inventory["bytes"],
         "all original native files, complete byte population and retained report consumed")


    auxiliary = {}
    for family, count, expected_status in (
            ("negative", 4, "unsupported_direct_refusals"),
            ("resources", 12, "resource_allocation_failures")):
        old, readback = reports[family + "-native"], reports[family + "-replay"]
        need(old["cases"] == readback["cases"] == count
             and old["native_executed"] is True and readback["native_executed"] is False
             and readback["native_executed_by_reader"] is False
             and old["post_execution_build"] == readback["post_execution_build"] == build
             and old["population"] == readback["population"]
             and old["outcomes"] == readback["outcomes"]
             and old["sessions"] == readback["sessions"]
             and old["actual_predicates_before"] == old["actual_predicates_after"] ==
                 readback["actual_predicates_before"] == readback["actual_predicates_after"],
             "every complete auxiliary numerical/physical result, exact real child and actual predicate")
        filename = family + ".py"
        expected_sha = "52470dc690f41765dbd93ad114b9046b3652cebb862009c1a75a6b3a26a96aa3" if family == "negative" else "7f000c278f1ba18ba03fb3a1adb6f91bb4d9be3bc20c0b22f994b867ced8169f"
        module = admission.load(HERE / filename, "typed3104_complete_final_" + family, expected_sha)
        current_census = dict(program=module.program.predicate_census(module.program),
            core_native=module.program.predicates.assert_actual_module(module.core_native),
            **{family:module.program.predicates.assert_actual_module(module)})
        need(current_census == old["actual_predicates_before"],
             "all19 fields of every original actual auxiliary callable still equal complete source")
        if family == "negative":
            need(old["population"] == module.population()
                 and old["unsupported_domain_refusals"] == readback["unsupported_domain_refusals"] == 24
                 and old["late_rollbacks"] == readback["late_rollbacks"] == 12
                 and old["stale_permission_refusals"] == readback["stale_permission_refusals"] == 8
                 and old["complete_refusal_observer_derivation"] ==
                     readback["complete_refusal_observer_derivation"] == module.refusal_memory()[1]
                 and old["noncontiguous_direct_VJP_supported"] is False,
                 "complete unsupported direct-domain remains an explicit atomic refusal, not a claimed implementation")
        else:
            need(old["population"] == module.resource_population()
                 and old["reference"] == readback["reference"] == provenance
                 and old["allocation_failure_frames"] == readback["allocation_failure_frames"] == 96
                 and old["same_process_original_backward_recoveries"] ==
                     readback["same_process_original_backward_recoveries"] == 96
                 and old["complete_lifetime_phases"] == readback["complete_lifetime_phases"] == 192
                 and old["complete_execute_derivation"] ==
                     readback["complete_execute_derivation"] == module.execution_derivation()[1]
                 and old["all_original_limits_retained"] is True
                 and old["failed_frame_mmap_program_counter_claimed"] is False,
                 "all twelve actual20/128MiB sessions and96 complete VJP allocation rollback/recovery pairs")
        for field in ("frames", "owner_observations", "rollback_frames"):
            need(old[field] == readback[field], "complete original auxiliary frame and Owner populations")
        auxiliary[family] = dict(cases=count,
            complete_original_evidence=bind_inventory(suite / (family + "-native"), readback["original_files"], inputs),
            native_report=identity(suite / (family + "-native") / "report.json"),
            replay_report=identity(suite / (family + "-replay") / "report.json"),
            frames=old["frames"], owner_observations=old["owner_observations"],
            rollback_frames=old["rollback_frames"])

    custody = inputs.json(args.reference_custody.resolve(strict=True))
    need(custody["status"] == "PASS_COMPLETE_PRIVATE_ACTUAL_TYPED_TRIANGLE_LIFECYCLE3104_REFERENCE"
         and custody["cases"] == 3104 and custody["population_sha256"] == native["population_sha256"]
         and custody["counts"] == dict(success=3104, error=0, backward_success=24832, backward_error=0)
         and custody["reference"] == provenance
         and custody["actual_torch_collected_by_bound_producer"] is True
         and custody["all_complete_inputs_unchanged"] is True
         and custody["actual_torch_executed_by_reader"] is False
         and custody["native_executed_by_reader"] is False,
         "complete fresh actual reference, immutable official members, private process and full installation custody")
    for path, fact in custody["inputs"].items():
        bind_stream(path, fact, inputs)
    budget_path = args.reference_budget.resolve(strict=True)
    budget = inputs.json(budget_path)
    budget_reader = admission.load(
        ROOT / "tests/typed_triangle_reference_budget_v1/verify.py",
        "typed3104_complete_actual_reference_budget_reader",
        "100fb45487d92ad00f149a5f6de48a7d447a07d3a3dd37fda44c1dfefd2ba881")
    budget_code = program.predicates.assert_actual_module(budget_reader)
    actual_budget = budget_reader.bind(reference.parent, args.reference_custody.resolve(strict=True))
    need(actual_budget == budget
         and budget["status"] == "PASS_COMPLETE_TYPED3104_REFERENCE_HOST_BUDGET7200_READBACK"
         and budget["actual_timeout_seconds"] == 7200 and budget["cases"] == 3104
         and budget["reference"] == provenance
         and budget["all_inputs_unchanged"] is True
         and budget["original_reference_files_modified"] is budget["original_failed_run_reclassified"] is False,
         "complete actual7200 reference receipt, unchanged full public graph producer and original private custody")
    for path, fact in budget["complete_inputs"].items():
        bind_stream(path, fact, inputs)
    need(admission.bind(binary, candidate) == build
         and program.predicate_census(program) == census
         and program.predicates.assert_actual_module(sys.modules[__name__]) == entry
         and program.reader.read(reference, recipes)[1] == provenance
         and program.predicates.assert_actual_module(budget_reader) == budget_code,
         "all complete native/cold/source, real final CodeTypes and actual reference inputs unchanged")
    need(launcher.fix_source.bind(inputs) == source_fix
         and program.predicates.assert_actual_module(launcher) == actual_launcher
         and program.predicates.assert_actual_module(launcher.fix_source) == actual_source_guard,
         "every corrected launcher source and actual CodeType remains unchanged")
    need(launcher.page_source.check(inputs) == page_fix
         and program.predicates.assert_actual_module(launcher.page_source) == actual_page_guard,
         "whole corrected page source, original method controls and all current callable fields unchanged")
    complete = inputs.recheck()
    result = dict(schema="heptatorch.typed3104.scoped-positive64.complete-native-qualification.v1",
        status="PASS_COMPLETE_SCOPED_POSITIVE64_TYPED_TRIANGLE3104_NATIVE_PHYSICAL_AND_RESOURCE_SCOPE",
        build=build, cases=3104, native_sessions=194, counts=counts,
        actual_reference=provenance, complete_private_custody=identity(args.reference_custody),
        complete_actual_reference_budget=identity(budget_path), actual_reference_budget_predicates=budget_code,
        source_population_sha256=native["population_sha256"], coverage=native["coverage"],
        full_native_case_stream=cases, complete_native_inventory=native_inventory,
        complete_physical_Owner_bytes_read=replay["complete_owner_bytes_read"],
        native_frames=native["frames"], native_owner_observations=native["owner_observations"],
        native_rollback_frames=native["rollback_frames"],
        supervised_original_processes=stage_receipts, auxiliary=auxiliary,
        launcher_source_fix=source_fix, actual_launcher_entry=actual_launcher,
        actual_launcher_source_guard=actual_source_guard,
        initial_page_source_fix=page_fix["complete_original_initial_page_source"],
        actual_initial_page_source_guard=page_fix["complete_original_initial_page_guard_CodeTypes"],
        canonical_leaf_source_fix=page_fix["complete_original_canonical_source"],
        actual_canonical_leaf_source_guard=page_fix["complete_original_canonical_guard_CodeTypes"],
        scoped_positive64_source_fix=page_fix, actual_scoped_positive64_source_guard=actual_page_guard,
        scoped_positive64_failed_run=49912204253, scoped_positive64_failure_reclassified=False,
        separate_parent88_and_boundary_controls_required=True,
        separate_parent88_or_successor_boundary_qualification_claimed_here=False,
        initial_page_failed_run=49744537836, initial_page_failure_reclassified=False,
        native_HIA_changed=True,
        canonical_leaf_failed_run=49804650246, canonical_leaf_diagnostic_run=49854344872,
        canonical_leaf_failure_reclassified=False, public_qualification="HOLD",
        original_failed_run=49723453428, original_failure_reclassified=False,
        resource_sessions=12, resource_limits=[20 << 20, 128 << 20],
        resource_allocation_failures=96, resource_backward_recoveries=96,
        unsupported_noncontiguous_direct_sessions=4, unsupported_direct_VJP_still_open=True,
        actual_predicates=census, actual_final_entry_predicates=entry,
        complete_inputs=complete, all_inputs_unchanged=True,
        native_executed_by_reader=False, Torch_executed_by_reader=False,
        actual_native_and_fresh_Torch_and_full_physical_replay_bound=True,
        original_resource_and_other_native_populations_replaced=False,
        old_image_qualification_transferred=False, whole_pytorch_contract_qualified=False,
        full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    core_native.dump(args.output, result)
    print(canonical({key:result[key] for key in
        ("status", "cases", "native_sessions", "counts", "native_frames", "native_owner_observations",
         "native_rollback_frames", "resource_sessions", "resource_allocation_failures",
         "unsupported_noncontiguous_direct_sessions", "full_pytorch_rewrite_complete")}))


if __name__ == "__main__":
    main()
