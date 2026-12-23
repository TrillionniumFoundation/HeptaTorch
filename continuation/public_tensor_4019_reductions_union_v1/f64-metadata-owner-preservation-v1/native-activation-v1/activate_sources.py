#!/usr/bin/env python3
"""Bind whole actual source evidence; every current gate still executes in this native job."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import traceback

PREFIX = "continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-activation-v1/"
TARGETS = json.loads("{\"owner_source_input\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/source-input.json\",\"blob_sha\":\"d8936b9a927af27a507e4f8989b972cb529e5176\",\"bytes\":46727,\"sha256\":\"e770361ac1daaeb0a04ef33032157def4ed35b389ea2352a3b49b2d9cc47482b\"},\"pipeline_source_input\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/common/pipeline-source-input.json\",\"blob_sha\":\"f02ec1f7b646ea4221390342f3672137bd9107c2\",\"bytes\":167022,\"sha256\":\"7990428d6103ef2bc8f07106885e8735c9c46df5e7c46258b9a86340b7cbf13b\"},\"build_fixture\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/common/fixture-input.json\",\"blob_sha\":\"2fe39389649fb7aaab5e65e43f63d18ac1ecd850\",\"bytes\":190214,\"sha256\":\"4bfde5a5539d8549700745680c041fa4ef4a7fd5b65484442b8a4e2873ad2270\"},\"canonical_fixture\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/public/fixture-input.json\",\"blob_sha\":\"3f0a8ccb51f05a0574609d737873cd7c49a4c4de\",\"bytes\":270058,\"sha256\":\"62ae25b254c715a91ff534440ce0710c03b096618b14da8f1fb27113cbcb38e8\"},\"standalone_collector_program\":{\"blob_sha\":\"96d46c829f6ec360d85f74770286f47fe5ddb838\",\"bytes\":116615,\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/collector-source/source_collectors.py\",\"sha256\":\"6bfc3995eddb65d1140e632930c93a332755a2a3ed761a33f6a8995fcad34e2e\"},\"standalone_collector_input\":{\"blob_sha\":\"8de57a1f7eb3adaa3e58663be4e2a15f0c10693d\",\"bytes\":228976,\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/collector-source/source-input.json\",\"sha256\":\"2d105fad04bc93c2dc78c7ee346ca622afe04947fa8e431594d5e04c98a4d1cb\"},\"native_layout_program\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native/source_collectors.py\",\"blob_sha\":\"ac83e992fdf38ea5b668a5463e044e7719633061\",\"bytes\":119533,\"sha256\":\"19a2de1fd24edf3192fa208dabf2b3f1a2831786b0b974843612c829f620bfbb\"},\"native_layout_input\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native/source-input.json\",\"blob_sha\":\"f94ae17c7135b3d181a49e5d8fcd65e8734d0f36\",\"bytes\":229586,\"sha256\":\"02b2954b09e4e903f6bf8b7e63d784adda58d367ddbe0d86adb717cca27f22aa\"},\"native_layout_derivation\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native/derivation-native-source-layout.json\",\"blob_sha\":\"64a9af67b0cddfe6d64378d65a90c1efc31081c9\",\"bytes\":469392,\"sha256\":\"fbc754bba248a9fd5386829192b1091461bc9112414db7cdf443257cfbb24533\"},\"diagnostic_input\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/diagnostics/fixed-input.json\",\"blob_sha\":\"d1672ecb2ea0f3b348c2e1b65f123420cb810f1a\",\"bytes\":55622,\"sha256\":\"9583eb74e5220efcdce38fa3fdab22af5060184d0f8359ff13b3ab4c26abb770\"},\"priority_source_input\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/collector-error-visibility-v1/source-input.json\",\"blob_sha\":\"f773ad31ed23e73602733b05226d4ff71bf6eb50\",\"bytes\":12220,\"sha256\":\"c9a7275635bae8ec2eda356682bf5de5f10dd9c878c7c6e8c1ab9277291770d1\"},\"priority_emitter\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/collector-error-visibility-v1/emit_unified_receipts.py\",\"blob_sha\":\"ef0bf7f5f576dcb040a1013bffeb1d62017dd07a\",\"bytes\":18318,\"sha256\":\"652c62cc0a3e02161b34f61e030f488f530fe828ec0ff9c764f1422b1daa1035\"}}")
CONTRACTS = json.loads("{\"owner\":{\"schema\":\"heptatorch.f64-metadata-owner-preservation.actual-source-admission.v1\",\"status\":\"PASS_ACTUAL_F64_METADATA_OWNER_CPYTHON_SOURCE_ONLY\",\"equal\":{\"actual_CPython\":true,\"actual_HIA_compiler\":false,\"actual_native\":false,\"actual_Torch\":false,\"primary_present\":false,\"complete_source_input_count\":115,\"compiled_python_input_count\":16,\"portable_rejection_control_count\":10,\"source_classifier_control_count\":106,\"source_classifier_positive_count\":15,\"source_classifier_fallback_count\":91,\"original_plan_pin_boundary_control_count\":10,\"full_PyTorch_qualification\":false,\"source_input\":{\"blob_sha\":\"d8936b9a927af27a507e4f8989b972cb529e5176\",\"bytes\":46727,\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/source-input.json\",\"sha256\":\"e770361ac1daaeb0a04ef33032157def4ed35b389ea2352a3b49b2d9cc47482b\"},\"complete_retention_errors\":[],\"predecessor_source_classifier_control_count\":76,\"current_predecessor_complete_inverse_verified\":true,\"original_Bool_I64_domain_unchanged\":true,\"native_qualification_granted\":false,\"C11_execution_bridge_changed\":false,\"arithmetic_core_aggregate_changed\":false}},\"pipeline\":{\"schema\":\"heptatorch.f64-metadata-owner-preservation.actual-pipeline-source.v1\",\"status\":\"PASS_ACTUAL_F64_METADATA_OWNER_PIPELINE_SOURCE_ONLY\",\"equal\":{\"actual_CPython\":true,\"actual_HIA_compiler\":false,\"actual_native\":false,\"actual_Torch\":false,\"primary_present\":false,\"complete_retention_errors\":[],\"complete_input_count\":491,\"compiled_python_count\":168,\"actual_imported_helper_count\":7,\"same_job_original_owner_source_controls\":202,\"input_rejection_control_count\":2,\"complete_parent_routes\":256,\"complete_current_owner_routes\":64,\"unchanged_units\":63,\"numerical_qualification_transferred\":false,\"full_PyTorch_qualification\":false,\"pipeline_input\":{\"blob_sha\":\"f02ec1f7b646ea4221390342f3672137bd9107c2\",\"bytes\":167022,\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/common/pipeline-source-input.json\",\"sha256\":\"7990428d6103ef2bc8f07106885e8735c9c46df5e7c46258b9a86340b7cbf13b\"},\"fixture\":{\"blob_sha\":\"2fe39389649fb7aaab5e65e43f63d18ac1ecd850\",\"bytes\":190214,\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/common/fixture-input.json\",\"sha256\":\"4bfde5a5539d8549700745680c041fa4ef4a7fd5b65484442b8a4e2873ad2270\"},\"same_job_c7_classifier_controls\":76,\"same_job_metadata_successor_controls\":126,\"family_binding_rejection_count\":3,\"exact_c7_to_F64_Owner_routes\":64,\"complete_baseline_SOURCE_admission_code_preserved\":true,\"original_compiler_linker_ELF_stack_limits_preserved\":true,\"HIA_support_unit_changed\":true,\"C11_execution_bridge_changed\":false,\"arithmetic_4019_core_aggregate_changed\":false}},\"canonical\":{\"schema\":\"heptatorch.f64-metadata-owner-preservation.public-source-controls.v1\",\"status\":\"PASS_SOURCE_IMPORT_CONTROLS_ONLY\",\"equal\":{\"actual_CPython\":true,\"actual_HIA_compiler\":false,\"actual_native\":false,\"actual_Torch\":false,\"primary_present\":false,\"Runtime_instantiated\":false,\"Tensor_operations_executed\":false,\"complete_unique_input_paths\":619,\"original_full_package_import_controls\":5,\"actual_class_source_checks\":44,\"source_rejection_control_count\":15,\"scalar_behavior_source_controls\":75,\"terminal_owner_provenance_source_controls\":14,\"numerical_qualification_claimed\":false,\"complete_fixture_identity\":{\"blob_sha\":\"3f0a8ccb51f05a0574609d737873cd7c49a4c4de\",\"bytes\":270058,\"sha256\":\"62ae25b254c715a91ff534440ce0710c03b096618b14da8f1fb27113cbcb38e8\"},\"complete_cleanup_errors\":[],\"complete_retention_errors\":[],\"manual_package_exports_assigned\":false,\"all_programs_fully_compiled\":true,\"controlled_source_methods_executed\":true,\"source_method_replies_are_explicit_fixtures\":true}},\"collectors\":{\"schema\":\"heptatorch.f64-metadata-owner-preservation.seven-collector-source.v1\",\"status\":\"PASS_ACTUAL_F64_METADATA_OWNER_SEVEN_COLLECTOR_SOURCE_ONLY\",\"equal\":{\"actual_CPython\":true,\"source_only\":true,\"actual_HIA_compiler\":false,\"actual_native\":false,\"actual_Torch\":false,\"primary_present\":false,\"complete_retention_errors\":[],\"numerical_tensor_math_performed\":false,\"numerical_modes_invoked\":false,\"source_only_qualification_transferred\":false,\"full_PyTorch_qualification\":false,\"source_checker\":{\"blob_sha\":\"96d46c829f6ec360d85f74770286f47fe5ddb838\",\"bytes\":116615,\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/collector-source/source_collectors.py\",\"sha256\":\"6bfc3995eddb65d1140e632930c93a332755a2a3ed761a33f6a8995fcad34e2e\"},\"source_input\":{\"blob_sha\":\"8de57a1f7eb3adaa3e58663be4e2a15f0c10693d\",\"bytes\":228976,\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/collector-source/source-input.json\",\"sha256\":\"2d105fad04bc93c2dc78c7ee346ca622afe04947fa8e431594d5e04c98a4d1cb\"},\"actual_SOURCE_processes\":7,\"actual_original_supervisor_smoke_processes\":6,\"complete_declared_input_count\":698,\"serialization_total_controls\":96,\"all_complete_source_inputs_unchanged\":true,\"all_serialization_controls_passed\":true,\"originalF32_three_domain_refusals_claimed_passed\":false,\"numeric_Runtime_or_Tensor_constructed\":false}},\"diagnostics\":{\"schema\":\"heptatorch.unified7.stopped-failure.actual-source-controls.v1\",\"status\":\"PASS_ACTUAL_STOPPED_FILE_SOURCE_CONTROLS_ONLY\",\"equal\":{\"actual_CPython\":true,\"source_only\":true,\"actual_file_IO\":true,\"actual_native\":false,\"actual_Torch\":false,\"actual_HIA\":false,\"actual_Runtime_constructed\":false,\"actual_Tensor_operations\":false,\"actual_native_Owner\":false,\"native_requests_sent\":false,\"numerical_qualification_granted\":false,\"old_failure_reclassified\":false,\"complete_primary\":null,\"complete_errors\":[],\"actual_consumer_controls\":28,\"actual_unchanged_emitter_controls\":2,\"whole_current_workflow_programs_match_manifest\":true}},\"native_layout\":{\"schema\":\"heptatorch.f64-metadata-owner-preservation.actual-native-layout-source.v1\",\"status\":\"PASS_ACTUAL_F64_METADATA_OWNER_NATIVE_LAYOUT_AND_READBACK_SOURCE_ONLY\",\"equal\":{\"actual_CPython\":true,\"actual_native\":false,\"actual_Torch\":false,\"actual_HIA_compiler\":false,\"full_PyTorch_qualification\":false,\"numerical_qualification_claimed\":false,\"source_program\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native/source_collectors.py\",\"blob_sha\":\"ac83e992fdf38ea5b668a5463e044e7719633061\",\"bytes\":119533,\"sha256\":\"19a2de1fd24edf3192fa208dabf2b3f1a2831786b0b974843612c829f620bfbb\"},\"source_input\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native/source-input.json\",\"blob_sha\":\"f94ae17c7135b3d181a49e5d8fcd65e8734d0f36\",\"bytes\":229586,\"sha256\":\"02b2954b09e4e903f6bf8b7e63d784adda58d367ddbe0d86adb717cca27f22aa\"},\"readback_controls_program\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native/source_readback_controls.py\",\"blob_sha\":\"7cdecd9b7cdc602350c78e3c4308e054191f202a\",\"bytes\":18240,\"sha256\":\"ca92692d6a6cf95649d55f8033da9de6d188ee7467f4bfd2dceca2e8173ea513\"},\"readback_source_derivation\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native/derivation-native-readbacks.json\",\"blob_sha\":\"a6f3be3649b5b8cf89e1fab125d26f6c1b11f1ce\",\"bytes\":217813,\"sha256\":\"033b33b0103c843b196c093f6d2657a226998f60a534495ee17fdc3279a82c36\"},\"actual_SOURCE_processes\":7,\"distinct_original_collector_programs\":6,\"actual_original_smokes\":6,\"original_serialization_controls\":96,\"current_adapter_controls\":21,\"current_fixture_controls\":16,\"current_readback_provenance_controls\":42,\"original_native_readback_SOURCE_programs\":2,\"original_Owner_CAS_journal_frame_EOF_predicates_unchanged\":true,\"current_integer_axis_parser_included\":true,\"prior_numerical_qualification_transferred\":false,\"source_reports_copied_or_relocated\":false,\"complete_retention_errors\":[],\"primary_present\":false,\"exact_helper_region_boundary_controls\":5,\"complete_helper_region_boundary\":{\"original_region\":{\"blob_sha\":\"a79c9d82db509d3ba2a333bda46b75f3c7c67015\",\"bytes\":2617,\"sha256\":\"a2f46340a72a1f3e3bf5bf8fdbbdd26882ee1901bbd11d8ab4ae5b2b06dc048d\"},\"helper_body\":{\"blob_sha\":\"5bf9c56f6990f82be00bb00e0065f4570646d087\",\"bytes\":2616,\"sha256\":\"6a5fe3b177342c23e1639f119722d1609b6daa880022261578fb9de9b3d3c399\"},\"exact_original_separator\":{\"blob_sha\":\"8b137891791fe96927ad78e64b0aad7bded08bdc\",\"bytes\":1,\"sha256\":\"01ba4719c80b6fe911b091a7c05124b64eeece964e09c058ef8f9805daca546b\"},\"complete_join_regions\":{\"core\":{\"blob_sha\":\"5bf9c56f6990f82be00bb00e0065f4570646d087\",\"bytes\":2616,\"sha256\":\"6a5fe3b177342c23e1639f119722d1609b6daa880022261578fb9de9b3d3c399\"},\"public\":{\"blob_sha\":\"5bf9c56f6990f82be00bb00e0065f4570646d087\",\"bytes\":2616,\"sha256\":\"6a5fe3b177342c23e1639f119722d1609b6daa880022261578fb9de9b3d3c399\"},\"reduction\":{\"blob_sha\":\"5bf9c56f6990f82be00bb00e0065f4570646d087\",\"bytes\":2616,\"sha256\":\"6a5fe3b177342c23e1639f119722d1609b6daa880022261578fb9de9b3d3c399\"}}},\"original_adapter_edit_annotation_controls\":23,\"annotation_positive_controls\":11,\"annotation_rejection_controls\":12,\"complete_scalar_API_controls\":1}},\"priority_emitter\":{\"schema\":\"heptatorch.owner-seven.priority-error-emitter.source-report.v1\",\"status\":\"PASS_ACTUAL_CPYTHON_PRIORITY_ERROR_EMITTER_SOURCE_ONLY\",\"equal\":{\"actual_CPython\":true,\"actual_file_IO\":true,\"actual_native\":false,\"actual_Torch\":false,\"actual_HTTP\":false,\"source_only\":true,\"new_source_control_count\":6,\"original_emitter_control_count\":2,\"priority_file_count\":28,\"original_native_role_count\":53,\"original_source_role_count\":26,\"current_native_role_count\":81,\"console_bytes_limit\":2097152,\"native_qualification\":false,\"original_failure_reclassified\":false,\"original_run_reexecuted\":false,\"original_comparisons_changed\":false}}}")
PIN_FIELDS = ("path", "blob_sha", "bytes", "sha256")

def need(condition, message):
    if not condition:
        raise ValueError("public collector SOURCE: " + message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def wanted(pin):
    return {key: pin[key] for key in ("blob_sha", "bytes", "sha256")}


def decode(raw):
    def pairs(items):
        out = {}
        for key, value in items:
            need(key not in out, "duplicate JSON key " + key)
            out[key] = value
        return out
    return json.loads(raw, object_pairs_hook=pairs,
                      parse_constant=lambda text: (_ for _ in ()).throw(ValueError("nonfinite JSON " + text)))


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


def physical(row):
    return {name: getattr(row, name) for name in
            ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")}


def whole(path, expected=None, limit=None):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path and not path.is_symlink(),
         "canonical regular whole file " + str(path))
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "one regular source/output link")
        if expected is not None:
            need(type(expected["bytes"]) is int and before.st_size == expected["bytes"],
                 "complete declared byte count " + str(path))
        if limit is not None:
            need(before.st_size <= limit, "complete report exceeds fixed local read bound " + str(path))
        raw = stream.read(before.st_size + 1)
        need(len(raw) == before.st_size and stream.read(1) == b"", "whole EOF " + str(path))
        after = os.fstat(stream.fileno())
    need(physical(before) == physical(after) == physical(path.stat()),
         "complete physical file unchanged across read " + str(path))
    current = identity(raw)
    if expected is not None:
        need(all(current[key] == expected[key] for key in current if key in expected),
             "complete file identities " + str(path))
    return raw, dict(path=str(path), identity=current, physical=physical(after))


def write(path, value):
    raw = encode(value)
    with Path(path).open("xb") as stream:
        stream.write(raw)
    saved, fact = whole(path, identity(raw))
    need(saved == raw and decode(saved) == value, "complete saved report readback")
    return fact


def fixed(root, pin):
    need(type(pin) is dict and set(pin) == set(PIN_FIELDS),
         "one complete four-field physical evidence pin")
    relative = Path(pin["path"])
    need(not relative.is_absolute() and ".." not in relative.parts
         and str(relative) == pin["path"] and type(pin["bytes"]) is int
         and 0 <= pin["bytes"] <= (1 << 24), "bounded explicit evidence pathname")
    return whole(root / relative, pin, 1 << 24)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root, output = args.repository.absolute(), args.output.absolute()
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and __debug__ and not sys.flags.optimize, "actual isolated unoptimized CPython3.12")
    need(root == root.resolve(strict=True) == Path.cwd().resolve(strict=True)
         and root == Path(__file__).resolve(strict=True).parents[4],
         "the complete current immutable checkout")
    need(not output.exists() and output.parent == output.parent.resolve(strict=True)
         and not output.is_relative_to(root), "fresh separate activation output")
    output.mkdir()
    report = dict(schema="heptatorch.f64-metadata-owner-preservation.native-source-activation.v1",
        status="ENTERED", actual_CPython=True, actual_native=False, actual_Torch=False,
        actual_HIA_compiler=False, full_PyTorch_qualification=False,
        prior_numerical_qualification_transferred=False,
        fresh_same_job_gates_required=True, complete_actual_source_reports=[],
        whole_report_visibility_only=True, indexed_child_bodies_not_claimed_read=True,
        complete_retention_errors=[], primary_present=False)
    primary = None
    try:
        input_path = args.input.absolute()
        need(input_path == root / PREFIX / "activation-input.json",
             "the one fixed native activation input pathname")
        input_raw, input_fact = whole(input_path, limit=1 << 24)
        need(input_fact["identity"]["sha256"] == args.input_sha256,
             "whole caller-bound activation input")
        value = decode(input_raw)
        need(value["schema"] == "heptatorch.f64-metadata-owner-preservation.native-activation-input.v1"
             and value["targets"] == TARGETS and value["actual_report_contracts"] == CONTRACTS,
             "the exact current F64-only source/build/profile and all seven report contracts")
        need(value["status"] == "ACTIVE_WITH_COMPLETE_SOURCE_PARENTS_AND_FRESH_SAME_JOB_GATES"
             and value["native_activation_enabled"] is True,
             "HELD candidate cannot launch native qualification")
        need(value["fresh_same_job_gates_required"] is True
             and value["source_success_is_native_success"] is False
             and value["prior_numerical_qualification_transferred"] is False,
             "source evidence never transfers numerical qualification")
        need(set(value["actual_source_reports"]) == set(CONTRACTS),
             "all seven distinct complete actual source evidence roles")
        loaded = []
        for key, target in TARGETS.items():
            body, fact = fixed(root, target)
            loaded.append((target, body))
        program_raw, program_fact = fixed(root, value["program"])
        need(root / value["program"]["path"] == Path(__file__).resolve(strict=True),
             "whole invoked activation program")
        loaded.append((value["program"], program_raw))
        for role, contract in CONTRACTS.items():
            entry = value["actual_source_reports"][role]
            need(type(entry) is dict and set(entry) == {"report", "origin", "visibility"},
                 "complete explicit actual SOURCE report and origin")
            need(entry["visibility"] == "COMPLETE_ORIGINAL_REPORT_BYTES"
                 and entry["origin"]["attempt"] == 1
                 and type(entry["origin"]["run_id"]) is int
                 and type(entry["origin"]["job_id"]) is int
                 and len(entry["origin"]["head"]) == 40,
                 "explicit successful original job metadata without inherited native claims")
            body, fact = fixed(root, entry["report"])
            actual = decode(body)
            need(actual["schema"] == contract["schema"] and actual["status"] == contract["status"],
                 "successful complete actual SOURCE report: " + role)
            for name, expected in contract["equal"].items():
                need(actual[name] == expected and type(actual[name]) is type(expected),
                     "exact actual SOURCE predicate " + role + "." + name)
            if role == "diagnostics":
                need(actual["complete_source_input"]["identity"] == wanted(TARGETS["diagnostic_input"]),
                     "actual diagnostic result binds this exact current producer configuration")
            if role == "priority_emitter":
                need(actual["complete_input"]["identity"] == wanted(TARGETS["priority_source_input"]),
                     "actual priority-emitter SOURCE result binds the exact retained28 error/runner configuration")
            loaded.append((entry["report"], body))
            report["complete_actual_source_reports"].append(dict(
                role=role, original_report=entry["report"], original_origin=entry["origin"],
                complete_physical_readback=fact, complete_report_status=actual["status"],
                visibility=entry["visibility"], nested_index_only_bodies_not_claimed_read=True))
        for target, prior in loaded:
            again, unused = fixed(root, target)
            need(again == prior, "all original evidence bytes retained unchanged")
        need(whole(input_path, limit=1 << 24)[0] == input_raw,
             "complete activation declaration unchanged")
        report.update(status="PASS_FIXED_OWNER_SOURCE_EVIDENCE_BOUND_FRESH_NATIVE_GATES_STILL_REQUIRED",
            input=input_fact, program=program_fact, targets=TARGETS,
            complete_actual_source_report_count=7,
            current_build_fixture=TARGETS["build_fixture"],
            current_public_fixture=TARGETS["canonical_fixture"],
            current_runtime_profile_fallback=False,
            fresh_native_source_layout=TARGETS["native_layout_derivation"])
    except BaseException as error:
        primary = error
        report["status"] = "FAIL_OR_HELD_OWNER_NATIVE_SOURCE_ACTIVATION"
        report["complete_primary"] = dict(type=type(error).__qualname__, message=str(error),
                                          traceback="".join(traceback.format_exception(error)))
    finally:
        report["primary_present"] = primary is not None
        write(output / "report.json", report)
    if primary is not None:
        raise primary


if __name__ == "__main__":
    main()
