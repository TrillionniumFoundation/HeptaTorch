import hashlib, json, os, types
from pathlib import Path
def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
                blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())
FIXED=json.loads(r'''{"program":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/source_collectors.py","blob_sha":"4498f33af2659ef76243cb4f32d2dc326e99dea1","bytes":104524,"sha256":"dd69043ef9879c25299990f467f4005d8a54e78a8faa7d6c1620ed57937b8171"},"input":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/source-input.json","blob_sha":"4fe090bdaac368560f1de8492a1bd61c5dc63f45","bytes":201717,"sha256":"ab422098dafa2f1ab97a0dd26e321453cb07eeda3b3e4e1bb8ea977ce67ac0ca"},"derivation":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/derivation-native-source-layout.json","blob_sha":"dfc35dcb05b448f1716daad0f952042f70300dfa","bytes":394377,"sha256":"5aaaf43a291a33575d288a9c149b4ff699066da0609fed25eca1fab65e68a714"},"standalone_program":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/collector-source/source_collectors.py","blob_sha":"c60d04c84283b7b0da9168734f24249d58cea225","bytes":102560,"sha256":"d7d7060d97d337924829b04d584dbcf05f4deba35fe70df9bb2d7a1bf98cbd0e"},"standalone_input":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/collector-source/source-input.json","blob_sha":"155c9705f27d359c5f5b08b578e63f01ec5af182","bytes":201107,"sha256":"3650c2ceb7f9ff1a8d4bd8c015ce39f3fae21cb27c1549f85a6f099a3b3b69af"}}''')
root=Path.cwd().resolve(strict=True)
directory=Path(os.environ["OWNER_COLLECTOR_SOURCE_DIR"])
assert directory.resolve(strict=True)==directory and not directory.is_relative_to(root)
def fixed(pin):
    path=root/pin["path"]
    assert path.resolve(strict=True)==path and not path.is_symlink()
    raw=path.read_bytes()
    assert identity(raw)=={key:pin[key] for key in ("blob_sha","bytes","sha256")} and path.read_bytes()==raw
    return raw
program=fixed(FIXED["program"])
declared=json.loads(fixed(FIXED["input"]))
C=types.ModuleType("exact_current_Owner_seven_collector_SOURCE_gate")
C.__file__=str(root/FIXED["program"]["path"])
exec(compile(program,C.__file__,"exec",dont_inherit=True,optimize=0),C.__dict__)
assert C.FIXED==declared["fixed"] and declared["program"]==FIXED["program"]
layout_inputs=C.Inputs(root)
layout_proof=C.decode(layout_inputs.read(FIXED["derivation"]))
assert layout_proof["schema"]=="heptatorch.scalar-index-owner-repair.native-source-layout-derivation.v1"
assert layout_proof["source_reports_copied_or_relocated"] is False
assert [row["role"] for row in layout_proof["routes"]]==["source-program","source-input"]
layout_routes=[]
for row,before,after in zip(layout_proof["routes"],
        (FIXED["standalone_program"],FIXED["standalone_input"]),
        (FIXED["program"],FIXED["input"]),strict=True):
    layout_routes.append(C.exact_route(layout_inputs,row,before,after))
assert [row["literal_edits"] for row in layout_routes]==[8,3]
layout_records=layout_inputs.recheck()
assert directory.name=="collector-source" and directory.parent==Path(os.environ["UNION_SCOPE"])
expected_layout=dict(scope=str(directory.parent),coordinator=str(directory),
    directories={label:str(C.native_source_directory(directory,label)) for label in C.NATIVE_SOURCE_DIRECTORIES},
    original_collector_source_paths_preserved=True,SOURCE_reports_copied_or_relocated=False)
raw,fact=C.whole(directory/"checked-source-report.json",limit=C.SOURCE_REPORT_LIMIT)
report=C.decode(raw)
assert report["schema"]=="heptatorch.scalar-index-owner-repair.seven-collector-source.v1"
assert report["status"]=="PASS_ACTUAL_OWNER_SUCCESSOR_SEVEN_COLLECTOR_SOURCE_ONLY"
assert report["source_checker"]==FIXED["program"] and report["source_input"]==FIXED["input"]
assert report["native_output_layout"]==expected_layout
assert report["actual_CPython"] is report["source_only"] is True
assert report["primary_present"] is False and report["complete_retention_errors"]==[]
assert report["all_complete_source_inputs_unchanged"] is True
assert report["compiled_python"]==[pin for pin in declared["files"] if pin["path"].endswith(".py")]
assert len(report["compiled_python"])==declared["complete_python_count"]==248
assert report["complete_declared_input_count"]==declared["complete_input_count"]==615
assert len(report["complete_literal_routes"])==23
assert len(report["complete_definition_preservation"])==6
assert set(report["complete_numeric_binding_routes"])=={"public_mean","public_interfaces","f32","arg"}
assert all(row["status"]=="PASS_COMPLETE_SOURCE_BINDINGS_ONLY" for row in report["complete_numeric_binding_routes"].values())
for key in ("actual_native","actual_Torch","actual_HIA_compiler","numerical_tensor_math_performed",
            "numerical_modes_invoked","full_PyTorch_qualification","source_only_qualification_transferred",
            "originalF32_three_domain_refusals_claimed_passed","numeric_Runtime_or_Tensor_constructed"):
    assert report[key] is False
def retained(record, relative):
    raw,actual=C.whole(directory/relative,record["identity"],C.SOURCE_REPORT_LIMIT)
    assert actual==record
    return C.decode(raw)
replay=retained(report["complete_source_replay_file"],"source-replay.json")
assert replay["schema"]=="heptatorch.scalar-index-owner-repair.collector-source-replay.v1"
assert replay["status"]=="PASS_ACTUAL_CPYTHON_WHOLE_LITERAL_REPLAY_AND_COMPILE_ONLY"
assert replay["complete_literal_routes"]==report["complete_literal_routes"]
assert replay["complete_definition_preservation"]==report["complete_definition_preservation"]
assert replay["complete_numeric_binding_routes"]==report["complete_numeric_binding_routes"]
assert replay["compiled_python"]==report["compiled_python"]
assert replay["actual_CPython"] is True and replay["actual_native"] is replay["actual_Torch"] is False
admitted=report["complete_adapter_and_binding_controls"]
controls=retained(admitted["file"],"adapter-binding-controls.json")
assert controls["schema"]=="heptatorch.scalar-index-owner-repair.actual-adapter-source-controls.v1"
assert controls["status"]=="PASS_ACTUAL_ADAPTER_AND_BINDING_SOURCE_CONTROLS_ONLY"
assert controls["actual_CPython"] is controls["explicit_source_dictionary_fixtures"] is True
assert (controls["adapter_control_count"],controls["adapter_positive_count"],controls["adapter_rejection_count"])==(21,7,14)
assert (controls["fixture_control_count"],controls["fixture_positive_count"],controls["fixture_rejection_count"])==(16,4,12)
assert len(controls["complete_adapter_controls"])==21 and len(controls["complete_fixture_controls"])==16
assert len(controls["actual_original_modules_imported"])==7
assert controls["actual_original_modules_imported"]==admitted["complete_imported_adapters"]
assert all(row["status"]=="PASS" for row in controls["complete_adapter_controls"]+controls["complete_fixture_controls"])
for key in ("actual_native","actual_Torch","actual_HIA_compiler","Runtime_constructed","Owner_constructed",
            "numerical_qualification_claimed"):
    assert controls[key] is False
assert report["all_serialization_controls_passed"] is True
assert report["serialization_total_controls"]==96
assert [row["group"] for row in report["complete_serialization_controls"]]==["core","public","reductions"]
for row,labels in zip(report["complete_serialization_controls"],
                      (("core_mean","core_typed"),("public_mean","public_interfaces"),("f32","arg")),strict=True):
    assert row["labels"]==list(labels) and row["total_control_count"]==32 and row["actual_driver_count"]==2
    value=retained(row["complete_report_file"],"serialization-groups/"+row["group"]+"/serialization-controls/serialization-report.json")
    assert value["schema"]=="heptatorch.serialized-return.actual-cpython-source-controls.v1"
    assert value["status"]=="PASS_ACTUAL_CPYTHON_SERIALIZATION_SOURCE_ONLY"
    assert value["total_control_count"]==32 and value["actual_driver_count"]==2
    assert set(value["helpers"])==set(labels) and value["actual_original_file_IO"] is value["actual_CPython"] is True
    assert value["helper_positive_control_count"]==4 and value["helper_rejection_control_count"]==16
    assert value["original_guard_control_count"]==2
    assert row["actual_progress_positive_control_count"]==8 and row["actual_progress_rejection_control_count"]==2
    for key in ("actual_native","actual_Torch","actual_HIA_compiler","native_objects_constructed",
                "historical_native_run_reclassified"):
        assert value[key] is False
assert report["actual_SOURCE_processes"]==7 and report["actual_original_supervisor_smoke_processes"]==6
assert [row["collector"] for row in report["collectors"]]==list(C.COLLECTOR_ORDER)
assert report["original_boundary_controls_by_collector"]=={name:32 for name in C.COLLECTOR_ORDER}
for row in report["collectors"]:
    label=row["collector"]
    assert row["status"]=="PASS_ACTUAL_FIXED_COLLECTOR_SOURCE_ONLY" and row["complete_retention_errors"]==[]
    assert row["driver"]==C.FIXED[label]["driver"] and row["fixture"]==C.FIXED[label]["fixture"]
    fixture=json.loads(fixed(C.FIXED[label]["fixture"]))
    assert C.validate_source_report(label,fixture,C.native_source_directory(directory,label)/"source-preflight")==row["actual_source_validation"]
    assert C.original_process(row["original_supervisor_receipt"],row["argv"],C.native_source_directory(directory,label)/"source-process")==row["complete_original_process"]
public=report["complete_public_SOURCE"]
assert public["status"]=="PASS_ACTUAL_CURRENT_PUBLIC_SOURCE_ONLY" and public["complete_retention_errors"]==[]
assert public["program"]==C.FIXED["canonical_source_program"] and public["fixture"]==C.FIXED["canonical_source_fixture"]
assert C.original_process(public["original_supervisor_receipt"],public["argv"],C.native_source_directory(directory,"public_source")/"source-process")==public["complete_original_process"]
assert report["canonical_public_SOURCE_counts"]==dict(files=552,compiled=215,imports=5,classes=44,refusals=13,
                                                    component_mutations=5,scalar_behavior=75,terminal_provenance=14)
readback=retained(report["complete_input_readback_file"],"complete-input-readback.json")
expected={str(root/pin["path"]):pin for pin in declared["files"]}
expected[str(root/FIXED["input"]["path"])]=FIXED["input"]
assert set(readback["complete_inputs"])==set(expected)
for path,row in readback["complete_inputs"].items():
    assert row["pin"]==expected[path]
    body,again=C.whole(Path(path),row["pin"])
    assert again==row["fact"]
assert C.whole(directory/"checked-source-report.json",fact["identity"])[1]==fact
source_summary=dict(schema="heptatorch.scalar-index-owner-repair.seven-collector-source-gate.v1",
    status="PASS_ACTUAL_OWNER_SUCCESSOR_SEVEN_SOURCE_PROGRAMS_ONLY",complete_source_report=fact,
    compiled_python=248,declared_inputs=615,readback_inputs=len(expected),whole_literal_routes=23,
    actual_SOURCE_processes=7,distinct_driver_SOURCE_programs=6,original_boundary_controls_each=32,
    actual_original_smoke_processes=6,serialization_controls=96,adapter_controls=21,fixture_controls=16,
    canonical_counts=report["canonical_public_SOURCE_counts"],actual_CPython=True,actual_native=False,
    complete_native_layout=expected_layout,complete_native_layout_routes=layout_routes,
    complete_native_layout_inputs=layout_records,
    actual_Torch=False,actual_HIA_compiler=False,numerical_qualification_claimed=False)

import hashlib, json
from pathlib import Path
def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
                blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())
directory=C.native_source_directory(Path(os.environ["OWNER_COLLECTOR_SOURCE_DIR"]),"public_source")
path=directory/"controls/source-controls-report.json"
raw=path.read_bytes()
assert path.read_bytes()==raw
report=json.loads(raw)
assert report["schema"]=="heptatorch.scalar-index-owner-repair.public-source-controls.v1"
assert report["status"]=="PASS_SOURCE_IMPORT_CONTROLS_ONLY"
assert report["actual_CPython"] is True and report["primary_present"] is False
assert report["complete_fixture_identity"]=={"blob_sha":"da99949c66272f7275b08eded74960154c2d172e","bytes":238643,"sha256":"49d0a2825f9d34a4188e0e0e9332c95bedba278bf9c60b6ca1b9a89b560d0f13"}
fixture_path=Path("continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/public/fixture-input.json")
fixture_raw=fixture_path.read_bytes()
assert identity(fixture_raw)=={"blob_sha":"da99949c66272f7275b08eded74960154c2d172e","bytes":238643,"sha256":"49d0a2825f9d34a4188e0e0e9332c95bedba278bf9c60b6ca1b9a89b560d0f13"}
fixture=json.loads(fixture_raw)
component_path=Path(fixture["runtime_loading_component"]["path"])
component_raw=component_path.read_bytes()
assert identity(component_raw)=={"blob_sha":"b0a6e50dc6cbeade098cd3815a8296e526306b4c","bytes":187291,"sha256":"5390873f743ffbd590167de275fc20a740f26a5ca85506ef089c317935d9dc80"}
component=json.loads(component_raw)
assert report["complete_runtime_loading_component"]=={"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/public/runtime-loading-component.json","blob_sha":"b0a6e50dc6cbeade098cd3815a8296e526306b4c","bytes":187291,"sha256":"5390873f743ffbd590167de275fc20a740f26a5ca85506ef089c317935d9dc80"}
assert fixture["candidate"]=={"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/public/candidate-tensors.py","blob_sha":"d61df06c0e55bb88dccfaeac6895d6ece686657c","bytes":151023,"sha256":"656d4de387237c5819cf3afe8357ca696c05ce8fad4653d58d084c426b96aea0"}
assert component["current_parent_fixture"]=={"path":"continuation/public_tensor_4019_reductions_union_v1/integer-axis-composition-v1/fixture-input.json","blob_sha":"986ac83095f87df0871c50be78fab6fa40981f7a","bytes":216488,"sha256":"5389d7b008b2aec577a2025d0edacff501ec304f8d6a78f0c90ae1e88b31f3c6"}
assert component["owner_component"]=={"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/owner-repair-component.json","blob_sha":"4452cdd92f1cfded69a1c1da724e323a0d67929c","bytes":36221,"sha256":"a0d3f53d9ebb9b08bfa49009d357f800429c0efe3ce23c4f404ad217d2f6c1f0"}
assert component["owner_source"]=={"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/owners.hepta","blob_sha":"c7cc035dc34abf1015f264d3cae42cda02a1a1f2","bytes":47630,"sha256":"1be678d28bb9893a92d0b9f0b832e60481e74735a8c081e2a0a2ef885e5ad8cd"}
assert component["complete_core_unit_inputs"]=={"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/complete-64-unit-inputs.json","blob_sha":"d8aace08b061b94515fd2560d558d4342ca2f03f","bytes":152888,"sha256":"4aa0b3451818dbc48fc43474d297a2a224e0916e6944c9603af60dc736b2c3f4"}
assert component["changed_public_methods"]==["Runtime._load","Runtime._save"]
assert component["all_public_methods_except_loader_unchanged"] is False
assert component["all_public_methods_except_loader_and_terminal_receipt_unchanged"] is True
assert component["terminal_provenance_source"]=={"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/public/terminal_provenance.py","blob_sha":"77c0e3b2a529bc942f8398365e66e690e8de9766","bytes":9688,"sha256":"3f42526052a7709b6d3eeeaca7a3bae782a805f7989726a2126bd15841c01ecc"}
assert len(component["terminal_receipt_edits"])==1
assert component["later_bool_parser_fix_included"] is True
assert component["original_Owner_Session_EventJournal_unchanged"] is False
assert component["original_Session_source_unchanged"] is component["original_EventJournal_source_unchanged"] is True
assert component["all63_predecessor_non_owner_units_unchanged"] is True
assert component["whole_parent_route_roles"]==["public11","public_mean","native_union","public4019","f32_mean100","arg164","reductions_union","scalar_index","export_closed_native_union","composition_v2","integer_axis","integer_canonical"]
assert fixture_path.read_bytes()==fixture_raw and component_path.read_bytes()==component_raw
assert len(report["complete_compiled_inputs"])==215
assert len(report["complete_imported_helper_modules"])==18
assert report["complete_unique_input_paths"]==len(report["complete_source_inputs"])==552
assert report["all_programs_fully_compiled"] is True
assert report["source_rejection_control_count"]==len(report["complete_negative_controls"])==13
assert all(row["status"]=="REJECTED" for row in report["complete_negative_controls"])
assert len(report["controlled_source_mutations"])==5
five=report["complete_original_five_control_report"]
assert five["status"]=="PASS_ACTUAL_CPYTHON_PUBLIC_IMPORT_INTERFACES"
assert len(five["controlled_cases"])==5 and all(row["status"]=="PASS" for row in five["controlled_cases"])
assert len(report["actual_public11_import_controls"])==len(report["actual_reduction_import_controls"])==2
assert all(len(row["complete_controls"])==11 for row in report["actual_public11_import_controls"])
assert all(len(row["complete_controls"])==11 for row in report["actual_reduction_import_controls"])
assert report["actual_class_source_checks"]==44
assert report["actual_staging_source_path_read"]["status"]=="PASS"
assert report["complete_retention_errors"]==report["complete_cleanup_errors"]==[]
ancestor=report["complete_integer_axis_SOURCE45_ancestor"]
assert ancestor["complete_identity"]=={"blob_sha":"f313ac227e48e148a7999c50562cdcf2a21e0055","bytes":1352016,"sha256":"83f403394079835ed386018e35a09a13523c2c7e877b21ff51af7750fbfe680c"}
assert ancestor["manifest"]=={"path":"continuation/actual_collector_terminal_recovery_v1/current-integer-axis-merge-source/005e81ec6633e78490115087b0679c3516d12c5a/decoded-report.manifest.json","blob_sha":"62af2328dc87920fb562f8c81d3b92cab1e2c98f","bytes":2345,"sha256":"da619487ab9386e48b1b095ed3ccaffc71c26e7a94f1944b0716e87a150cd19c"}
assert ancestor["status"]=="PASS_CURRENT_INTEGER_AXIS_MERGE_SOURCE_CONTROLS_ONLY"
assert ancestor["whole_report_reconstructed"] is True and ancestor["actual_CPython"] is True
assert (ancestor["source_groups"],ancestor["retained_groups"],ancestor["additional_groups"])==(45,40,5)
assert ancestor["historical_322_comparisons_transferred"] is ancestor["current_native_qualification"] is False
scope=report["integer_axis_ancestor_qualification_scope"]
assert scope["historical_groups_reexecuted_by_this_program"] is False
assert scope["final_mean_dimensions_whole_body_equal_to_actual_SOURCE45_candidate"] is True
assert scope["original_current_F64_dispatch_and_locked_methods_preserved"] is True
assert scope["historical_322_comparisons_transferred"] is scope["current_native_qualification"] is False
terminal_path=directory/"controls/terminal-owner-provenance/source-report.json"
terminal_raw=terminal_path.read_bytes()
assert terminal_path.read_bytes()==terminal_raw
terminal_meta=report["complete_terminal_owner_provenance_report"]
assert identity(terminal_raw)==terminal_meta["complete_utf8_identity"]
assert terminal_meta["program"]=={"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/public/terminal_provenance.py","blob_sha":"77c0e3b2a529bc942f8398365e66e690e8de9766","bytes":9688,"sha256":"3f42526052a7709b6d3eeeaca7a3bae782a805f7989726a2126bd15841c01ecc"}
terminal=json.loads(terminal_raw)
assert terminal["schema"]=="heptatorch.scalar-index-owner-repair.terminal-provenance-source-controls.v1"
assert terminal["status"]=="PASS_ACTUAL_TERMINAL_PROVENANCE_SOURCE_ONLY"
assert (terminal["control_count"],terminal["positive_count"],terminal["rejection_count"])==(14,2,12)
assert len(terminal["controls"])==len({row["name"] for row in terminal["controls"]})==14
assert all(row["status"]=="PASS" for row in terminal["controls"])
assert terminal["actual_CPython"] is terminal["explicit_source_dictionary_fixtures"] is True
assert report["terminal_owner_provenance_source_controls"]==14
for key in ("actual_Runtime_constructed","actual_Owner_constructed","actual_native",
            "actual_HIA_compiler","actual_Torch","numerical_qualification_claimed",
            "original_Owner_predicates_modified"):
    assert terminal[key] is False
api=report["complete_scalar_API_source_route"]
assert api["status"]=="PASS_COMPLETE_SOURCE_ROUTE_ONLY" and api["full_adapter_forward_inverse"] is True
assert (api["paired_cases"],api["native_controls"],api["native_empty_proofs"])==(29,3,4)
assert api["original_164_adapter_changed"] is False and api["scalar_adapter_only_empty_count_changed"] is True
assert api["actual_native"] is api["actual_Torch"] is api["numerical_qualification_claimed"] is False
behavior_path=directory/"controls/scalar-behavior/source-report.json"
behavior_raw=behavior_path.read_bytes()
assert behavior_path.read_bytes()==behavior_raw
assert identity(behavior_raw)==report["complete_scalar_behavior_report"]["complete_utf8_identity"]
behavior=json.loads(behavior_raw)
assert behavior["schema"]=="heptatorch.public4019-reductions-union.scalar-behavior-source-controls.v1"
assert behavior["status"]=="PASS_SOURCE_CONTROLS"
assert len(behavior["checks"])==len({row["name"] for row in behavior["checks"]})==75
assert all(row["status"]=="PASS" for row in behavior["checks"])
assert (behavior["original_source_groups_retained"],behavior["new_scalar_index_source_groups"])==(46,29)
assert behavior["CPython_source_compiled"] is True and behavior["actual_selected_source_methods_executed"] is True
assert behavior["original_runtime_helpers_preserved_verbatim"] is True
assert behavior["final_Runtime_source_used"] is True and behavior["call_recorder_is_explicit_fixture"] is True
assert report["scalar_behavior_source_controls"]==75
assert report["controlled_source_methods_executed"] is True
assert report["source_method_replies_are_explicit_fixtures"] is True
for key in ("Runtime_instantiated","native_executed","Torch_executed","HIA_compiler_executed",
            "numerical_tensor_math_performed"):
    assert behavior[key] is False
for key in ("actual_native","actual_Torch","actual_HIA_compiler","Runtime_instantiated",
            "Tensor_operations_executed","original_comparator_executed",
            "numerical_qualification_claimed","manual_package_exports_assigned"):
    assert report[key] is False
print(json.dumps(dict(status="PASS_ACTUAL_CURRENT_PUBLIC_OWNER_CANONICAL_SOURCE_ONLY",
      complete_report_bytes=len(raw),complete_report_sha256=hashlib.sha256(raw).hexdigest(),
      compiled=215,original_import_controls=5,rejection_controls=13,class_source_checks=44,
      scalar_behavior_controls=75,terminal_provenance_controls=14,actual_native=False,actual_Torch=False),sort_keys=True))

C.write(Path(os.environ["OWNER_COLLECTOR_SOURCE_DIR"])/"source-gate-summary.json",source_summary)
print(json.dumps(source_summary,sort_keys=True),flush=True)
