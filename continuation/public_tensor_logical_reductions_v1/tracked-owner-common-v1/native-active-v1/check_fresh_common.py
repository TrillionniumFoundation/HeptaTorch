import hashlib, json, os, stat
from pathlib import Path
def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest(),
                bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def whole(path, maximum):
    path=path.absolute()
    assert path==path.resolve(strict=True) and not path.is_symlink()
    with path.open("rb") as stream:
        before=os.fstat(stream.fileno())
        assert stat.S_ISREG(before.st_mode) and 0<=before.st_size<=maximum
        raw=stream.read(maximum+1)
        assert stream.read(1)==b"" and len(raw)==before.st_size
        after=os.fstat(stream.fileno())
    assert all(getattr(before,key)==getattr(after,key) for key in
               ("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
    return raw
directory=Path(os.environ["HIA_COMMON_SOURCE_DIR"]).absolute()
assert directory==directory.resolve(strict=True) and Path.cwd().resolve() not in directory.parents
raw=whole(directory/"controls/source-report.json",1<<26)
report=json.loads(raw)
input_pin=json.loads("{\"path\":\"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/common/pipeline-source-input.json\",\"blob_sha\":\"dce61d61d9f08ffe0536d790ff2de664d6666fdc\",\"bytes\":250432,\"sha256\":\"88c8d1c98f201d1f81c52265ff2f202840df01a27bdbed1743d7a992dd5b0fa2\"}")
fixture_pin=json.loads("{\"path\":\"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/common/fixture-input.json\",\"blob_sha\":\"64d06245b0631e65261186798d712f3e088920f3\",\"bytes\":288300,\"sha256\":\"4c3beecbb3b404d9e6c2059e6e7a021d54e274aab9262c0938c5726192e1caf5\"}")
assert report["schema"]=="heptatorch.public-logical-reductions.tracked-common.actual-pipeline-source.v1"
assert report["status"]=="PASS_ACTUAL_LOGICAL_TRACKED_COMMON_PIPELINE_SOURCE_ONLY"
assert report["pipeline_input"]==input_pin and report["fixture"]==fixture_pin
assert report["actual_CPython"] is True and report["primary_present"] is False
assert report["complete_retention_errors"]==[]
assert report["complete_input_count"]==len(report["complete_inputs"])==len(report["complete_physical_readbacks"])==767
assert report["compiled_python_count"]==len(report["complete_compiled_python"])==300
assert report["actual_imported_helper_count"]==len(report["complete_imported_helpers"])==9
assert [row["complete_literal_edits"] for row in report["complete_literal_routes"]]==[5,10,8,20,1,1,9,6,3]
assert report["actual_gate_prefix"]=="continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/common/"
assert report["input_rejection_control_count"]==len(report["complete_input_rejection_controls"])==2
assert all(row["status"]=="REJECTED" for row in report["complete_input_rejection_controls"])
assert (report["complete_parent_routes"],report["changed_owner_parent_routes"],report["complete_current_owner_routes"],report["unchanged_units"])==(256,4,64,63)
assert report["exact_F64_to_tracked_routes"]==64 and report["exact_c7_to_F64_Owner_routes"]==64
assert report["main"]==dict(all_calls=45478,external_calls=31889,definitions=4047,exports=4030)
assert report["probe"]==dict(all_calls=45486,external_calls=31896,definitions=4048)
assert report["same_job_original_parent_classifier_controls"]==[76,106,193]
assert (report["same_job_tracked_classifier_controls"],report["same_job_tracked_preserve_controls"],report["same_job_tracked_commit_controls"])==(277,97,180)
assert (report["same_job_portable_rejections"],report["same_job_plan_pin_controls"],report["same_job_selector_controls"])==(14,10,3)
assert (report["same_job_logical_method_controls"],report["same_job_logical_composition_controls"],report["same_job_report_json_boundary_controls"])==(322,18,7)
assert report["family_binding_rejection_count"]==len(report["complete_family_binding_rejections"])==3
assert all(row["status"]=="REJECTED" for row in report["complete_family_binding_rejections"])
assert report["logical_binding_rejection_count"]==len(report["complete_original_logical_binding_rejections"])==2
assert all(row["status"]=="REJECTED" for row in report["complete_original_logical_binding_rejections"])
assert report["native_entry_guard_control_count"]==len(report["complete_native_entry_guard_controls"])==8
assert all(row["status"]=="PASS" for row in report["complete_native_entry_guard_controls"])
assert report["all_fifteen_boundary_refusals_passed"] is True and report["native_entrypoints_remain_HELD"] is True
assert report["HIA_support_unit_changed"] is True
assert report["C11_execution_bridge_changed"] is False and report["arithmetic_4019_core_aggregate_changed"] is False
assert report["complete_source_coordinator_derivation"]==json.loads("{\"path\":\"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/common/pipeline-source-derivation.json\",\"blob_sha\":\"93b50693642fae1a0660b2664480db129dd9760e\",\"bytes\":162824,\"sha256\":\"5683530933b7a22d6227615e905c4265a5cd33b1cde0b620117bc33cebbf25c0\"}")
assert report["prior_logical_SOURCE_gate"]==json.loads("{\"path\":\"continuation/actual_collector_terminal_recovery_v1/logical-tracked-report-json-repair-source/3223a65c25a477a7e7369b398bdb614fba6d974b/actual-source-gate.json\",\"blob_sha\":\"f8492dd79749d865d8e99d9b5c4a4cb7c4520b91\",\"bytes\":1876,\"sha256\":\"a5d0d85247693562d5a88e3029f207624621ab102e7df3802dbc7cbc39fd5c0b\"}")
assert report["prior_gate_root_whole_report_scope"] is False
assert report["fresh_same_job_full_report_consumer_required"] is True
family=report["complete_predecessor_seven_family_source_binding"]
assert family["status"]=="PASS_COMPLETE_PREDECESSOR_SEVEN_FAMILY_SOURCE_BINDING_ONLY"
assert family["numeric_scope"]==json.loads("{\"collector_invocations\":7,\"finite_suite_families\":7,\"native_processes\":14,\"reference_processes\":7,\"strict_comparisons\":1320,\"native_controls\":180,\"empty_Owner_proofs\":74,\"shared_cold_builds\":2,\"compiled_units_per_cold\":64,\"build_processes\":130,\"original_probe_preparations\":2,\"case_or_comparator_changes\":false,\"owner_assertions_weakened\":false}")
assert family["actual_native"] is False and family["actual_Torch"] is False
assert family["new_Runtime_or_suite_admitted"] is False and family["old_failure_reclassified"] is False
finite=report["complete_original_logical_finite_binding"]
assert finite["READY"]==json.loads("{\"path\":\"continuation/public_tensor_logical_reductions_v1/native-qualification-v1/READY-source-first.json\",\"blob_sha\":\"f58a6b0771f7ad73c1e26e34117666d42f4cdaf5\",\"bytes\":64002,\"sha256\":\"de71e530a1a704029cec2795cd7d83b53056b356dc44c08ada75419091b4cc54\"}")
assert len(finite["complete_plans"])==8 and len(finite["complete_programs"])==7
assert finite["numeric_scope"]==json.loads("{\"numeric_collectors\":8,\"retained_recipe_calls_per_cold\":768,\"separately_labeled_parser_calls_per_cold\":72,\"total_calls_per_cold\":840,\"two_native_reference_comparisons_if_later_executed\":1680,\"native_cold_comparisons_if_later_executed\":840,\"native_processes_if_later_executed\":16,\"reference_processes_if_later_executed\":8,\"original_child_timeout_seconds\":600,\"actual_native_calls\":0,\"actual_Torch_calls\":0,\"native_workflow_present\":false,\"admitted_composition\":null,\"numeric_entrypoints_reject_before_filesystem\":true,\"whole_public_refusal_Owner_equality_required\":true,\"tracked_refusal_cases_retained\":true,\"mandatory_future_requirement\":\"A separate explicit complete logical canonical/profile/HIA/tracked-metadata Owner composition, fresh current SOURCE successor, and genuine fixed-Torch/native execution. Neither the historical ATen populations, c656 frontend SOURCE nor a626 no-grad metadata SOURCE can qualify this numerical binding.\"}")
assert finite["original_complete_text_files_read"] is True and finite["original_binary_bodies_read"] is False
assert finite["original_native_fixtures_modified"] is False and finite["current_composition_admitted"] is False
assert finite["actual_native"] is False and finite["actual_Torch"] is False
for key in ("actual_HIA_compiler","actual_native","actual_Torch","numerical_qualification_transferred","full_PyTorch_qualification"):
    assert report[key] is False
assert report["current_Runtime_constructor_and_qualifier_remain_HELD"] is True
owner_raw=whole(directory/"logical-controls/tracked-owner-source/source-report.json",1<<24)
assert identity(owner_raw)==report["complete_fresh_owner_source_report"]["identity"]
owner=json.loads(owner_raw)
assert owner["schema"]=="heptatorch.tracked-metadata-owner-preservation.actual-source-admission.v1"
assert owner["status"]=="PASS_ACTUAL_TRACKED_METADATA_OWNER_CPYTHON_SOURCE_ONLY"
assert owner["source_input"]==json.loads("{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/source-input.json\",\"blob_sha\":\"df7cf8eca15cf682360f3ff5b2a7a6ae1a345935\",\"bytes\":66185,\"sha256\":\"275eb341aa7a01b42a7397c2b01458a974ed67947c759e9d0e4de157bf38f8cf\"}")
assert owner["primary_present"] is False and owner["complete_retention_errors"]==[]
assert (owner["portable_rejection_control_count"],owner["source_classifier_control_count"],owner["original_plan_pin_boundary_control_count"])==(14,277,10)
assert (owner["predecessor_source_classifier_control_count"],owner["f64_predecessor_source_classifier_control_count"],owner["floating_predecessor_source_classifier_control_count"])==(76,106,193)
assert (owner["source_classifier_positive_count"],owner["source_classifier_fallback_count"])==(97,180)
assert owner["actual_parent_all375_control_rows_replayed"] is True
assert owner["original_Bool_I64_value98_domain_unchanged"] is True and owner["current_predecessor_complete_inverse_verified"] is True
for key in ("actual_HIA_compiler","actual_native","actual_Torch","native_qualification_granted","full_PyTorch_qualification","public_whole_call_refusal_qualification"):
    assert owner[key] is False
logical_raw=whole(directory/"logical-controls/source-report.json",1<<24)
assert identity(logical_raw)==report["complete_fresh_logical_source_report"]["identity"]
logical=json.loads(logical_raw)
logical_gate_raw=whole(directory/"logical-controls/gate-summary.json",1<<24)
assert identity(logical_gate_raw)==report["complete_fresh_logical_final_gate"]["identity"]
logical_gate=json.loads(logical_gate_raw)
assert logical_gate==report["complete_fresh_logical_final_gate_value"]
assert logical_gate["status"]==logical["status"]=="PASS_ACTUAL_CPYTHON_LOGICAL_TRACKED_OWNER_SOURCE_ONLY"
assert logical_gate["whole_same_job_main_and_tracked_reports_read"] is True
assert logical_gate["current_constructor_and_qualifier_are_HELD"] is True
assert (logical_gate["method_controls"],logical_gate["composition_controls"],logical_gate["report_json_boundary_controls"])==(322,18,7)
assert logical["complete_input_identity"]=={key:value for key,value in json.loads("{\"path\":\"continuation/public_tensor_logical_reductions_v1/tracked-owner-composition-v1/fixture-input.json\",\"blob_sha\":\"10d117754c3c9583f2f5e95ee9b36ba9e80c5d44\",\"bytes\":219192,\"sha256\":\"96b344ad817912df54e6f34726078694eddf6da81f9301e980086007a9953d57\"}").items() if key!="path"}
assert logical_gate["complete_report"]["identity"]==identity(logical_raw)
assert logical_gate["report_json_boundary_report"]==logical["report_json_boundary_report"]
boundary_raw=whole(directory/"logical-controls/report-json-boundary-controls/report.json",1<<24)
assert identity(boundary_raw)==logical["report_json_boundary_report"]["identity"]
assert logical_gate["method_report_tuple_field_count"]==logical["method_report_tuple_field_count"]
for name,fact in report["complete_source_readmission_outputs"].items():
    saved=whole(directory/"controls"/name,1<<26)
    assert identity(saved)==fact["identity"]
descriptor_raw=whole(directory/"controls/complete-ancestor-descriptor-controls.json",1<<26)
descriptor_controls=json.loads(descriptor_raw)
assert descriptor_controls==report["complete_ancestor_descriptor_controls"]
assert descriptor_controls["status"]=="PASS_ACTUAL_FIXED_DESCRIPTOR_BOUNDARY_SOURCE_ONLY"
assert descriptor_controls["control_count"]==len(descriptor_controls["controls"])==12
assert [len(row["details"]) for row in descriptor_controls["controls"]]==[73,73,87,73,73,73,73,73,73,42,4,2]
assert all(row["status"]=="PASS" for row in descriptor_controls["controls"])
assert (descriptor_controls["positive_full_descriptor_cases"],descriptor_controls["original_four_field_refusals"],
        descriptor_controls["changed_descriptor_refusals_before_delegation"],
        descriptor_controls["canonical_unknown_identity_refusals"],descriptor_controls["total_refusal_cases"],
        descriptor_controls["exact_canonical_delegations"])==(73,73,569,4,646,150)
assert descriptor_controls["actual_CPython"] is True and descriptor_controls["actual_file_IO"] is True
assert all(descriptor_controls[key] is False for key in
           ("actual_HIA_compiler","actual_native","actual_Torch","numerical_qualification"))
assert report["all_descriptor_boundary_controls_passed"] is True
assert (report["descriptor_control_count"],report["descriptor_positive_cases"],report["descriptor_refusal_cases"],
        report["descriptor_allowlist_occurrences"],report["descriptor_distinct_physical_paths"])==(12,73,646,358,73)
descriptor_readback=report["complete_ancestor_descriptor_readback"]
readmission_raw=whole(directory/"controls/complete-source-readmission.json",1<<26)
assert json.loads(readmission_raw)["exact_ancestor_descriptor_readback"]==descriptor_readback
tested_inventory=descriptor_controls["complete_inventory"]
for key in ("schema","source_containers","selected_consumer_positions","decorated_descriptor_occurrences",
            "canonical_descriptor_occurrences","unique_full_descriptors","distinct_physical_paths","duplicate_aliases",
            "occurrences_by_container","bindings","source_descriptor_bytes_changed","unknown_metadata_accepted",
            "original_four_field_reader_changed"):
    assert descriptor_readback[key]==tested_inventory[key]
assert descriptor_readback["all_fixed_decorated_paths_read"] is True
assert descriptor_readback["actual_distinct_decorated_paths"]==73
assert descriptor_readback["actual_decorated_request_count"]>=73
assert (descriptor_readback["selected_consumer_positions"],descriptor_readback["decorated_descriptor_occurrences"],
        descriptor_readback["canonical_descriptor_occurrences"],descriptor_readback["unique_full_descriptors"],
        descriptor_readback["distinct_physical_paths"],descriptor_readback["duplicate_aliases"])==(394,358,36,73,73,285)
assert all(descriptor_readback[key] is False for key in
           ("source_descriptor_bytes_changed","unknown_metadata_accepted","original_four_field_reader_changed"))
descriptor_sources=json.loads("{\"numerical_bundle\":{\"path\":\"continuation/f64_mean_ad_v1/avx2-reduction-order-v1/reduction-bundle.json\",\"blob_sha\":\"35f1745c1c24c2ff132d734d58de3dc59480690f\",\"bytes\":44478,\"sha256\":\"b61058db27b874018d6f0002c671b9e72d2e3c167fe2cd9b88c72e991ec15d4d\"},\"export_units\":{\"path\":\"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/complete-64-unit-inputs.json\",\"blob_sha\":\"638f87aedf5d2df45785e81ba50bb8ac40079c8b\",\"bytes\":126272,\"sha256\":\"6f83aeb2ab553076e889dfdd56490ffb1db68199f7229f7acbbdffa05747f583\"},\"portable_parent_units\":{\"path\":\"continuation/f64_mean_avx2_order_union_v1/complete-64-unit-inputs.json\",\"blob_sha\":\"e219140fc783e1c89b7b356aa051e109cd6c9059\",\"bytes\":126218,\"sha256\":\"974144e120981682f6401a90fbc6e77a288f833f460065405fdb682bb8412c5e\"},\"base_contract\":{\"path\":\"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/contract.json\",\"blob_sha\":\"191540daad5585891282fffd02662cdc661b0a61\",\"bytes\":252799,\"sha256\":\"8de57c1a1b4e30bb846f90b6539b247959f848c11103aa40dc98ff7fc207dd7c\"},\"aggregate_parts\":{\"blob_sha\":\"eda313485ff85b8214029e293ba19eb374168240\",\"bytes\":3254,\"path\":\"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/complete-plan.json.parts-manifest.json\",\"sha256\":\"a84a92dcca0cea380f75c4f9e96360a85292ea940d2ca9c3f825398a35922033\"}}")
checkout=Path.cwd().resolve(strict=True)
assert checkout==Path(os.environ["GITHUB_WORKSPACE"]).resolve(strict=True)/".frontend"
registry={pin["path"]:pin for pin in report["complete_inputs"]}
source_objects={}
for role,pin in descriptor_sources.items():
    assert registry[pin["path"]]==pin
    source_bytes=whole(checkout/pin["path"],1<<20)
    assert identity(source_bytes)=={key:pin[key] for key in ("blob_sha","bytes","sha256")}
    source_objects[role]=json.loads(source_bytes)
assert descriptor_readback["source_containers"]==[
    dict(role=role,pin=pin,whole_original_bytes_verified=True) for role,pin in descriptor_sources.items()]
pin_fields={"path","blob_sha","bytes","sha256"}
expected_aliases={}
def add_descriptor(role,pointer,value):
    if set(value)!=pin_fields:
        expected_aliases[(role,pointer)]=value
for key in ("original_function_provider_unit58","proposed_new_provider_unit57"):
    add_descriptor("numerical_bundle","/"+key,source_objects["numerical_bundle"][key])
for index,row in enumerate(source_objects["export_units"]["complete_units"]):
    for population in ("base","typed_parent","mean_parent","parent_union","candidate"):
        add_descriptor("export_units","/complete_units/%d/%s"%(index,population),row[population])
for index,row in enumerate(source_objects["portable_parent_units"]["complete_units"]):
    add_descriptor("portable_parent_units","/complete_units/%d/candidate"%index,row["candidate"])
add_descriptor("base_contract","/probe",source_objects["base_contract"]["probe"])
for index,row in enumerate(source_objects["aggregate_parts"]["complete_ordered_parts"]):
    add_descriptor("aggregate_parts","/complete_ordered_parts/%d"%index,row)
assert len(expected_aliases)==358
seen_aliases=set()
seen_paths=set()
for binding in descriptor_readback["bindings"]:
    descriptor=binding["descriptor"]
    canonical=binding["canonical_pin"]
    assert set(canonical)==pin_fields and canonical=={key:descriptor[key] for key in pin_fields}
    assert canonical==registry[canonical["path"]] and canonical["path"] not in seen_paths
    seen_paths.add(canonical["path"])
    for origin in binding["provenance"]:
        key=(origin["source_role"],origin["json_pointer"])
        assert key in expected_aliases and key not in seen_aliases
        original=expected_aliases[key]
        assert set(descriptor)==set(original)
        assert all(type(descriptor[field]) is type(original[field]) and descriptor[field]==original[field]
                   for field in original)
        seen_aliases.add(key)
assert seen_aliases==set(expected_aliases) and len(seen_paths)==73
assert set(row["path"] for row in descriptor_readback["actual_decorated_requests"])==seen_paths
assert all(type(row["requests"]) is int and row["requests"]>0
           for row in descriptor_readback["actual_decorated_requests"])
assert sum(row["requests"] for row in descriptor_readback["actual_decorated_requests"])==descriptor_readback["actual_decorated_request_count"]
assert identity(descriptor_raw)==report["complete_source_readmission_outputs"]["complete-ancestor-descriptor-controls.json"]["identity"]
gate_raw=whole(directory/"controls/source-gate.json",1<<20)
gate=json.loads(gate_raw)
assert gate["schema"]=="heptatorch.public-logical-reductions.tracked-common.source-gate.v1"
assert gate["status"]==report["status"] and gate["complete_report"]["identity"]==identity(raw)
assert gate["pipeline_input"]==input_pin and gate["complete_inputs"]==767 and gate["compiled_Python"]==300
assert gate["whole_same_job_logical_and_tracked_reports_read"] is True
assert gate["native_entrypoints_remain_HELD"] is True and gate["current_Runtime_and_qualifier_remain_HELD"] is True
assert gate["prior_gate_root_whole_main_or_tracked_report"] is False and gate["prior_logical_SOURCE_gate"]==report["prior_logical_SOURCE_gate"]
assert (gate["complete_imported_helpers"],gate["code_fixture_routes"],gate["complete_code_fixture_literal_edits"])==(9,9,63)
assert (gate["complete_four_parent_routes"],gate["complete_F64_to_tracked_routes"])==(256,64)
assert (gate["native_entry_guard_controls"],gate["input_rejections"],gate["original_family_rejections"],gate["original_logical_binding_rejections"])==(8,2,3,2)
assert (gate["original_logical_plans"],gate["original_logical_calls_per_cold"])==(8,840)
assert gate["all_descriptor_boundary_controls_passed"] is True
assert (gate["descriptor_control_count"],gate["descriptor_positive_cases"],gate["descriptor_refusal_cases"],
        gate["descriptor_allowlist_occurrences"],gate["descriptor_distinct_physical_paths"])==(12,73,646,358,73)
assert gate["complete_ancestor_descriptor_controls"]==report["complete_source_readmission_outputs"]["complete-ancestor-descriptor-controls.json"]
assert gate["complete_fresh_logical_source_report"]==report["complete_fresh_logical_source_report"]
assert gate["complete_fresh_owner_source_report"]==report["complete_fresh_owner_source_report"]
assert gate["complete_fresh_logical_final_gate"]==report["complete_fresh_logical_final_gate"]
for key in ("actual_HIA_compiler","actual_native","actual_Torch","native_qualification_granted","full_PyTorch_qualification"):
    assert gate[key] is False
assert gate["actual_CPython"] is True and gate["source_only"] is True
assert whole(directory/"controls/source-report.json",1<<26)==raw
assert whole(directory/"logical-controls/source-report.json",1<<24)==logical_raw
assert whole(directory/"logical-controls/tracked-owner-source/source-report.json",1<<24)==owner_raw
assert whole(directory/"logical-controls/gate-summary.json",1<<24)==logical_gate_raw
assert whole(directory/"controls/source-gate.json",1<<20)==gate_raw
summary=dict(schema="heptatorch.public-logical-reductions.tracked-common.pipeline-source-summary.v1",
    status=report["status"],complete_report=identity(raw),pipeline_input=report["pipeline_input"],
    fixture=report["fixture"],complete_fresh_owner_source_report=identity(owner_raw),
    complete_fresh_logical_source_report=identity(logical_raw),complete_common_source_gate=identity(gate_raw),
    complete_input_count=767,compiled_python=300,actual_helper_imports=9,
    complete_literal_routes=63,complete_code_fixture_routes=9,native_entry_guards=8,
    source_input_rejections=2,seven_family_binding_rejections=3,original_logical_binding_rejections=2,
    tracked_source_controls=277,tracked_preserve_controls=97,tracked_commit_controls=180,
    predecessor_classifier_controls=[76,106,193],portable_rejections=14,plan_pin_controls=10,selector_controls=3,
    logical_method_controls=322,logical_composition_controls=18,report_json_boundary_controls=7,
    observed_method_report_tuple_fields=logical["method_report_tuple_field_count"],
    original_seven_family_numeric_scope=family["numeric_scope"],
    original_logical_finite_numeric_scope=finite["numeric_scope"],new_Runtime_or_suite_admitted=False,
    complete_parent_routes=256,complete_current_owner_routes=64,complete_F64_to_tracked_routes=64,unchanged_units=63,
    prior_logical_SOURCE_gate=report["prior_logical_SOURCE_gate"],prior_root_whole_main_or_tracked_report=False,
    whole_same_job_logical_and_tracked_reports_read=True,native_entrypoints_remain_HELD=True,
    descriptor_control_count=12,descriptor_positive_cases=73,descriptor_refusal_cases=646,
    descriptor_allowlist_occurrences=358,descriptor_distinct_physical_paths=73,
    whole_original_descriptor_allowlist_rechecked=True,
    source_only=True,actual_CPython=True,actual_HIA_compiler=False,actual_native=False,actual_Torch=False,
    numerical_qualification_granted=False,full_PyTorch_qualification=False)
data=(json.dumps(summary,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
path=directory/"source-summary.json"
with path.open("xb") as stream:
    assert stream.write(data)==len(data)
    stream.flush()
    os.fsync(stream.fileno())
assert whole(path,1<<20)==data
print(json.dumps(summary,sort_keys=True))
