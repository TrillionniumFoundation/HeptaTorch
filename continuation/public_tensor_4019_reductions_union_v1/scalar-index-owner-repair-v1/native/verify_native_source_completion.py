import hashlib,json,os
from pathlib import Path
root=Path(os.environ["UNION_SCOPE"])
fixed=[
("complete-checkout-readback.json","PASS_BOTH_COMPLETE_CHECKOUTS_AND_ALL_CURRENT_SOURCE_COMPILES_ONLY"),
("source-activation/report.json","PASS_FIXED_OWNER_SOURCE_EVIDENCE_BOUND_FRESH_NATIVE_GATES_STILL_REQUIRED"),
("owner-pipeline-source/source-summary.json","PASS_ACTUAL_OWNER_SUCCESSOR_PIPELINE_SOURCE_ONLY"),
("collector-source/source-gate-summary.json","PASS_ACTUAL_OWNER_SUCCESSOR_SEVEN_SOURCE_PROGRAMS_ONLY"),
("join-source/owner-bindings.json","PASS_ACTUAL_NATIVE_READBACK_SOURCE_ONLY"),
("join-source/reductions.json","PASS_ACTUAL_CPYTHON_CLOSED_READBACK_SOURCE_ONLY"),
("join-source/unified.json","PASS_ACTUAL_CPYTHON_UNIFIED_READBACK_SOURCE_ONLY"),
("diagnostic-source/controls/source-report.json","PASS_ACTUAL_STOPPED_FILE_SOURCE_CONTROLS_ONLY"),
("diagnostic-source/current-producer-bindings.json","PASS_CURRENT_PRODUCER_SOURCE_BINDINGS_ONLY")]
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
        assert value["complete_actual_source_report_count"] == len(value["complete_actual_source_reports"]) == 6
        assert value["fresh_same_job_gates_required"] is True
        assert value["prior_numerical_qualification_transferred"] is False
        assert value["indexed_child_bodies_not_claimed_read"] is True
    elif name == "owner-pipeline-source/source-summary.json":
        assert (value["complete_input_count"],value["compiled_python"],value["actual_helper_imports"]) == (416,139,7)
        assert (value["complete_literal_routes"],value["source_input_rejections"],value["owner_source_controls"]) == (53,2,95)
        assert (value["complete_parent_routes"],value["complete_current_owner_routes"],value["unchanged_units"]) == (256,64,63)
    elif name == "collector-source/source-gate-summary.json":
        assert (value["declared_inputs"],value["compiled_python"],value["whole_literal_routes"]) == (615,248,23)
        assert (value["actual_SOURCE_processes"],value["distinct_driver_SOURCE_programs"],
                value["actual_original_smoke_processes"]) == (7,6,6)
        assert (value["serialization_controls"],value["adapter_controls"],value["fixture_controls"]) == (96,21,16)
        assert value["complete_native_layout"]["SOURCE_reports_copied_or_relocated"] is False
        assert value["complete_native_layout"]["original_collector_source_paths_preserved"] is True
        assert [row["literal_edits"] for row in value["complete_native_layout_routes"]] == [8,3]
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
        assert value["complete_helper_region_boundary"] == json.loads(r'''{"original_region":{"blob_sha":"47a3801dae67c04ccc07dd8253c6184a87a42a70","bytes":2587,"sha256":"ff8f7ff8bb8b8228f8e0289329c8ec0f2317018b80fb2278205a8d493043c98c"},"helper_body":{"blob_sha":"fcc712fcea15de2ce6cc9311aa0280ff1ab5757e","bytes":2586,"sha256":"b2c6e4da2e441cb793523d12aa48545915bafc256878e08eae0190fb0764832d"},"exact_original_separator":{"blob_sha":"8b137891791fe96927ad78e64b0aad7bded08bdc","bytes":1,"sha256":"01ba4719c80b6fe911b091a7c05124b64eeece964e09c058ef8f9805daca546b"},"complete_join_regions":{"core":{"blob_sha":"fcc712fcea15de2ce6cc9311aa0280ff1ab5757e","bytes":2586,"sha256":"b2c6e4da2e441cb793523d12aa48545915bafc256878e08eae0190fb0764832d"},"public":{"blob_sha":"fcc712fcea15de2ce6cc9311aa0280ff1ab5757e","bytes":2586,"sha256":"b2c6e4da2e441cb793523d12aa48545915bafc256878e08eae0190fb0764832d"},"reduction":{"blob_sha":"fcc712fcea15de2ce6cc9311aa0280ff1ab5757e","bytes":2586,"sha256":"b2c6e4da2e441cb793523d12aa48545915bafc256878e08eae0190fb0764832d"}}}''')
    elif name == "join-source/unified.json":
        assert value["complete_join_programs_imported"] == 3 and value["actual_original_supervisor_imported"] is True
        assert value["exact_collector_invocations"] == value["exact_finite_suite_families"] == 7
        assert value["actual_numeric_execution_qualified"] is False
    elif name == "diagnostic-source/controls/source-report.json":
        assert value["complete_primary"] is None and value["complete_errors"] == []
        assert value["actual_consumer_controls"] == len(value["controls"]) == 28
        assert value["actual_unchanged_emitter_controls"] == 2
        assert len(value["complete_fixed_source_readback"]) == 55
        assert len(value["complete_compiled_files"]) == 27
        assert len(value["complete_compiled_workflow_programs"]) == 2
        assert value["whole_current_workflow_programs_match_manifest"] is True
        assert all(row["status"] == "PASS" for row in value["controls"])
        assert value["actual_native_Owner"] is value["native_requests_sent"] is False
    elif name == "diagnostic-source/current-producer-bindings.json":
        assert value["current_producer_bindings"] == len(value["complete_bindings"]) == 4
        assert all(row["status"] == "PASS" for row in value["complete_bindings"])
        assert value["original_diagnostic_SOURCE_controls"] == 28 and value["original_emitter_controls"] == 2
        assert value["original_seven_output_paths_changed"] is value["numerical_qualification_granted"] is False
    reports.append(dict(path=str(path),status=status,bytes=len(raw),
        sha256=hashlib.sha256(raw).hexdigest(),
        blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()))
assert len(reports) == 9
result=dict(schema="heptatorch.scalar-index-owner-repair.complete-native-source-stage.v1",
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
