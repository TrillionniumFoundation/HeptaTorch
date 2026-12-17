#!/usr/bin/env python3
"""Join two complete pure family verdicts only after full archive and ELF byte comparison."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREFIX = "runner-temp/hia-scoped-complete2487-binary-family/"
MEMBERS = {
    "final": PREFIX + "evidence/complete-binary-family-final.json",
    "execution": PREFIX + "evidence/binary-family/report.json",
    "preflight": PREFIX + "evidence/scoped-family-source-preflight.json",
    "production_transport": PREFIX + "evidence/production-transport/restoration.json",
    "cold_transport": PREFIX + "evidence/cold-transport/restoration.json",
    "binary": PREFIX + "candidate/cold-a/heptatorch",
    "cold2": PREFIX + "candidate/cold-b/heptatorch",
    "source": PREFIX + "candidate/composed/aggregate.hepta",
    "candidate": PREFIX + "candidate/candidate.json",
    "original_binary": PREFIX + "parent/cold-a/heptatorch",
    "original_cold2": PREFIX + "parent/cold-b/heptatorch",
    "original_source": PREFIX + "parent/composed/aggregate.hepta",
    "original_candidate": PREFIX + "parent/candidate.json",
}


def need(ok, reason):
    if not ok:
        raise AssertionError("complete binary-family join: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def encoded(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def read(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         "each selected join input is a direct independent ordinary file")
    raw = path.read_bytes()
    after = path.lstat()
    need(all(getattr(before, key) == getattr(after, key) for key in
         ("st_dev", "st_ino", "st_size", "st_mode", "st_nlink", "st_mtime_ns", "st_ctime_ns"))
         and len(raw) == before.st_size,
         "entire selected input unchanged through readback")
    return raw


def same_file_bytes(left, right):
    a, b = read(left), read(right)
    need(a == b, "every actual ELF or complete HIA source byte agrees, not only its digest")
    return identity(a)


def load(path, name):
    specification = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(module)
    return module


def family(dtype, inspection_path, current_preflight):
    inspection_raw = read(inspection_path)
    report = json.loads(inspection_raw)
    need(report["schema"] == "heptatorch.scoped-complete2487.binary-family-archive-inspection.v1"
         and report["status"] == "PASS_COMPLETE_BINARY_FAMILY_ARCHIVE_PURE_INSPECTION"
         and report["purpose"] == "join-pure-readback"
         and report["every_archive_member_verified"] and report["whole_zip_and_tar_identity_verified"]
         and not report["native_executed"] and not report["actual_Torch_executed"]
         and report["current_restored_files"] == {}
         and set(report["complete_selected_pure_payloads"]) == set(MEMBERS.values())
         and report["producer"]["repository"] == os.environ["GITHUB_REPOSITORY"]
         and report["producer"]["run_id"] == int(os.environ["GITHUB_RUN_ID"])
         and report["producer"]["head_sha"] == os.environ["GITHUB_SHA"],
         "one complete finalized family artifact from this exact workflow run was purely inspected")
    selected, raw_inputs = {}, {}
    for key, name in MEMBERS.items():
        row = report["complete_selected_pure_payloads"][name]
        path = Path(row["path"])
        need(path.resolve(strict=True) == path and path.is_relative_to(inspection_path.parent / "selected")
             and path.relative_to(inspection_path.parent / "selected").as_posix() == name,
             "each selected pure payload has its exact retained archive name")
        raw = read(path)
        archived = report["complete_original_member_inventory"][name]
        need(identity(raw) == {item: row[item] for item in ("bytes", "sha256")}
             and archived["kind"] == "file" and "hardlink_to" not in archived
             and archived["size"] == len(raw) and archived["sha256"] == identity(raw)["sha256"]
             and int(archived["mode"], 8) == row["original_mode"],
             "every selected complete file remains bound to its verified complete archive member")
        selected[key], raw_inputs[key] = path, raw
    final = json.loads(raw_inputs["final"])
    execution = json.loads(raw_inputs["execution"])
    preflight = json.loads(raw_inputs["preflight"])
    production = json.loads(raw_inputs["production_transport"])
    cold_transport = json.loads(raw_inputs["cold_transport"])
    candidate = json.loads(raw_inputs["candidate"])
    original_candidate = json.loads(raw_inputs["original_candidate"])
    labels = {kind + "-" + dtype + "-binary" + suffix for kind, suffix in (
        ("reference", ""), ("native", ""), ("replay", ""),
        ("reference", "-huge"), ("native", "-geometry"), ("compare", "-huge"))}
    all_labels = labels | {"private-before", "private-after"}
    need(final["schema"] == "heptatorch.scoped-complete2487.binary-family-final-readback.v1"
         and final["status"] == "PASS_COMPLETE_SELECTED_SCOPED2487_BINARY_FAMILY_WITH_ALL_CUSTODY"
         and final["profile"] == "scoped-complete2487-v1" and final["functions"] == 2487
         and final["dtype"] == dtype and not final["other_family_executed_here"]
         and final["qualification_scope"] == "complete_selected_original_binary_family_only"
         and final["finite_binary_populations_qualified"]
         and final["complete_original_stage_acceptance_reconstructed"]
         and set(final["supervised_processes"]) == all_labels
         and final["supervised_process_count"] == 8 and final["complete_binary_stage_count"] == 6
         and final["actual_native_stage_count"] == 2 and final["complete_private_reference_gates"] == 2
         and final["native_input_pairs"] == final["fresh_reference_input_pairs"] == 2559
         and final["fresh_reference_input_cases"] == 2565
         and final["binary_matrix_calls"] == 7677 and final["original_geometry_cases"] == 7
         and final["fresh_huge_empty_cases"] == 6 and final["geometry_operator_actions"] == 18
         and final["native_input_construction_refusals"] == final["matching_reference_input_construction_refusals"] == 1
         and final["actual_native_child_processes"] == 83
         and final["actual_allocation_failures"] == final["same_process_recovery_results"] == 3
         and final["actual_resource_limit_bytes"] == 56 << 20
         and final["original_I64_matrix_and_nonmain_Owner_bodies_preserved"]
         and final["every_original_main_frame_and_archived_Owner_replayed"]
         and final["huge_empty_receipt_comparisons_completed"]
         and final["Int32_C_empty_boundary_matched_actual_Torch"] == (dtype == "int32")
         and final["I64_B_C_original_contract_verified"] == (dtype == "i64")
         and final["original_I64_geometry_expectations_modified"]
         and final["Int32_empty_byte2pow63_result_domain_extended"]
         and final["full_binary_compatibility_contract"] == "HOLD",
         "the entire selected original numerical, geometry, Owner and resource population passed final readback")
    need(all(final[key] is False for key in (
        "runtime_qualified", "huge_empty_native_domain_gaps_retained", "default_layout_compatibility_universal",
        "geometry_transport_independently_replayed_here", "old_parent_numerical_qualification_transferred",
        "complete_86_stage_qualification_executed_here", "prior_unary_and_triangle_numeric_gates_executed_here",
        "native_executed_in_this_reader", "actual_Torch_executed_in_this_reader",
        "general_dtype_promotion_qualified", "general_autograd_qualified", "full_pytorch_rewrite_complete")),
        "the pure selected-family report keeps every original unqualified scope explicit")
    need(execution["schema"] == "heptatorch.scoped-complete2487.binary-family-execution.v1"
         and execution["status"] == "PASS_COMPLETE_SCOPED2487_BINARY_FAMILY_WITH_PRIVATE_AND_COLD_CUSTODY"
         and execution["dtype"] == dtype and execution["native_executed"]
         and execution["native_execution_attempted"] and execution["all_required_gates_completed"]
         and not execution["failures"] and not execution["other_family_executed_here"]
         and set(execution["gates"]) == set(execution["processes"]) == all_labels
         and final["original_execution_report"] == identity(raw_inputs["execution"])
         and final["full_receiving_build"] == execution["complete_current_build"]
         and final["complete_source_and_cold_admission"] == execution["source_and_reader_inverse"]
         and final["cold_pair"] == execution["cold_pair"]
         and final["driver_source_inverse"] == execution["whole_driver_derivation"]
         and final["complete_actual_population_code"] == execution["complete_actual_population_code"],
         "final complete pure verdict binds the actual complete family production report")
    need(encoded(preflight) == encoded(current_preflight) == encoded(final["complete_source_preflight"])
         == encoded(execution["family_source_preflight"])
         and final["complete_actual_family_source_preflight"] == identity(raw_inputs["preflight"]),
         "all complete family sources and live CodeTypes remain identical at production, readback and join")
    for receipt, purpose in ((production, "pure-final-readback"), (cold_transport, "native-family-production")):
        need(receipt["schema"] == "heptatorch.scoped-complete2487.binary-family-restoration.v1"
             and receipt["status"] == "PASS_COMPLETE_BINARY_FAMILY_EVIDENCE_RESTORED"
             and receipt["purpose"] == purpose and receipt["every_archive_member_verified"]
             and receipt["whole_zip_and_tar_identity_verified"]
             and receipt["all_file_bytes_modes_and_link_targets_preserved"]
             and receipt["all_original_absolute_roots_preserved"]
             and receipt["producer"]["repository"] == os.environ["GITHUB_REPOSITORY"]
             and receipt["producer"]["run_id"] == int(os.environ["GITHUB_RUN_ID"])
             and receipt["producer"]["head_sha"] == os.environ["GITHUB_SHA"]
             and not receipt["native_executed"] and not receipt["actual_Torch_executed"],
             "both prior full cold and full production artifacts have exact current-run restoration custody")
    custody = final["complete_restoration_custody"]
    need(final["whole_private_census_unchanged"]
         and final["complete_historical_private_census_before_and_after_equal"]
         and final["original_historical_physical_identity_not_relabelled_as_current"]
         and custody["complete_restoration_receipt"] == identity(raw_inputs["production_transport"])
         and custody["historical_before_equals_after"]
         and custody["all_original_private_bytes_and_modes_preserved"]
         and custody["all_original_historical_physical_fields_preserved_without_relabelling"]
         and custody["actual_current_private_census_callable_used_unchanged"]
         and custody["all_current_private_inodes_distinct_and_publicly_independent"]
         and custody["no_original_copied_manifest_file_modified"]
         and not custody["native_executed"] and not custody["actual_Torch_executed"],
         "historical production physical custody and current restored physical custody remain separate")
    expected_parent = {
        "bytes": 7743997, "sha256": "a1ecae31e33faca0edbc76ae2b54387c36ba1f007e372f7ab8aabd20e299cffc"}
    expected_candidate = {
        "bytes": 7744000, "sha256": "b6543b6043f44b97b71e84083157fb29efaece0cbc5125161828adf0442ff304"}
    for side, row, expected_source in (
            ("parent", original_candidate, expected_parent),
            ("candidate", candidate, expected_candidate)):
        need(row["schema"] == "heptatorch.scoped-complete2487.cold-build.v1"
             and row["status"] == "PASS_COMPLETE_SCOPED2487_SIDE_TWO_COLD_BUILDS_ONLY"
             and row["profile"] == "scoped-complete2487-v1"
             and row["selected_parent_profile"] == "2487" and row["side"] == side
             and row["functions"] == row["parent_functions"] == 2487
             and row["source"] == expected_source
             and row["original_source"] == expected_parent
             and row["candidate_source"] == expected_candidate
             and row["complete_object_count"] == 44 and row["native_tool_processes"] == 90
             and row["all_inputs_unchanged"] and row["complete_objects_and_native_reproduced"]
             and row["complete_original_portable_source_object_stack_and_process_predicates_executed"]
             and len(row["cold_builds"]) == 2 and len(row["processes"]) == 4
             and row["public_qualification"] == "HOLD"
             and row["native_runtime_executed"] is False and row["actual_Torch_executed"] is False
             and row["historical_runtime_or_objects_reused"] is False
             and row["numerical_qualification_transferred"] is False and row["runtime_qualified"] is False,
             "each entire guarded parent/candidate retains all original cold predicates without a predicted native identity")
    admission = final["complete_source_and_cold_admission"]
    original_native = same_file_bytes(selected["original_binary"], selected["original_cold2"])
    original_source = identity(raw_inputs["original_source"])
    need(admission["schema"] == "heptatorch.scoped-complete2487.binary.complete-four-cold-admission.v1"
         and admission["original_cold_images"] == admission["repaired_cold_images"] == 2
         and admission["complete_cold_images"] == 4
         and admission["original_native_tool_processes"] == admission["repaired_native_tool_processes"] == 90
         and admission["complete_native_tool_processes"] == 180
         and admission["original_native_identity"] == original_native == original_candidate["native"]
         and original_source == original_candidate["source"] == candidate["original_source"]
         and original_native == admission["complete_guarded_parent_build"]["artifacts"]["heptatorch"]
         and original_source["sha256"] == admission["complete_guarded_parent_build"]["source_sha256"]
         and original_candidate["complete_source_proof"] == candidate["complete_source_proof"] ==
             admission["complete_scoped_complete2487_source"]
         and identity(raw_inputs["original_candidate"]) == admission["complete_parent_candidate"]
         and identity(raw_inputs["candidate"]) == admission["complete_current_candidate"]
         and candidate["native"] == admission["repaired_native_identity"]
         and admission["complete_guarded_parent_cold_pair"]["compared_files"] == 138
         and all(pair[key] is True for pair in (
                 final["cold_pair"], admission["complete_guarded_parent_cold_pair"])
             for key in ("actual_artifacts_compared_byte_for_byte",
                         "shared_artifact_inodes_rejected", "receipts_independently_bound"))
         and admission["all_original_numeric_Owner_error_resource_predicates_preserved"] is True
         and admission["every_complete_native_object_and_ELF_recompared"] is True
         and admission["every_original_artifact_and_cold_predicate_reexecuted"] is True
         and admission["new_native_identity_predicted"] is False
         and admission["original_failure_reclassified"] is False
         and admission["original_numerical_qualification_transferred"] is False,
         "all four fresh guarded parent/candidate images and complete source proofs remain distinct and fully admitted")
    binding = load(ROOT / "tests/scoped_complete2487_binary_v1/binding.py", "guarded_binary_join_complete_paired_receipts")
    producer_physical = final["complete_producer_physical_admissions"]
    reader_physical = final["complete_reader_physical_admissions"]
    content = admission["complete_paired_build_admission_content"]
    need(type(producer_physical) is dict and set(producer_physical) == {"before", "after"}
         and type(reader_physical) is dict and set(reader_physical) == {"before", "after"}
         and producer_physical == execution["complete_paired_physical_admissions"]
         and execution["complete_physical_admission_custody_before_and_after"] is True
         and producer_physical["before"] == producer_physical["after"]
         and reader_physical["before"] == reader_physical["after"]
         and final["complete_local_physical_admissions_retained"] is True
         and final["physical_stat_fields_not_compared_across_restored_hosts"] is True
         and final["complete_paired_build_admission_content"] == content
         and all(binding.paired_content_receipt(value) == content
                 for endpoints in (producer_physical, reader_physical) for value in endpoints.values())
         and content["sides"]["candidate"]["source"] == candidate["source"]
         and content["sides"]["candidate"]["native"] == candidate["native"]
         and content["sides"]["parent"]["source"] == original_candidate["source"]
         and content["sides"]["parent"]["native"] == original_candidate["native"]
         and content["complete_objects_read"] == 176
         and content["native_compile_link_processes"] == 180
         and content["unchanged_source_and_object_units"] == 42
         and content["changed_source_and_object_units"] == ["scope_complete2487_02", "scope_complete2487_13"]
         and admission["physical_receipt_retained_separately"] is True
         and admission["projected_field"] == "complete_input_bindings.<absolute-path>.stat"
         and admission["projected_stat_keys"] ==
             sorted(("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink"))
         and admission["content_and_mode_of_every_shared_input_and_cold_file_preserved"] is True
         and admission["every_local_before_after_stat_predicate_reexecuted"] is True,
         "complete producer/current-host receipts retained, same-host physical equality and exact cross-host content/mode join")
    native = same_file_bytes(selected["binary"], selected["cold2"])
    need(native == final["native"] == final["full_receiving_build"]["artifacts"]["heptatorch"]
         and native["sha256"] == execution["native_sha256"]
         and identity(raw_inputs["source"])["sha256"] == final["source_sha256"] == execution["source_sha256"],
         "complete final HIA and both cold ELFs are exactly the ones admitted by both real native populations")
    need(set(final["complete_final_main_raw_replays"]) == set(final["complete_final_huge_receipt_comparisons"]) == {dtype}
         and set(final["complete_final_pure_entry_receipts"]) == {dtype + ":replay", dtype + ":huge-comparison"}
         and set(final["complete_original_entry_receipts"]) ==
             {dtype + ":" + kind for kind in ("native", "replay", "geometry", "huge-comparison")},
         "both entire original pure entry mains and all four native/readback receipts retained")
    private = {path: {key: row[key] for key in ("bytes", "sha256", "mode")}
               for path, row in custody["original_historical_private_population"].items()}
    need(len(private) == final["private_reference_files"] > 12567,
         "the complete original private interpreter, support and Torch file population")
    return dict(inspection=report, inspection_identity=identity(inspection_raw), final=final,
        final_identity=identity(raw_inputs["final"]), execution_identity=identity(raw_inputs["execution"]),
        native=native, original_native=original_native, original_source=original_source,
        private_byte_population=private, selected=selected,
        cold_transport=cold_transport, production_transport=production)


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "pure asserted unoptimized Python -I -S -B join")
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("int32-inspection", "i64-inspection", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(not args.output.exists(), "fresh complete two-family verdict")
    checker = load(HERE / "check.py", "complete_binary_family_join_source_checker")
    preflight = checker.check()
    families = {dtype: family(dtype, path.resolve(strict=True), preflight) for dtype, path in (
        ("int32", args.int32_inspection), ("i64", args.i64_inspection))}
    left, right = families["int32"], families["i64"]
    native = same_file_bytes(left["selected"]["binary"], right["selected"]["binary"])
    source = same_file_bytes(left["selected"]["source"], right["selected"]["source"])
    original_native = same_file_bytes(left["selected"]["original_binary"], right["selected"]["original_binary"])
    original_source = same_file_bytes(left["selected"]["original_source"], right["selected"]["original_source"])
    for key in ("full_receiving_build", "complete_source_and_cold_admission", "cold_pair",
                "driver_source_inverse", "complete_source_preflight", "complete_actual_population_code",
                "current_constructor_policy", "empty_layout_contract_migration",
                "complete_paired_build_admission_content"):
        need(encoded(left["final"][key]) == encoded(right["final"][key]),
             "both independently executed families share the entire same admitted image and source policy: " + key)
    for key in ("producer", "complete_artifact", "complete_archive", "complete_manifest"):
        need(left["cold_transport"][key] == right["cold_transport"][key],
             "both family jobs restore the exact same independently built complete cold artifact")
    need(left["inspection"]["producer"]["artifact_id"] != right["inspection"]["producer"]["artifact_id"]
         and left["production_transport"]["producer"]["artifact_id"] != right["production_transport"]["producer"]["artifact_id"]
         and left["private_byte_population"] == right["private_byte_population"],
         "separate original family executions used all identical private oracle file bytes and modes")
    need(encoded(checker.check()) == encoded(preflight), "all complete source and workflow producers unchanged at final join")
    result = dict(schema="heptatorch.scoped-complete2487.binary-complete-two-family-archive-join.v1",
        status="PASS_COMPLETE_SCOPED2487_INT32_AND_I64_BINARY_FAMILIES_WITH_FULL_PURE_READBACK",
        profile="scoped-complete2487-v1", functions=2487, native=native, source=source,
        original_native=original_native, original_source=original_source,
        original_cold_images=2, repaired_cold_images=2, complete_fresh_cold_images=4,
        complete_native_compiler_linker_children=180, new_native_identity_predicted=False,
        family_evidence={dtype: dict(
            final=row["final_identity"], execution=row["execution_identity"],
            complete_inspection=row["inspection_identity"],
            pure_artifact=row["inspection"]["producer"],
            complete_pure_artifact=row["inspection"]["complete_artifact"],
            complete_production_artifact=row["production_transport"]["producer"],
            complete_production_zip=row["production_transport"]["complete_artifact"],
            complete_cold_artifact=row["cold_transport"]["producer"],
            complete_cold_zip=row["cold_transport"]["complete_artifact"],
            complete_producer_physical_admissions=row["final"]["complete_producer_physical_admissions"],
            complete_reader_physical_admissions=row["final"]["complete_reader_physical_admissions"],
            complete_paired_build_admission_content=row["final"]["complete_paired_build_admission_content"])
            for dtype, row in families.items()},
        source_preflight=preflight, complete_full_ELF_bytes_equal=True,
        complete_full_HIA_bytes_equal=True, all_four_cold_ELF_copies_byte_equal=True,
        all_four_original_cold_ELF_copies_byte_equal=True, all_eight_selected_ELF_copies_compared=True,
        original_and_repaired_ELF_identities_not_conflated=True,
        one_full_original_cold_build_artifact_used_for_both_families=True,
        entire_private_oracle_byte_and_mode_population_equal=True,
        distinct_original_and_restored_physical_inodes_not_conflated=True,
        complete_producer_and_reader_physical_admissions_retained=True,
        every_same_host_before_after_stat_predicate_retained=True,
        cross_host_equality_is_complete_enumerated_content_and_mode=True,
        complete_original_binary_stages=12, complete_private_before_after_gates=4,
        actual_native_population_stages=4, actual_native_child_processes=166,
        native_input_pairs=5118, fresh_reference_input_pairs=5118, fresh_reference_input_cases=5130,
        binary_matrix_calls=15354, original_geometry_cases=14, fresh_huge_empty_cases=12,
        geometry_operator_actions=36, native_input_construction_refusals=2,
        matching_reference_input_construction_refusals=2,
        actual_allocation_failures=6, same_process_recovery_results=6,
        actual_resource_limit_bytes=56 << 20, entire_final_original_pure_entry_mains=4,
        all_original_numerical_Owner_resource_and_private_predicates_preserved=True,
        original240min_cancellation_not_reclassified=True,
        finite_binary_populations_qualified=True, full_binary_compatibility_contract="HOLD",
        default_layout_compatibility_universal=False, general_dtype_promotion_qualified=False,
        general_autograd_qualified=False, complete_86_stage_qualification_transferred=False,
        other_parent_numerical_qualification_transferred=False, runtime_qualified=False,
        native_executed_by_join=False, actual_Torch_executed_by_join=False,
        full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        json.dump(result, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({key: result[key] for key in (
        "status", "profile", "functions", "native", "source", "native_input_pairs", "binary_matrix_calls",
        "actual_native_child_processes", "actual_allocation_failures", "same_process_recovery_results",
        "native_executed_by_join", "actual_Torch_executed_by_join")}, sort_keys=True))


if __name__ == "__main__":
    main()
