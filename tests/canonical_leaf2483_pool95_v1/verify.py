#!/usr/bin/env python3
"""Independently bind the full95 worker, every original census and all evidence."""
import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def need(value, message):
    if not value:
        raise ValueError("complete original95 final qualification: " + message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "unoptimized isolated final reader")
    namespace = {"__file__": str(HERE / "qualify.py"), "__name__": "full95_final_runner"}
    exec(compile((HERE / "qualify.py").read_bytes(), str(HERE / "qualify.py"), "exec",
                 dont_inherit=True, optimize=0), namespace)
    import types
    runner = types.SimpleNamespace(**namespace)
    current, inputs, entry, plans = runner.dependencies()
    pool = runner.pool_module(current, inputs)
    inputs.bind(Path(__file__).resolve())
    root = args.root.resolve(strict=True)
    evidence = root / "evidence"
    output = evidence / "full95"

    def document(path):
        return json.loads(inputs.bind(path))

    source = document(evidence / "source-admission.json")
    need(source["status"] == "PASS_EXACT_ORIGINAL326_DRIVER_SOURCES",
         "same complete entry source admission plus every full95 source pin")
    expected_sources = {"tests/original35_full95_v1/" + name
                        for name in ("plan.py", "qualify.py", "check.py", "launch.py", "verify.py")}
    need(expected_sources <= set(source["files"]), "every actual full95 source was pinned before any construction")
    for relative, pin in source["files"].items():
        inputs.bind(ROOT / relative, pin["sha256"], pin["bytes"])
    current_source = document(evidence / "current-source-admission.json")
    source_reader = current.module(ROOT / "tests/canonical_leaf2483_original95_v1/sources.py", inputs)
    need(current_source == source_reader.check()
         and current_source["status"] == "PASS_COMPLETE_CANONICAL2483_ORIGINAL95_RECEIVING_SOURCES_ONLY",
         "complete original and current source/workflow inverses repeated independently")
    current_expected = {"tests/canonical_leaf2483_original95_v1/" + name
                        for name in ("plan.py", "qualify.py", "check.py", "launch.py", "verify.py")}
    need(current_expected <= set(current_source["files"]),
         "every current worker and reader was pinned before either cold build")
    for relative, pin in current_source["files"].items():
        inputs.bind(ROOT / relative, pin["sha256"], pin["bytes"])
    controls = document(evidence / "full95-source-controls/report.json")
    need(controls["status"] == "PASS_COMPLETE_ORIGINAL95_SOURCE_AND_REFERENCE_PLAN_ONLY"
         and controls["controls_executed"] == len(controls["controls"]) == 26
         and controls["negative_controls"] == 16
         and all(row["passed"] for row in controls["controls"])
         and controls["original_children"] == 95 and controls["original_numeric_input_values"] == 2706390
         and controls["all_inputs_unchanged"] is True
         and controls["native_executed"] is controls["Torch_executed"] is controls["compiler_executed"] is False,
         "complete actual plan/reference controls remain source-only")
    current_controls = document(evidence / "current-full95-source-controls/report.json")
    need(current_controls["status"] == controls["status"]
         and current_controls["controls_executed"] == len(current_controls["controls"]) == 26
         and current_controls["negative_controls"] == 16
         and all(row["passed"] for row in current_controls["controls"])
         and current_controls["original_children"] == 95
         and current_controls["original_numeric_input_values"] == 2706390
         and current_controls["all_inputs_unchanged"] is True
         and current_controls["native_executed"] is current_controls["Torch_executed"] is
             current_controls["compiler_executed"] is False,
         "all26 original full-matrix source controls repeated for the exact current receiver")
    for path, pin in current_controls["inputs"].items():
        inputs.bind(path, pin["sha256"], pin["bytes"], pin.get("mode"))
    new_source_reader = current.module(HERE / "sources.py", inputs, name="pool95_complete_source_reader")
    new_source = document(evidence / "pool95-source-admission.json")
    need(new_source == new_source_reader.check(),
         "complete new source and workflow inverses independently repeated")
    for relative, pin in new_source["files"].items():
        inputs.bind(ROOT / relative, pin["sha256"], pin["bytes"])
    pool_controls = document(evidence / "pool95-source-controls/report.json")
    need(pool_controls["status"] == "PASS_ORIGINAL95_AND_CURRENT_POOL_SOURCE_CONTROLS"
         and pool_controls["controls_executed"] == len(pool_controls["controls"]) == 28
         and pool_controls["negative_controls"] == 16
         and all(row["passed"] for row in pool_controls["controls"])
         and pool_controls["original_children"] == 95
         and pool_controls["original_numeric_input_values"] == 2706390
         and pool_controls["all_inputs_unchanged"] is True
         and pool_controls["native_executed"] is pool_controls["Torch_executed"] is
             pool_controls["compiler_executed"] is False,
         "all original26 source controls plus two complete current pool predicate controls")
    for path, pin in pool_controls["inputs"].items():
        inputs.bind(path, pin["sha256"], pin["bytes"], pin.get("mode"))
    preparation = entry.bind_preparation(root / "prepared/preparation.json", current, inputs)
    entries, qualified_entries, entry_output = runner.bind_entries(evidence / "entry326/report.json",
        evidence / "qualification.json", entry, current, inputs)
    actual = document(output / "report.json")
    need(actual["status"] == "PASS_CANONICAL2483_ORIGINAL95_CURRENT_POOL_AND_PHYSICAL_REPLAY"
         and actual["source_sha256"] == current.SOURCE and actual["native_sha256"] == current.IMAGE
         and actual["failures"] == [] and actual["complete_original47_48"] is True
         and actual["complete_physical_replay"] is actual["all_inputs_unchanged"] is True
         and actual["additional_actual_native_children"] == 93 and actual["reused_actual_entry_children"] == 2
         and actual["complete_original_children"] == 95 and actual["replay_native_children"] == 0
         and actual["original_numeric_input_values"] == 2706390
         and actual["original_numeric_groups"] == 59 and actual["original_boundary_cases"] == 28
         and actual["original_entry_groups"] == 2 and actual["original_allocation_controls"] == 6
         and actual["original_entry_requests"] == 326 and actual["original_entry_refusals"] == 199
         and actual["explicit_entry_successors"] == 127 and actual["native_child_EOFs"] == 190
         and actual["all_original_numerical_predicates_unchanged"] is actual["all_original_reference_bytes_retained"] is True
         and actual["old_native_PASS_transferred"] is actual["historical_reference_process_identity_inferred"] is False
         and actual["original35_qualified"] is actual["full_pytorch_rewrite_complete"] is False,
         "entire exact-image original95 matrix with every original count and scoped claim")
    need(actual["current_pool_profile_children"] == 93 and actual["original_power_of_two_profile_children"] == 2
         and actual["historical_pool_failure_reclassified"] is False
         and actual["all_original_resource_predicates_unchanged"] is
             actual["all_other_original_Owner_predicates_unchanged"] is True,
         "explicit pool-only successor profile and all preserved original predicates")
    built = current.bind_current(root / "application/cold-a", inputs, entry_output / "admission")
    need(pool.bind_allocator(root / "application/cold-a", inputs) == actual["current_pool_allocator"],
         "same complete actual runtime, image, owners and all eleven allocator-chain bodies")
    need(runner.ordinary(built) == actual["complete_current_build"] == entries["complete_current_build"],
         "complete cold construction identical for all95 and every required lifetime")
    before = document(evidence / "cold-build-before.json")
    after = document(evidence / "cold-build-full95-after.json")
    need(before == after == built["complete_current_admission"],
         "every source, tool, object, process and final ELF unchanged after complete original95")
    need(document(evidence / "private-dependencies-before.json")
         == document(evidence / "private-dependencies-full95-after.json"),
         "all selected private reference dependencies unchanged after complete original95")
    launch = current.module(HERE / "launch.py", inputs, name="full95_final_actual_worker_reader")
    worker = document(evidence / "full95-execution/qualification.json")
    proof = launch.read_execution(evidence / "full95-execution", output, inputs)
    need(worker["status"] == "PASS_COMPLETE_ORIGINAL95_ACTUAL_WORKER"
         and worker["failures"] == [] and worker["all_inputs_unchanged"] is True
         and worker["actual_worker"] == proof, "actual whole worker intent, executable, PID incarnation, streams and EOF")
    need(actual["entry_report"] == dict(path=str(evidence / "entry326/report.json"),
        sha256=runner.sha(inputs.bind(evidence / "entry326/report.json")),
        qualification_path=str(evidence / "qualification.json"),
        qualification_sha256=runner.sha(inputs.bind(evidence / "qualification.json"))),
        "exact same-workflow complete entry and companion gate identities")
    old_path = list(sys.path)
    sys.path.insert(0, str(ROOT / "tests"))
    subjects, children = {}, []
    try:
        for kind in ("f64", "half"):
            with entry.original_context(kind, preparation, current, inputs) as context:
                bridge, original_groups = runner.original_plan(kind, context, current, inputs)
                matrix = actual["matrices"][kind]
                need(matrix == document(output / kind / "matrix.json")
                     and matrix["status"] == "PASS_COMPLETE_ORIGINAL_MATRIX_AND_REPLAY"
                     and matrix["complete_physical_replay"] is True and matrix["replay_native_children"] == 0,
                     "complete identical retained original matrix")
                pure, derivation = plans.bind(kind, output / "original-plans", current, inputs)
                need(derivation == matrix["exact_original_plan_derivation"],
                     "whole unchanged original plan/census/replay predicate derivation")
                pure.original_census(matrix["actual"], context.old_run, original_groups, bridge)
                pure.original_final_census(matrix["actual"], matrix["children"])
                if kind == "f64":
                    pure.original_numeric_terminal(matrix["children"])
                jobs = pure.original_jobs(original_groups, context.reference, context.old_run, matrix["actual"])
                need(len(jobs) == len(matrix["children"]) == plans.SUBJECTS[kind]["children"],
                     "every actual original job and physical result")
                owner, owner_proof = current.owner(kind, context.source, entry_output / "observers", inputs)
                current_owner, pool_proof = pool.adapt(kind, owner, current, inputs, output / "current-owners")
                need(pool.source_controls(current_owner) == pool_controls["subjects"][kind]["current_pool_controls"],
                     "every positive and negative pool predicate control independently repeated")
                physical, physical_proof = current.readback(kind, entry_output / "observers", inputs)
                bound = physical.Bound(inputs)
                methods = runner.complete_methods(context, owner, physical, bound, pure)
                need(methods == matrix["original_method_bindings"]
                     and owner_proof == matrix["owner_identity_inverse"]
                     and physical_proof == matrix["physical_reader_identity_inverse"],
                     "all actual complete original callable sources and only declared current identity changes")
                need(runner.complete_methods(context, current_owner, physical, bound, pure)
                     == matrix["current_pool_method_bindings"]
                     and pool_proof == matrix["current_pool_owner_inverse"],
                     "every complete current-profile callable and whole Owner inverse independently verified")
                need(set(matrix["actual_evidence"]) == {row[1] for row in jobs},
                     "every original physical evidence directory")
                resource_controls = 0
                for (category, name, row, spec, wanted), replayed in zip(jobs, matrix["children"]):
                    pure.original_child_identity(category, spec, row)
                    folder = (entry_output / ("entry-" + kind) if category == "entry_groups" else output / kind / name)
                    retained = matrix["actual_evidence"][name]
                    need(retained["path"] == replayed["directory"] == str(folder)
                         and entry.inventory(folder) == retained["files"]
                         and document(folder / "report.json") == row,
                         "all original actual evidence bytes, modes, census and child report")
                    for relative, pin in retained["files"].items():
                        inputs.bind(folder / relative, pin["sha256"], pin["bytes"], pin["mode"])
                    receipt = document(folder / "raw/transport.json")
                    need(row["status"] == "PASS" and row["error"] is None and not row.get("EOF_error")
                         and row["native_started"] is True and receipt == row["transport"]
                         and receipt["status"] == "PASS" and receipt["exit_code"] == 0
                         and receipt["stdout_EOF"] is receipt["stderr_EOF"] is True
                         and receipt["forced_cleanup"] is False and receipt["errors"] == []
                         and receipt["actual_proc_exe_sha256"] == receipt["selected_native_sha256"] == current.IMAGE
                         and (receipt["pid"], receipt["start_ticks"], receipt["frames"]) ==
                             (replayed["pid"], replayed["start_ticks"], replayed["frames"])
                         and replayed["frames"] == row["frames"] and replayed["checks"] == len(row["checks"])
                         and replayed["category"] == category and replayed["name"] == row["name"]
                         and replayed["original_details"] == row["details"]
                         and replayed["complete_original_predicates_replayed"] is (category == "entry_groups")
                         and replayed["current_pool_owner_profile"] is (category != "entry_groups")
                         and replayed["all_other_original_predicates_replayed"] is replayed["all_blob_bytes_consumed"] is True
                         and replayed["replay_native_children"] == 0,
                         "same exact actual native child and complete unchanged original replay result")
                    if category == "entry_groups":
                        need(row == entries["entries"][kind]["actual"], "actual entry child is reused without synthetic relabeling")
                    if category == "allocation_controls":
                        need(row["details"]["actual_status_sequence"] == [3, 0]
                             and len(replayed["resource_readback"]["original_recorded_prlimit_sequence"]) == 4
                             and replayed["resource_readback"]["new_prlimit_or_proc_read_executed"] is False,
                             "complete original allocation failure, identical-request recovery and pure recorded resource replay")
                        resource_controls += 1
                    children.append(replayed)
                need(resource_controls == runner.COUNTS[kind][-1], "all original allocation controls retained")
                bound.recheck()
                subjects[kind] = dict(children=len(jobs), original_counts=list(runner.COUNTS[kind]),
                    original_input_values=plans.SUBJECTS[kind]["input_values"],
                    complete_original_census_reexecuted=True, complete_actual_callable_sources_rechecked=True,
                    complete_actual_evidence_unchanged=True, complete_original_reference_predicates_reexecuted=True)
        need(len(children) == len({row["pid"] for row in children}) ==
             len({(row["pid"], row["start_ticks"]) for row in children}) == 95,
             "complete95 distinct actual native children")
        for key in ("frames", "checks", "complete_snapshot_predicate_calls",
                    "tensor_public_storage_reconstructions", "owner_blobs"):
            need(sum(row[key] for row in children) == actual[key], "complete original physical denominator: " + key)
        for value in (controls, actual, worker):
            for spelling, pin in value["inputs"].items():
                inputs.bind(spelling, pin["sha256"], pin["bytes"], pin.get("mode"))
        inputs.recheck()
        need("torch" not in sys.modules, "final reader imports no reference runtime")
        result = dict(schema="heptatorch.canonical2483.original95-current-pool-qualified.v1",
            status="PASS_CANONICAL2483_ORIGINAL95_CURRENT_POOL_WITH_ALL_REQUIRED_LIFETIMES",
            source_sha256=current.SOURCE, native_sha256=current.IMAGE,
            original_children=95, new_numerical_boundary_allocation_children=93, actual_reused_entry_children=2,
            original_numeric_groups=59, original_boundary_cases=28, original_allocation_controls=6,
            original_numeric_input_values=2706390, original_entry_requests=326,
            original_entry_refusals=199, explicit_entry_successors=127,
            original_typed_detach_successors=3, original_data_alias_successors=3,
            required_original_view_companion_children=3, separate_fixed3_lifecycle_and_slot_children=5,
            actual_native_children=103, complete_physical_replay=True, replay_native_children=0,
            original_matrices=subjects, actual_worker=proof,
            frames=actual["frames"], checks=actual["checks"],
            complete_snapshot_predicate_calls=actual["complete_snapshot_predicate_calls"],
            tensor_public_storage_reconstructions=actual["tensor_public_storage_reconstructions"],
            owner_blobs=actual["owner_blobs"], native_child_EOFs=190,
            complete_original_source_reference_and_numerical_predicates=True,
            current_pool_allocator=actual["current_pool_allocator"],
            current_pool_profile_children=93, original_power_of_two_profile_children=2,
            all_other_original_Owner_and_resource_predicates_unchanged=True,
            historical_pool_failure_reclassified=False,
            every_cold_artifact_and_physical_input_unchanged=True, all_inputs_unchanged=True,
            historical_reference_process_identity_inferred=False, old_native_PASS_transferred=False,
            complete_original47_48=True, original35_qualified=False, full_pytorch_rewrite_complete=False,
            inputs=inputs.rows)
        runner.dump(args.output, result)
        print(json.dumps({key: result[key] for key in ("status", "original_children",
            "original_numeric_input_values", "original_entry_requests", "actual_native_children",
            "frames", "checks", "complete_physical_replay")}), flush=True)
    finally:
        sys.path[:] = old_path


if __name__ == "__main__":
    main()
