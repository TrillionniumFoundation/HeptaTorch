import hashlib,json,os
from pathlib import Path
root=Path(os.environ["UNION_SCOPE"])
fixed=[
("complete-checkout-readback.json","PASS_BOTH_COMPLETE_CHECKOUTS_AND_ALL_CURRENT_SOURCE_COMPILES_ONLY"),
("source-activation/report.json","PASS_FIXED_OWNER_SOURCE_EVIDENCE_BOUND_FRESH_NATIVE_GATES_STILL_REQUIRED"),
("owner-pipeline-source/source-summary.json","PASS_ACTUAL_F64_METADATA_OWNER_PIPELINE_SOURCE_ONLY"),
("collector-source/source-gate-summary.json","PASS_ACTUAL_F64_METADATA_OWNER_SEVEN_SOURCE_PROGRAMS_ONLY"),
("join-source/owner-bindings.json","PASS_ACTUAL_NATIVE_READBACK_SOURCE_ONLY"),
("join-source/reductions.json","PASS_ACTUAL_CPYTHON_CLOSED_READBACK_SOURCE_ONLY"),
("join-source/unified.json","PASS_ACTUAL_CPYTHON_UNIFIED_READBACK_SOURCE_ONLY"),
("diagnostic-source/controls/source-report.json","PASS_ACTUAL_STOPPED_FILE_SOURCE_CONTROLS_ONLY"),
("diagnostic-source/current-producer-bindings.json","PASS_CURRENT_PRODUCER_SOURCE_BINDINGS_ONLY"),
("error-visibility-source/controls/source-report.json","PASS_ACTUAL_CPYTHON_PRIORITY_ERROR_EMITTER_SOURCE_ONLY")]
reports=[]
for name,status in fixed:
    path=root/name
    before=path.stat()
    raw=path.read_bytes()
    after=path.stat()
    fields=("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")
    assert path.resolve(strict=True)==path and not path.is_symlink()
    assert len(raw)==before.st_size and all(getattr(before,k)==getattr(after,k) for k in fields)
    value=json.loads(raw)
    assert value["status"]==status
    if "actual_CPython" in value:
        assert value["actual_CPython"] is True
    for key in ("primary_present","actual_native","actual_Torch","HIA_compiler_executed","native_executed","Torch_executed","actual_native_in_join","actual_Torch_in_join","actual_HIA_compiler_in_join","actual_HIA_compiler","actual_HIA","full_PyTorch_qualification"):
        if key in value:
            assert value[key] is False
    for key in ("complete_retention_errors","complete_cleanup_errors"):
        if key in value:
            assert value[key]==[]
    if name == "complete-checkout-readback.json":
        assert len(value["complete_inline_command_compiles"]) == 4
        assert all(row["complete_body_compiled"] is True and row["inline_command_executed"] is False
                   for row in value["complete_inline_command_compiles"])
    elif name == "source-activation/report.json":
        assert value["complete_actual_source_report_count"] == len(value["complete_actual_source_reports"]) == 7
        assert value["fresh_same_job_gates_required"] is True
        assert value["prior_numerical_qualification_transferred"] is False
        assert value["indexed_child_bodies_not_claimed_read"] is True
    elif name == "owner-pipeline-source/source-summary.json":
        assert (value["complete_input_count"],value["compiled_python"],value["actual_helper_imports"]) == (491,168,7)
        assert (value["complete_literal_routes"],value["source_input_rejections"],value["owner_source_controls"]) == (72,2,202)
        assert value["seven_family_binding_rejections"] == 3
        assert value["predecessor_c7_classifier_controls"] == 76 and value["current_F64_metadata_controls"] == 126
        assert (value["complete_parent_routes"],value["complete_current_owner_routes"],value["unchanged_units"]) == (256,64,63)
    elif name == "collector-source/source-gate-summary.json":
        assert (value["declared_inputs"],value["compiled_python"],value["whole_literal_routes"]) == (718,289,24)
        assert (value["actual_SOURCE_processes"],value["distinct_driver_SOURCE_programs"],
                value["actual_original_smoke_processes"]) == (7,6,6)
        assert (value["serialization_controls"],value["adapter_controls"],value["fixture_controls"]) == (96,21,16)
        assert value["complete_native_layout"]["SOURCE_reports_copied_or_relocated"] is False
        assert value["complete_native_layout"]["original_collector_source_paths_preserved"] is True
        assert [row["literal_edits"] for row in value["complete_native_layout_routes"]] == [14,9]
        assert (value["original_adapter_edit_annotation_controls"],value["annotation_positive_controls"],
                value["annotation_rejection_controls"]) == (23,11,12)
        assert (value["annotation_helper_implementations"],value["annotation_boundary_controls_per_helper"],
                value["complete_scalar_API_controls"]) == (2,11,1)
    elif name == "join-source/owner-bindings.json":
        assert (value["control_count"],value["positive_count"],value["rejection_count"],
                value["current_readback_helpers_executed"]) == (42,6,36,3)
        assert len(value["complete_controls"]) == 42 and all(row["status"] == "PASS" for row in value["complete_controls"])
        assert value["Runtime_constructed"] is value["Owner_constructed"] is False
        assert (value["helper_region_boundary_control_count"],value["helper_region_boundary_positive_count"],
                value["helper_region_boundary_rejection_count"]) == (5,1,4)
        boundary=value["helper_region_boundary_controls"]
        assert len(boundary) == len({row["name"] for row in boundary}) == 5
        assert all(row["status"] == "PASS" for row in boundary)
        assert sum(row["expected_acceptance"] for row in boundary) == 1
        assert value["complete_helper_region_boundary"] == json.loads(r'''{"original_region":{"blob_sha":"a79c9d82db509d3ba2a333bda46b75f3c7c67015","bytes":2617,"sha256":"a2f46340a72a1f3e3bf5bf8fdbbdd26882ee1901bbd11d8ab4ae5b2b06dc048d"},"helper_body":{"blob_sha":"5bf9c56f6990f82be00bb00e0065f4570646d087","bytes":2616,"sha256":"6a5fe3b177342c23e1639f119722d1609b6daa880022261578fb9de9b3d3c399"},"exact_original_separator":{"blob_sha":"8b137891791fe96927ad78e64b0aad7bded08bdc","bytes":1,"sha256":"01ba4719c80b6fe911b091a7c05124b64eeece964e09c058ef8f9805daca546b"},"complete_join_regions":{"core":{"blob_sha":"5bf9c56f6990f82be00bb00e0065f4570646d087","bytes":2616,"sha256":"6a5fe3b177342c23e1639f119722d1609b6daa880022261578fb9de9b3d3c399"},"public":{"blob_sha":"5bf9c56f6990f82be00bb00e0065f4570646d087","bytes":2616,"sha256":"6a5fe3b177342c23e1639f119722d1609b6daa880022261578fb9de9b3d3c399"},"reduction":{"blob_sha":"5bf9c56f6990f82be00bb00e0065f4570646d087","bytes":2616,"sha256":"6a5fe3b177342c23e1639f119722d1609b6daa880022261578fb9de9b3d3c399"}}}''')
    elif name == "join-source/unified.json":
        assert value["complete_join_programs_imported"] == 3 and value["actual_original_supervisor_imported"] is True
        assert value["exact_collector_invocations"] == value["exact_finite_suite_families"] == 7
        assert value["actual_numeric_execution_qualified"] is False
    elif name == "diagnostic-source/controls/source-report.json":
        assert value["complete_primary"] is None and value["complete_errors"] == []
        assert value["actual_consumer_controls"] == len(value["controls"]) == 28
        assert value["actual_unchanged_emitter_controls"] == 2
        assert len(value["complete_fixed_source_readback"]) == 90
        assert len(value["complete_compiled_files"]) == 41
        assert len(value["complete_compiled_workflow_programs"]) == 2
        assert value["whole_current_workflow_programs_match_manifest"] is True
        assert all(row["status"] == "PASS" for row in value["controls"])
        assert value["actual_native_Owner"] is value["native_requests_sent"] is False
    elif name == "diagnostic-source/current-producer-bindings.json":
        assert value["current_producer_bindings"] == len(value["complete_bindings"]) == 4
        assert all(row["status"] == "PASS" for row in value["complete_bindings"])
        assert value["original_diagnostic_SOURCE_controls"] == 28 and value["original_emitter_controls"] == 2
        assert value["original_seven_output_paths_changed"] is value["numerical_qualification_granted"] is False
    elif name == "error-visibility-source/controls/source-report.json":
        assert value["schema"] == "heptatorch.owner-seven.priority-error-emitter.source-report.v1"
        assert value["source_only"] is value["actual_CPython"] is value["actual_file_IO"] is True
        assert value["actual_native"] is value["actual_Torch"] is value["actual_HTTP"] is False
        assert value["native_qualification"] is value["original_failure_reclassified"] is False
        assert value["original_run_reexecuted"] is value["original_comparisons_changed"] is False
        assert value["complete_input"]["identity"] == json.loads(r'''{"blob_sha":"f773ad31ed23e73602733b05226d4ff71bf6eb50","bytes":12220,"sha256":"c9a7275635bae8ec2eda356682bf5de5f10dd9c878c7c6e8c1ab9277291770d1"}''')
        assert value["complete_inputs_before"] == value["complete_inputs_after"]
        assert len(value["complete_inputs_after"]) == 13 and len(value["complete_compiled_inputs"]) == 5
        controls=value["complete_source_controls"]
        assert value["new_source_control_count"] == len(controls) == len({row["name"] for row in controls}) == 6
        assert all(row["status"] == "PASS" for row in controls)
        original=value["complete_original_emitter_controls"]
        assert value["original_emitter_control_count"] == original["passed_controls"] == 2
        assert original["status"] == "PASS_ACTUAL_TWO_BOUNDED_FULL_FILE_EMITTER_SOURCE_CONTROLS"
        assert original["actual_CPython"] is original["actual_file_IO"] is True
        assert original["actual_native"] is original["actual_Torch"] is False
        assert (value["priority_file_count"],value["original_native_role_count"],value["original_source_role_count"],
                value["current_native_role_count"]) == (28,53,26,81)
        assert value["console_bytes_limit"] == 2097152
        receipt=value["complete_priority_emitter_receipt"]
        assert receipt["actual_console_bytes"] <= 2097152 and receipt["partial_JSON_payload_emitted"] is False
    reports.append(dict(path=str(path),status=status,bytes=len(raw),
        sha256=hashlib.sha256(raw).hexdigest(),
        blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()))
assert len(reports) == 10
result=dict(schema="heptatorch.f64-metadata-owner-preservation.complete-native-source-stage.v1",
    status="PASS_ALL_CURRENT_SOURCE_GATES_BEFORE_ANY_HIA_COMPILER",
    complete_reports=reports,complete_collector_invocations=7,complete_finite_suite_families=7,
    actual_CPython=True,HIA_compiler_executed=False,native_executed=False,Torch_executed=False,
    full_PyTorch_qualification=False,source_scope_only=True,historical_PASS_transferred=False)
raw=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
path=root/"source-stage-completion.json"
with path.open("xb") as stream:
    assert stream.write(raw)==len(raw)
assert path.read_bytes()==raw
print(result["status"],flush=True)
