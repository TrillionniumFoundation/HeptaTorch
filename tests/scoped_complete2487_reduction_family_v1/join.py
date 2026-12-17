#!/usr/bin/env python3
"""Join all four complete reduction families after full archive, cold ELF and HIA byte comparison."""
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
PREFIX = "runner-temp/hia-scoped-complete2487-reduction-family/"
MEMBERS = {
    "final": PREFIX + "evidence/complete-reduction-family-final.json",
    "execution": PREFIX + "evidence/reduction-family/report.json",
    "preflight": PREFIX + "evidence/scoped-family-source-preflight.json",
    "production_transport": PREFIX + "evidence/production-transport/restoration.json",
    "cold_transport": PREFIX + "evidence/cold-transport/restoration.json",
    "binary": PREFIX + "candidate/cold-a/heptatorch",
    "cold2": PREFIX + "candidate/cold-b/heptatorch",
    "source": PREFIX + "candidate/composed/aggregate.hepta",
    "candidate": PREFIX + "candidate/candidate.json",
    "original_binary": PREFIX + "parent/cold-a/heptatorch",
    "original_cold2": PREFIX + "parent/cold-b/heptatorch",
    "original_source": PREFIX + "parent/composed/parent.hepta",
    "original_candidate": PREFIX + "parent/candidate.json",
}
FAMILIES = {
    "all": dict(label="i64-reduce-all", extra=None, stages=3, native_stages=1,
        cases=1263, calls=5052, processes=41, i64_failures=0, int32_failures=0,
        recoveries=0, semantic_controls=0, pure_replays=("all:replay",)),
    "dim": dict(label="i64-reduce-dim", extra="resources", stages=5, native_stages=2,
        cases=1334, calls=108368, processes=44, i64_failures=16, int32_failures=0,
        recoveries=64, semantic_controls=0, pure_replays=("dim:replay", "dim:resources-replay")),
    "multi": dict(label="i64-reduce-multi", extra="controls", stages=5, native_stages=2,
        cases=489, calls=47694, processes=491, i64_failures=2, int32_failures=0,
        recoveries=1, semantic_controls=0, pure_replays=("multi:replay", "multi:controls-replay")),
    "int32": dict(label="int32-reduction", extra="resources", stages=5, native_stages=2,
        cases=3086, calls=325275, processes=100, i64_failures=0, int32_failures=56,
        recoveries=256, semantic_controls=24, pure_replays=("int32:native", "int32:resources")),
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


def family(family_name, inspection_path, current_preflight):
    need(family_name in FAMILIES, "one exact complete original reduction family")
    spec = FAMILIES[family_name]
    inspection_raw = read(inspection_path)
    report = json.loads(inspection_raw)
    need(report["schema"] == "heptatorch.reduction-scoped-complete2487.family-archive-inspection.v1"
         and report["status"] == "PASS_COMPLETE_REDUCTION_FAMILY_ARCHIVE_PURE_INSPECTION"
         and report["purpose"] == "join-" + family_name
         and report["every_archive_member_verified"] and report["whole_zip_and_tar_identity_verified"]
         and not report["native_executed"] and not report["actual_Torch_executed"]
         and report["current_restored_files"] == {}
         and set(report["complete_selected_pure_payloads"]) == set(MEMBERS.values())
         and report["producer"]["repository"] == os.environ["GITHUB_REPOSITORY"]
         and report["producer"]["run_id"] == int(os.environ["GITHUB_RUN_ID"])
         and report["producer"]["head_sha"] == os.environ["GITHUB_SHA"],
         "one complete finalized selected-family artifact from this exact workflow run was purely inspected")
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
    labels = {kind + "-" + spec["label"] for kind in ("reference", "native", "replay")}
    native_labels = ["native-" + spec["label"]]
    if spec["extra"] is not None:
        labels |= {kind + "-" + spec["label"] + "-" + spec["extra"] for kind in ("native", "replay")}
        native_labels.append("native-" + spec["label"] + "-" + spec["extra"])
    all_labels = labels | {"private-before", "private-after"}
    need(len(labels) == spec["stages"] and len(native_labels) == spec["native_stages"]
         and len(all_labels) == spec["stages"] + 2,
         "exact selected original reference, native, replay and private stage population")
    need(final["schema"] == "heptatorch.reduction-scoped-complete2487.family-final-readback.v1"
         and final["status"] == "PASS_COMPLETE_REDUCTION_SCOPED_COMPLETE2487_FAMILY_WITH_ALL_CUSTODY"
         and final["profile"] == "scoped-complete2487-v1" and final["functions"] == 2487
         and final["family"] == family_name and not final["other_families_executed_here"]
         and final["qualification_scope"] == "complete_selected_original_reduction_family_only"
         and final["finite_reduction_populations_qualified"]
         and set(final["supervised_processes"]) == all_labels
         and final["supervised_process_count"] == spec["stages"] + 2
         and final["complete_reduction_stage_count"] == spec["stages"]
         and final["actual_native_stage_count"] == spec["native_stages"]
         and final["complete_private_reference_gates"] == 2
         and final["selected_family_counts"] == dict(cases=spec["cases"], calls=spec["calls"],
             processes=spec["processes"], allocation_failures=spec["i64_failures"] + spec["int32_failures"],
             recovery_outputs=spec["recoveries"], semantic_controls=spec["semantic_controls"])
         and final["complete_original_command_registry_count"] == 20
         and final["complete_original_reduction_stage_source_count"] == 18
         and final["native_input_cases"] == final["fresh_reference_input_cases"] == spec["cases"]
         and final["reduction_matrix_calls"] == spec["calls"]
         and final["actual_native_child_processes"] == spec["processes"]
         and final["original_I64_allocation_failures"] == spec["i64_failures"]
         and final["Int32_allocation_failures"] == spec["int32_failures"]
         and final["same_process_recovery_results"] == spec["recoveries"]
         and final["new_actual_semantic_reader_controls"] == spec["semantic_controls"]
         and final["original_I64_populations_and_predicates_preserved"]
         and final["every_original_frame_and_archived_Owner_replayed"]
         and final["native_request_timeouts_unchanged"]
         and final["host_stage_budgets"] == dict(default_seconds=5400, int32_native_seconds=14400,
                                                native_request_timeouts_unchanged=True)
         and final["full_reduction_compatibility_contract"] == "HOLD",
         "the entire selected original reduction, Owner and resource population passed complete pure readback")
    need(all(final[key] is False for key in (
        "runtime_qualified", "old_parent_numerical_qualification_transferred",
        "complete_69_stage_qualification_executed_here", "native_executed_in_this_reader",
        "actual_Torch_executed_in_this_reader", "general_dtype_promotion_qualified",
        "general_autograd_qualified", "full_pytorch_rewrite_complete")),
        "the pure selected-family report retains its precise finite reduction scope")
    need(execution["schema"] == "heptatorch.reduction-scoped-complete2487.family-execution.v1"
         and execution["status"] == "PASS_COMPLETE_REDUCTION_SCOPED_COMPLETE2487_FAMILY_WITH_PRIVATE_AND_COLD_CUSTODY"
         and execution["family"] == family_name and execution["native_executed"]
         and execution["native_execution_attempted"] and execution["all_required_gates_completed"]
         and not execution["failures"] and not execution["other_families_executed_here"]
         and execution["required_gate_count"] == spec["stages"] + 2
         and execution["required_reduction_stage_count"] == spec["stages"]
         and set(execution["gates"]) == set(execution["processes"]) == all_labels
         and execution["native_gate_processes_started"] == execution["native_gates_admitted"] == native_labels
         and final["original_execution_report"] == identity(raw_inputs["execution"])
         and final["full_receiving_build"] == execution["complete_current_build"]
         and final["complete_source_and_cold_admission"] == execution["source_and_reader_inverse"]
         and final["cold_pair"] == execution["cold_pair"]
         and final["driver_source_inverse"] == execution["whole_driver_derivation"]
         and final["complete_actual_population_code"] == execution["actual_population_code"]
         and final["host_stage_budgets"] == execution["host_stage_budgets"],
         "final complete pure verdict binds the actual complete selected-family production report")
    need(encoded(preflight) == encoded(current_preflight) == encoded(final["complete_source_preflight"])
         == encoded(execution["family_source_preflight"])
         == encoded(final["complete_actual_family_source_preflight"]),
         "all complete family sources and live CodeTypes remain identical at production, readback and join")
    for receipt, purpose in ((production, "pure-final-readback"), (cold_transport, "native-family-production")):
        need(receipt["schema"] == "heptatorch.reduction-scoped-complete2487.family-restoration.v1"
             and receipt["status"] == "PASS_COMPLETE_REDUCTION_FAMILY_EVIDENCE_RESTORED"
             and receipt["purpose"] == purpose and receipt["every_archive_member_verified"]
             and receipt["whole_zip_and_tar_identity_verified"]
             and receipt["all_file_bytes_modes_and_link_targets_preserved"]
             and receipt["all_original_absolute_roots_preserved"]
             and receipt["producer"]["repository"] == os.environ["GITHUB_REPOSITORY"]
             and receipt["producer"]["run_id"] == int(os.environ["GITHUB_RUN_ID"])
             and receipt["producer"]["head_sha"] == os.environ["GITHUB_SHA"]
             and not receipt["native_executed"] and not receipt["actual_Torch_executed"],
             "both prior full cold and production artifacts have exact current-run restoration custody")
    custody = final["complete_restoration_custody"]
    need(final["whole_private_census_unchanged"]
         and final["historical_and_restored_private_custody_kept_distinct"]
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
    need(admission["schema"] == "heptatorch.scoped-complete2487.comparison.complete-four-cold-admission.v1"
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
    binding_path = ROOT / "tests/scoped_complete2487_compare_family_v1/native_binding.py"
    need(identity(read(binding_path)) == dict(bytes=39890, sha256="7e92a2943369fbf5337cb108871579cb9148169ad87b7ca81c707547fb7cafe1"),
         "the whole reviewed shared guarded physical/content adapter remains exact")
    binding = load(binding_path, "guarded_reduction_join_complete_paired_receipts")
    producer_physical = final["complete_execution_physical_admissions"]
    reader_physical = final["complete_current_reader_physical_admissions"]
    content = admission["complete_paired_build_admission_content"]
    need(type(producer_physical) is list and len(producer_physical) == 2
         and type(reader_physical) is list and len(reader_physical) == 2
         and producer_physical == execution["complete_receiving_physical_admissions"]
         and producer_physical[0] == producer_physical[1]
         and reader_physical[0] == reader_physical[1]
         and execution["all_complete_physical_admissions_retained"] is True
         and execution["complete_local_physical_admissions_before_after_equal"] is True
         and execution["physical_stat_fields_are_host_local"] is True
         and execution["projected_field"] == "complete_input_bindings.<absolute-path>.stat"
         and final["complete_local_reader_physical_before_after_equal"] is True
         and final["complete_historical_physical_before_after_equal"] is True
         and final["all_physical_receipt_fields_retained"] is True
         and final["only_shared_input_stat_fields_projected_for_cross_host_equality"] is True
         and final["projected_field"] == "complete_input_bindings.<absolute-path>.stat"
         and all(binding.paired_content_receipt(value) == content
                 for endpoints in (producer_physical, reader_physical) for value in endpoints)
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
         "complete producer/current-host physical receipts and strict content/mode equality remain distinct")
    physical_entries = final["complete_I64_entry_physical_admissions"]
    physical_sidecars = final["complete_Int32_pure_physical_sidecars"]
    need(set(physical_entries) == (set(spec["pure_replays"]) if family_name != "int32" else set())
         and set(physical_sidecars) == (set(spec["pure_replays"]) if family_name == "int32" else set()),
         "all and only the selected original I64 or Int32 physical reader receipts are retained")
    for row in physical_entries.values():
        need(set(row) == {"original_native", "original_pure", "final_pure"},
             "every I64 physical receipt keeps the entire original and final three scopes")
        for values in row.values():
            need(type(values) is list and len(values) == 1
                 and binding.paired_content_receipt(values[0]) == content,
                 "all I64 original-native, original-pure and final-pure physical fields retained")
    for row in physical_sidecars.values():
        need(set(row) == {"original", "final"}, "both entire original and final Int32 sidecars")
        historical = None
        for value in row.values():
            need(set(value) == {"schema", "complete_historical_native_physical_admissions",
                    "complete_current_pure_physical_admissions", "complete_paired_build_admission_content",
                    "all_original_physical_admissions_retained", "physical_stat_fields_are_host_local",
                    "projected_field", "original_numeric_report_fields_unchanged",
                    "original_numerical_qualification_transferred"}
                 and value["schema"] == "heptatorch.scoped-complete2487.reduction-pure-physical-admission.v1"
                 and value["complete_paired_build_admission_content"] == content
                 and value["all_original_physical_admissions_retained"] is True
                 and value["physical_stat_fields_are_host_local"] is True
                 and value["projected_field"] == "complete_input_bindings.<absolute-path>.stat"
                 and value["original_numeric_report_fields_unchanged"] is True
                 and value["original_numerical_qualification_transferred"] is False,
                 "each whole Int32 sidecar retains all physical fields outside its unchanged numerical report")
            for field in ("complete_historical_native_physical_admissions",
                          "complete_current_pure_physical_admissions"):
                values = value[field]
                need(type(values) is list and len(values) == 1
                     and binding.paired_content_receipt(values[0]) == content,
                     "every complete Int32 historical and local physical receipt binds the shared content")
            if historical is None:
                historical = value["complete_historical_native_physical_admissions"]
            need(historical == value["complete_historical_native_physical_admissions"],
                 "original and final Int32 pure receipts preserve identical full native historical physical fields")
    native = same_file_bytes(selected["binary"], selected["cold2"])
    need(native == final["native"] == final["full_receiving_build"]["artifacts"]["heptatorch"]
         and native["sha256"] == execution["native_sha256"]
         and identity(raw_inputs["source"])["sha256"] == final["source_sha256"] == execution["source_sha256"],
         "complete final HIA and both cold ELFs are exactly the ones admitted by the selected native population")
    pure_keys = set(spec["pure_replays"])
    receipt_keys = pure_keys if family_name != "int32" else set()
    need(set(final["complete_final_raw_replays"]) == pure_keys
         and final["complete_final_pure_main_count"] == len(pure_keys)
         and set(final["complete_entry_receipts"]) == receipt_keys
         and all(row["runtime_executed_here"] is False for row in final["complete_final_raw_replays"].values())
         and all(set(row) == {"original", "final"} for row in final["complete_entry_receipts"].values()),
         "every selected original pure main is retained with its real I64 admissions and no invented Int32 entry receipt")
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
    for name in ("all-inspection", "dim-inspection", "multi-inspection", "int32-inspection", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(not args.output.exists(), "fresh complete four-family reduction verdict")
    checker = load(HERE / "check.py", "complete_reduction_family_join_source_checker")
    preflight = checker.check()
    families = {name: family(name, path.resolve(strict=True), preflight) for name, path in (
        ("all", args.all_inspection), ("dim", args.dim_inspection),
        ("multi", args.multi_inspection), ("int32", args.int32_inspection))}
    need(set(families) == set(FAMILIES), "all four complete original reduction families are present")
    first = families["all"]
    native = first["native"]
    source = identity(read(first["selected"]["source"]))
    original_native = first["original_native"]
    original_source = first["original_source"]
    for name, row in families.items():
        if name != "all":
            need(same_file_bytes(first["selected"]["binary"], row["selected"]["binary"]) == native
                 and same_file_bytes(first["selected"]["source"], row["selected"]["source"]) == source
                 and same_file_bytes(first["selected"]["original_binary"], row["selected"]["original_binary"]) == original_native
                 and same_file_bytes(first["selected"]["original_source"], row["selected"]["original_source"]) == original_source,
                 "all eight current and eight original cold ELF copies and all complete HIA sources match within their respective image groups")
        for key in ("full_receiving_build", "complete_source_and_cold_admission", "cold_pair",
                    "driver_source_inverse", "complete_source_preflight", "complete_actual_population_code",
                    "host_stage_budgets"):
            need(encoded(first["final"][key]) == encoded(row["final"][key]),
                 "every independently executed family shares the entire admitted image and source policy: " + key)
        for key in ("producer", "complete_artifact", "complete_archive", "complete_manifest"):
            need(first["cold_transport"][key] == row["cold_transport"][key],
                 "all four family jobs restored the exact same independently built complete cold artifact")
        need(first["private_byte_population"] == row["private_byte_population"],
             "all four original family executions used every identical private oracle file byte and mode")
    pure_ids = {row["inspection"]["producer"]["artifact_id"] for row in families.values()}
    production_ids = {row["production_transport"]["producer"]["artifact_id"] for row in families.values()}
    need(len(pure_ids) == len(production_ids) == 4 and pure_ids.isdisjoint(production_ids)
         and first["cold_transport"]["producer"]["artifact_id"] not in pure_ids | production_ids,
         "four distinct original production archives and four distinct pure archives retain separate custody")
    total_keys = ("native_input_cases", "fresh_reference_input_cases", "reduction_matrix_calls",
                  "actual_native_child_processes", "original_I64_allocation_failures", "Int32_allocation_failures",
                  "same_process_recovery_results", "new_actual_semantic_reader_controls")
    totals = {key: sum(row["final"][key] for row in families.values()) for key in total_keys}
    need(totals == dict(native_input_cases=6172, fresh_reference_input_cases=6172,
         reduction_matrix_calls=486389, actual_native_child_processes=676,
         original_I64_allocation_failures=18, Int32_allocation_failures=56,
         same_process_recovery_results=321, new_actual_semantic_reader_controls=24)
         and sum(row["final"]["supervised_process_count"] for row in families.values()) == 26
         and sum(row["final"]["complete_reduction_stage_count"] for row in families.values()) == 18
         and sum(row["final"]["actual_native_stage_count"] for row in families.values()) == 7
         and sum(row["final"]["complete_private_reference_gates"] for row in families.values()) == 8
         and sum(len(row["final"]["complete_final_raw_replays"]) for row in families.values()) == 7
         and sum(len(row["final"]["complete_entry_receipts"]) for row in families.values()) == 5,
         "all four complete finite populations, eighteen numerical stages and seven final original pure mains agree")
    need(encoded(checker.check()) == encoded(preflight),
         "all complete source and workflow producers unchanged at final four-family join")
    result = dict(schema="heptatorch.reduction-scoped-complete2487.complete-four-family-archive-join.v1",
        status="PASS_COMPLETE_ORIGINAL_I64_AND_INT32_REDUCTION_FAMILIES_WITH_FULL_PURE_READBACK",
        profile="scoped-complete2487-v1", functions=2487, native=native, source=source,
        original_native=original_native, original_source=original_source,
        original_cold_images=2, repaired_cold_images=2, complete_fresh_cold_images=4,
        complete_native_compiler_linker_children=180, new_native_identity_predicted=False,
        family_evidence={name: dict(
            final=row["final_identity"], execution=row["execution_identity"],
            complete_inspection=row["inspection_identity"],
            pure_artifact=row["inspection"]["producer"],
            complete_pure_artifact=row["inspection"]["complete_artifact"],
            complete_production_artifact=row["production_transport"]["producer"],
            complete_production_zip=row["production_transport"]["complete_artifact"],
            complete_cold_artifact=row["cold_transport"]["producer"],
            complete_cold_zip=row["cold_transport"]["complete_artifact"])
            for name, row in families.items()},
        source_preflight=preflight, complete_full_ELF_bytes_equal=True,
        complete_full_HIA_bytes_equal=True, all_eight_cold_ELF_copies_byte_equal=True,
        all_four_complete_HIA_source_copies_byte_equal=True,
        all_eight_original_cold_ELF_copies_byte_equal=True,
        all_sixteen_selected_ELF_copies_compared=True,
        all_four_original_complete_HIA_source_copies_byte_equal=True,
        original_and_repaired_ELF_identities_not_conflated=True,
        complete_physical_admissions_retained_per_host=True,
        complete_same_host_physical_before_after_equality=True,
        only_shared_input_stat_fields_projected_for_cross_host_equality=True,
        projected_field="complete_input_bindings.<absolute-path>.stat",
        complete_44_units_and_176_objects_and_180_processes_admitted=True,
        complete_42_unchanged_and_groups02_13_changed_units_admitted=True,
        one_full_original_cold_build_artifact_used_for_all_families=True,
        entire_private_oracle_byte_and_mode_population_equal=True,
        distinct_original_and_restored_physical_inodes_not_conflated=True,
        four_distinct_original_production_archives=True, four_distinct_pure_readback_archives=True,
        all_eight_production_and_pure_artifact_ids_distinct=True,
        complete_original_reduction_stages=18, complete_reduction_stage_count=18,
        complete_private_before_after_gates=8, supervised_process_count=26,
        actual_native_population_stages=7, original_reference_population_stages=4,
        entire_final_original_pure_entry_mains=7, complete_original_I64_pure_entry_receipts=5,
        original_I64_input_cases=3086, Int32_input_cases=3086,
        original_I64_reduction_calls=161114, Int32_reduction_calls=325275,
        actual_allocation_failures=74, actual_resource_limit_bytes=56 << 20, **totals,
        host_stage_budgets=first["final"]["host_stage_budgets"], native_request_timeouts_unchanged=True,
        all_original_reduction_numerical_Owner_resource_and_private_predicates_preserved=True,
        original_cancelled_workflow_run=49716242672, original_cancelled_workflow_status="cancelled",
        original_cancelled_workflow_reclassified=False,
        finite_reduction_populations_qualified=True, full_reduction_compatibility_contract="HOLD",
        default_layout_compatibility_universal=False, general_dtype_promotion_qualified=False,
        general_autograd_qualified=False, complete_69_stage_qualification_transferred=False,
        other_parent_numerical_qualification_transferred=False, runtime_qualified=False,
        native_executed_by_join=False, actual_Torch_executed_by_join=False,
        full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        json.dump(result, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({key: result[key] for key in (
        "status", "profile", "functions", "native", "source", "native_input_cases", "reduction_matrix_calls",
        "actual_native_child_processes", "actual_allocation_failures", "same_process_recovery_results",
        "native_executed_by_join", "actual_Torch_executed_by_join")}, sort_keys=True))


if __name__ == "__main__":
    main()
