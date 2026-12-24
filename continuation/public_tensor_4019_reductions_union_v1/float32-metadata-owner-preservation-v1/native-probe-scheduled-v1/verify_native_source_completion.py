import hashlib,json,os
from pathlib import Path
root=Path(os.environ["UNION_SCOPE"])
fixed=[
("complete-checkout-readback.json","PASS_BOTH_COMPLETE_CHECKOUTS_AND_ALL_CURRENT_SOURCE_COMPILES_ONLY"),
("source-activation/report.json","PASS_FIXED_OWNER_SOURCE_EVIDENCE_BOUND_FRESH_NATIVE_GATES_STILL_REQUIRED"),
("owner-pipeline-source/source-summary.json","PASS_ACTUAL_FLOAT32_METADATA_OWNER_PIPELINE_SOURCE_ONLY"),
("collector-source/source-gate-summary.json","PASS_ACTUAL_FLOAT32_METADATA_OWNER_SEVEN_SOURCE_PROGRAMS_ONLY"),
("join-source/owner-bindings.json","PASS_ACTUAL_NATIVE_READBACK_SOURCE_ONLY"),
("join-source/reductions.json","PASS_ACTUAL_CPYTHON_CLOSED_READBACK_SOURCE_ONLY"),
("join-source/unified.json","PASS_ACTUAL_CPYTHON_UNIFIED_READBACK_SOURCE_ONLY"),
("diagnostic-source/controls/source-report.json","PASS_ACTUAL_STOPPED_FILE_SOURCE_CONTROLS_ONLY"),
("diagnostic-source/current-producer-bindings.json","PASS_CURRENT_PRODUCER_SOURCE_BINDINGS_ONLY"),
("error-visibility-source/controls/source-report.json","PASS_ACTUAL_CPYTHON_PRIORITY_ERROR_EMITTER_SOURCE_ONLY"),
("public-probe-ancestry-source/source-gate/source-gate-report.json","PASS_EXACT_CURRENT_SOURCE_AND_PROBE_GUARD_ONLY"),
("public-probe-source-gate/source-gate-report.json","PASS_CURRENT_FLOAT32_PUBLIC_SOURCE_WITH_COMPLETE_ANCESTRAL_PROBE_CONTROLS_ONLY"),
("bounded-scheduler-source/report.json","PASS_ACTUAL_BASH_BOUNDED_SCHEDULER_SOURCE_ONLY"),
("float32-regression-source/source-report.json","PASS_EXACT_SEPARATE_FLOAT32_OWNER_HOOK_SOURCE_ONLY"),
("scheduled-binding-source/source-report.json","PASS_ACTUAL_FLOAT32_OWNER_SEVEN_SCHEDULE_SOURCE_ONLY")]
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
        assert (value["complete_input_count"],value["compiled_python"],value["actual_helper_imports"]) == (525,176,7)
        assert (value["complete_literal_routes"],value["source_input_rejections"],value["owner_source_controls"]) == (112,2,343)
        assert value["complete_route_count"] == 17
        assert value["complete_original_route_counts"] == [9,12,10,15,1,1,10,10,4]
        assert value["complete_current_route_counts"] == [8,7,9,1,1,12,1,1]
        assert value["seven_family_binding_rejections"] == 3 and value["current_mode_rejections"] == 1
        assert value["predecessor_c7_classifier_controls"] == 76 and value["predecessor_F64_metadata_controls"] == 126
        assert value["original_Owner_controls"] == 202 and value["current_Float32_controls"] == 141
        assert value["False_graph_mode_grants_full_SOURCE"] is False
        assert (value["complete_parent_routes"],value["complete_current_owner_routes"],value["unchanged_units"]) == (256,64,63)
    elif name == "collector-source/source-gate-summary.json":
        assert (value["declared_inputs"],value["compiled_python"],value["whole_literal_routes"]) == (782,323,24)
        assert (value["actual_SOURCE_processes"],value["distinct_driver_SOURCE_programs"],
                value["actual_original_smoke_processes"]) == (8,6,6)
        assert (value["serialization_controls"],value["adapter_controls"],value["fixture_controls"]) == (96,21,16)
        assert (value["current_SOURCE_processes"],value["ancestral_public_SOURCE_processes"]) == (7,1)
        assert value["canonical_counts"]["files"] == 656 and value["canonical_counts"]["compiled"] == 260
        assert value["complete_native_layout"]["SOURCE_reports_copied_or_relocated"] is False
        assert value["complete_native_layout"]["original_collector_source_paths_preserved"] is True
        assert [row["literal_edits"] for row in value["complete_native_layout_routes"]] == [7,7]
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
        assert value["complete_helper_region_boundary"] == json.loads(r'''{"original_region":{"blob_sha":"02f01002b088a7c062eddbedb8a962a045403319","bytes":2645,"sha256":"3b4c4dc983a5f97d1e5c97ef120888e0c642cef1048656ee620cf3b26731c538"},"helper_body":{"blob_sha":"04b19930080fa83e9b38239e25ce82d48a37ab6c","bytes":2644,"sha256":"4151357874bed4704fe4d0600c25d08e1232367a436d88a5a0ecf30bbb65553c"},"exact_original_separator":{"blob_sha":"8b137891791fe96927ad78e64b0aad7bded08bdc","bytes":1,"sha256":"01ba4719c80b6fe911b091a7c05124b64eeece964e09c058ef8f9805daca546b"},"complete_join_regions":{"core":{"blob_sha":"04b19930080fa83e9b38239e25ce82d48a37ab6c","bytes":2644,"sha256":"4151357874bed4704fe4d0600c25d08e1232367a436d88a5a0ecf30bbb65553c"},"public":{"blob_sha":"04b19930080fa83e9b38239e25ce82d48a37ab6c","bytes":2644,"sha256":"4151357874bed4704fe4d0600c25d08e1232367a436d88a5a0ecf30bbb65553c"},"reduction":{"blob_sha":"04b19930080fa83e9b38239e25ce82d48a37ab6c","bytes":2644,"sha256":"4151357874bed4704fe4d0600c25d08e1232367a436d88a5a0ecf30bbb65553c"}}}''')
    elif name == "join-source/unified.json":
        assert value["complete_join_programs_imported"] == 3 and value["actual_original_supervisor_imported"] is True
        assert value["exact_collector_invocations"] == value["exact_finite_suite_families"] == 7
        assert value["actual_numeric_execution_qualified"] is False
    elif name == "diagnostic-source/controls/source-report.json":
        assert value["complete_primary"] is None and value["complete_errors"] == []
        assert value["actual_consumer_controls"] == len(value["controls"]) == 33
        assert value["actual_unchanged_emitter_controls"] == 2
        assert len(value["complete_fixed_source_readback"]) == 117
        assert len(value["complete_compiled_files"]) == 54
        assert len(value["complete_compiled_workflow_programs"]) == 2
        assert value["whole_bound_ancestral_workflow_programs_match_manifest"] is True
        assert value["actual_native_workflow_compilation_requires_separate_complete_layout_gate"] is True
        assert value["actual_original_consumer_controls"] == 28 and value["actual_priority_controls"] == 5
        assert all(row["status"] == "PASS" for row in value["controls"])
        assert value["actual_native_Owner"] is value["native_requests_sent"] is False
    elif name == "diagnostic-source/current-producer-bindings.json":
        assert value["current_producer_bindings"] == len(value["complete_bindings"]) == 4
        assert all(row["status"] == "PASS" for row in value["complete_bindings"])
        assert value["original_diagnostic_SOURCE_controls"] == 28 and value["original_emitter_controls"] == 2
        assert value["priority_diagnostic_SOURCE_controls"] == 5 and value["all_diagnostic_SOURCE_controls"] == 33
        assert value["original_seven_output_paths_changed"] is value["numerical_qualification_granted"] is False
    elif name == "public-probe-ancestry-source/source-gate/source-gate-report.json":
        assert (value["source_control_count"],value["positive_control_count"],value["rejection_control_count"]) == (30,4,26)
        assert (value["complete_registry_count"],value["complete_compiled_source_count"]) == (624,246)
        assert len(value["guard_controls"]["controls"]) == 18 and len(value["report_binding_controls"]) == 12
    elif name == "public-probe-source-gate/source-gate-report.json":
        assert (value["source_control_count"],value["positive_control_count"],value["rejection_control_count"]) == (42,5,37)
        assert (value["complete_registry_count"],value["complete_compiled_source_count"],
                value["complete_declared_pin_occurrences"]) == (656,260,893)
        assert value["current_report_binding_control_count"] == len(value["report_binding_controls"]) == 12
        assert value["ancestral_probe_source_control_count"] == 30
        assert value["complete_current_public_binding_SOURCE"]["complete_parent_route_count"] == 14
        ancestor=value["complete_original_probe_SOURCE"]
        assert ancestor["actual_original_source_controls"] == 30
        assert ancestor["current_float32_SOURCE_or_native_qualification_transferred"] is False
    elif name == "bounded-scheduler-source/report.json":
        assert value["actual_Bash_syntax"] is True
        assert value["scenario_count"] == len(value["actual_Bash_fixture_scenarios"]) == 9
        assert value["complete_fixture_invocations"] == 63
        assert value["complete_original_collector_function_bytes"] == 26701
        assert value["actual_original_native_collectors_executed"] is False
    elif name == "float32-regression-source/source-report.json":
        assert (value["control_count"],value["positive_controls"],value["rejection_controls"]) == (25,1,24)
        assert len(value["controls"]) == 25 and all(row["value"]["status"] == "PASS" for row in value["controls"])
        assert value["complete_primary"] is None and value["complete_errors"] == []
        assert value["actual_NativeAPI_constructed"] is value["actual_Runtime_constructed"] is False
        assert value["native_requests_sent"] is value["qualification_granted"] is False
        assert value["original164_and29_replaced"] is value["original1320_comparisons180_controls74_empty_replaced"] is False
        assert value["subprocesses_started"] == 0
    elif name == "scheduled-binding-source/source-report.json":
        assert (value["control_count"],value["positive_count"],value["rejection_count"]) == (13,1,12)
        assert len(value["complete_coordinator_controls"]) == 13
        assert all(row["status"] == "PASS" for row in value["complete_coordinator_controls"])
        assert value["all_original_native_predicates_unchanged"] is value["root_bounded_tail_exact"] is True
        assert [row["role"] for row in value["same_job_reports"]] == [
            "original-public-SOURCE","public-probe","bounded-scheduler","seven-source",
            "readback-source","additional-float32-hook"]
        stopped=value["complete_separate_float32_hook_SOURCE"]
        assert stopped["status"] == "PASS_COMPLETE_SEPARATE_HOOK_SOURCE_READBACK_ONLY"
        assert (stopped["source_control_count"],stopped["positive_count"],stopped["rejection_count"],
                stopped["complete_output_files"],stopped["complete_output_directory_count"]) == (25,1,24,51,26)
        assert len(stopped["complete_output_facts"]) == 51 and len(stopped["complete_output_directories"]) == 26
        assert stopped["actual_native"] is stopped["actual_Torch"] is stopped["qualification_granted"] is False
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
assert len(reports) == 15
result=dict(schema="heptatorch.float32-metadata-owner-preservation.complete-native-source-stage.v1",
    status="PASS_ALL_CURRENT_SOURCE_GATES_BEFORE_ANY_HIA_COMPILER",
    complete_reports=reports,complete_source_gate_reports=15,complete_collector_invocations=7,complete_finite_suite_families=7,
    original_numeric_comparisons=1320,original_native_controls=180,original_empty_Owners=74,
    separate_Float32_native_cases_planned=42,separate_Float32_checkpoints_planned=134,separate_empty_Owner_checks_planned=8,
    actual_CPython=True,HIA_compiler_executed=False,native_executed=False,Torch_executed=False,
    full_PyTorch_qualification=False,source_scope_only=True,historical_PASS_transferred=False)
raw=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
path=root/"source-stage-completion.json"
with path.open("xb") as stream:
    assert stream.write(raw)==len(raw)
assert path.read_bytes()==raw
print(result["status"],flush=True)
