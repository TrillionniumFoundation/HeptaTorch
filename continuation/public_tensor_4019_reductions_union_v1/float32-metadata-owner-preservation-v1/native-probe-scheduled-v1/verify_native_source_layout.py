import hashlib, json, os, types
from pathlib import Path
def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
                blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())
FIXED = json.loads("{\"program\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/source_collectors.py\",\"blob_sha\":\"c87433f39187efe83326fb8c4219ba5eee4ae4fa\",\"bytes\":131791,\"sha256\":\"1cf9bf2a17066cf81a95030a865e4d4cf3b4bc98970cbb230bb694caef98acb9\"},\"input\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/source-input.json\",\"blob_sha\":\"927d4241fde5e2415bd5736c11db5979eba24eca\",\"bytes\":259908,\"sha256\":\"c5f24b26e7fb52be3dab855600d445c1cd1f108237bb8b7dba4563a6d720f9c7\"},\"derivation\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/derivation-native-source-layout.json\",\"blob_sha\":\"18accaf23fdd8dc533e0c6a6b3d1b667d7ca712a\",\"bytes\":692631,\"sha256\":\"cbd917b0cb3f27aaf3d4a90d0d2e21a0830297a24ddb7abcf34ecee1ef0d1ecd\"},\"standalone_program\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/source_collectors.py\",\"blob_sha\":\"42dba2914c83fc812b14a9ee1af11544e9a02cde\",\"bytes\":119842,\"sha256\":\"76f46c954b12b3bdd73d487a8f7e0f35865838c79789bad379bc3ada64c5eed7\"},\"standalone_input\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/source-input.json\",\"blob_sha\":\"2e91e0d5c416a6b0672163a64e83bbb9ba7d8a36\",\"bytes\":236725,\"sha256\":\"42f34956669590097a8f1f40b27a12a39a13bdfc95dcef8ecd6c3d67b55d6cd0\"},\"current_public_gate\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/public_source_gate.py\",\"blob_sha\":\"609a7cde1d7875891b494892f61927a4821dac9b\",\"bytes\":59928,\"sha256\":\"e1aa451f6fc38f3fcd231a9d43a4ab7adc56ec32339e2615f1d8022b6884a290\"},\"current_public_gate_input\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/public-source-gate-input.json\",\"blob_sha\":\"fd99d6abfedf2fb6eb41ccada523a84cb3b062d2\",\"bytes\":14186,\"sha256\":\"2c242e0ef465740f023887bda70f01a7042bc653f629c4d88797a3c990a18d9e\"}}")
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
assert layout_proof["schema"]=="heptatorch.float32-metadata-owner-preservation.native-source-layout-derivation.v1"
assert layout_proof["source_reports_copied_or_relocated"] is False
assert [row["role"] for row in layout_proof["routes"]]==["source-program","source-input"]
layout_routes=[]
for row,before,after in zip(layout_proof["routes"],
        (FIXED["standalone_program"],FIXED["standalone_input"]),
        (FIXED["program"],FIXED["input"]),strict=True):
    layout_routes.append(C.exact_route(layout_inputs,row,before,after))
assert [row["literal_edits"] for row in layout_routes]==[7,7]
layout_records=layout_inputs.recheck()
assert directory.name=="collector-source" and directory.parent==Path(os.environ["UNION_SCOPE"])
expected_layout=dict(scope=str(directory.parent),coordinator=str(directory),
    directories={label:str(C.native_source_directory(directory,label)) for label in C.NATIVE_SOURCE_DIRECTORIES},
    original_collector_source_paths_preserved=True,SOURCE_reports_copied_or_relocated=False)
raw,fact=C.whole(directory/"checked-source-report.json",limit=C.SOURCE_REPORT_LIMIT)
report=C.decode(raw)
assert report["schema"]=="heptatorch.float32-metadata-owner-preservation.seven-collector-source.v1"
assert report["status"]=="PASS_ACTUAL_FLOAT32_METADATA_OWNER_SEVEN_COLLECTOR_SOURCE_ONLY"
assert report["source_checker"]==FIXED["program"] and report["source_input"]==FIXED["input"]
assert report["native_output_layout"]==expected_layout
assert report["actual_CPython"] is report["source_only"] is True
assert report["primary_present"] is False and report["complete_retention_errors"]==[]
assert report["all_complete_source_inputs_unchanged"] is True
assert report["compiled_python"]==[pin for pin in declared["files"] if pin["path"].endswith(".py")]
assert len(report["compiled_python"])==declared["complete_python_count"]==323
assert report["complete_declared_input_count"]==declared["complete_input_count"]==782
assert len(report["complete_literal_routes"])==24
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
assert replay["schema"]=="heptatorch.float32-metadata-owner-preservation.collector-source-replay.v1"
assert replay["status"]=="PASS_ACTUAL_CPYTHON_WHOLE_LITERAL_REPLAY_AND_COMPILE_ONLY"
assert replay["complete_literal_routes"]==report["complete_literal_routes"]
assert replay["complete_definition_preservation"]==report["complete_definition_preservation"]
assert replay["complete_numeric_binding_routes"]==report["complete_numeric_binding_routes"]
assert replay["compiled_python"]==report["compiled_python"]
assert replay["actual_CPython"] is True and replay["actual_native"] is replay["actual_Torch"] is False
admitted=report["complete_adapter_and_binding_controls"]
controls=retained(admitted["file"],"adapter-binding-controls.json")
assert controls["schema"]=="heptatorch.float32-metadata-owner-preservation.actual-adapter-source-controls.v1"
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
annotation=controls["complete_original_adapter_edit_annotation_controls"]
assert annotation["schema"]=="heptatorch.f64-metadata-owner-preservation.original-edit-annotation-source-controls.v1"
assert annotation["status"]=="PASS_ACTUAL_ORIGINAL_EDIT_ANNOTATION_SOURCE_CONTROLS_ONLY"
assert annotation["helper_source"]==C.FIXED["numeric_bindings"] and annotation["scalar_API_source"]==C.FIXED["scalar_api"]
assert annotation["helper"]=="exact_original_adapter_edit_annotations"
binding_helper=C.definitions(fixed(C.FIXED["numeric_bindings"]))[annotation["helper"]]
scalar_helper=C.definitions(fixed(C.FIXED["scalar_api"]))[annotation["helper"]]
assert binding_helper==scalar_helper and len(binding_helper)==2091
assert annotation["identical_complete_helper_definition"]==identity(binding_helper)
annotation_binding=C.source_module(layout_inputs,C.FIXED["numeric_bindings"],"complete_original_annotation_binding_scope")
adapter_route=json.loads(fixed(annotation_binding.FIXED["adapter_derivation"]))
assert annotation["original_derivation"]==adapter_route["parent_adapter_derivation"]
assert annotation["cumulative_derivation"]==annotation_binding.FIXED["adapter_derivation"]
assert (annotation["control_count"],annotation["positive_count"],annotation["rejection_count"])==(23,11,12)
assert (annotation["numeric_helper_controls"],annotation["scalar_API_helper_controls"],annotation["complete_scalar_API_controls"])==(11,11,1)
assert admitted["original_adapter_edit_annotation_controls"]==23
assert annotation["actual_CPython"] is annotation["actual_complete_fixed_proofs_read"] is True
assert annotation["explicit_source_dictionary_mutations"] is annotation["actual_complete_scalar_API_source_check"] is True
annotation_roles=("public_mean","public_interfaces","f32_mean100","arg164","scalar_index29")
negative_annotation_names=("unexpected-original-field","unexpected-cumulative-field","wrong-before-identity",
                          "wrong-after-identity","changed-original-offset","changed-literal-with-consistent-new-identity")
expected_annotation_cases=[]
for implementation in ("numeric_binding","scalar_api"):
    expected_annotation_cases += [(implementation+"/"+role+"/exact-five-plus-two-fields",implementation,role,True)
                                  for role in annotation_roles]
    expected_annotation_cases += [(implementation+"/"+name,implementation,"public_mean",False)
                                  for name in negative_annotation_names]
expected_annotation_cases += [("scalar_api/complete-source-check","scalar_api_complete_source","scalar_index29",True)]
assert [(row["name"],row["helper_role"],row["role"],row["expected_acceptance"])
        for row in annotation["controls"]]==expected_annotation_cases
assert len(annotation["controls"])==len({row["name"] for row in annotation["controls"]})==23
for row in annotation["controls"]:
    assert type(row["expected_acceptance"]) is bool and row["status"]=="PASS"
    assert row["original_derivation"]==annotation["original_derivation"]
    assert row["cumulative_derivation"]==annotation["cumulative_derivation"]
    if row["helper_role"]=="scalar_api_complete_source":
        assert row["integration"]==C.FIXED["scalar_api"] and row["full_source_check_executed"] is True
    elif row["expected_acceptance"]:
        assert row["complete_original_row_equal"] is True
        assert (row["original_edit_count"],row["cumulative_edit_count"])==(3,3)
    else:
        assert row["refusal"]["type"]=="ValueError" and row["complete_mutations"]
scalar_source=annotation["complete_scalar_API_source_route"]
assert scalar_source==report["complete_numeric_binding_routes"]["arg"]["complete_scalar_API_source_route"]["complete_original_F64_SOURCE_route"]
assert scalar_source["integration"]==C.FIXED["scalar_api"] and scalar_source["status"]=="PASS_COMPLETE_SOURCE_ROUTE_ONLY"
assert scalar_source["full_adapter_forward_inverse"] is True
assert (scalar_source["paired_cases"],scalar_source["native_controls"],scalar_source["native_empty_proofs"])==(29,3,4)
for key in ("actual_native","actual_Torch","numerical_qualification_claimed"):
    assert scalar_source[key] is False
for key in ("actual_native","actual_Torch","actual_HIA_compiler","Runtime_constructed","Owner_constructed",
            "numerical_qualification_claimed"):
    assert annotation[key] is False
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
assert report["actual_SOURCE_processes"]==8 and report["actual_original_supervisor_smoke_processes"]==6
assert report["current_SOURCE_processes"]==7 and report["ancestral_public_SOURCE_processes"]==1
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
assert report["canonical_public_SOURCE_counts"]==dict(files=656,compiled=260,imports=5,classes=44,refusals=17,
                                                    component_mutations=5,scalar_behavior=75,terminal_provenance=14)
ancestor=report["complete_ancestral_public_SOURCE"]
assert ancestor["status"]=="PASS_ACTUAL_ANCESTRAL_PUBLIC_SOURCE_ONLY"
assert ancestor["complete_retention_errors"]==[]
assert ancestor["program"]==C.ANCESTRAL_PUBLIC_FIXED["canonical_source_program"]
assert ancestor["fixture"]==C.ANCESTRAL_PUBLIC_FIXED["canonical_source_fixture"]
assert C.original_process(ancestor["original_supervisor_receipt"],ancestor["argv"],
    C.native_source_directory(directory,"ancestral_public_source")/"source-process")==ancestor["complete_original_process"]
readback=retained(report["complete_input_readback_file"],"complete-input-readback.json")
expected={str(root/pin["path"]):pin for pin in declared["files"]}
expected[str(root/FIXED["input"]["path"])]=FIXED["input"]
assert set(readback["complete_inputs"])==set(expected)
for path,row in readback["complete_inputs"].items():
    assert row["pin"]==expected[path]
    body,again=C.whole(Path(path),row["pin"])
    assert again==row["fact"]
assert C.whole(directory/"checked-source-report.json",fact["identity"])[1]==fact
source_summary=dict(schema="heptatorch.float32-metadata-owner-preservation.seven-collector-source-gate.v1",
    status="PASS_ACTUAL_FLOAT32_METADATA_OWNER_SEVEN_SOURCE_PROGRAMS_ONLY",complete_source_report=fact,
    compiled_python=323,declared_inputs=782,readback_inputs=len(expected),whole_literal_routes=24,
    actual_SOURCE_processes=8,current_SOURCE_processes=7,ancestral_public_SOURCE_processes=1,
    distinct_driver_SOURCE_programs=6,original_boundary_controls_each=32,
    actual_original_smoke_processes=6,serialization_controls=96,adapter_controls=21,fixture_controls=16,
    original_adapter_edit_annotation_controls=23,annotation_positive_controls=11,annotation_rejection_controls=12,
    annotation_helper_implementations=2,annotation_boundary_controls_per_helper=11,complete_scalar_API_controls=1,
    canonical_counts=report["canonical_public_SOURCE_counts"],actual_CPython=True,actual_native=False,
    complete_native_layout=expected_layout,complete_native_layout_routes=layout_routes,
    complete_native_layout_inputs=layout_records,
    actual_Torch=False,actual_HIA_compiler=False,numerical_qualification_claimed=False)

import hashlib, json
from pathlib import Path
def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
                blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())
directory=C.native_source_directory(Path(os.environ["OWNER_COLLECTOR_SOURCE_DIR"]),"ancestral_public_source")
path=directory/"controls/source-controls-report.json"
raw=path.read_bytes()
assert path.read_bytes()==raw
report=json.loads(raw)
assert report["schema"]=="heptatorch.f64-metadata-owner-preservation.public-source-controls.v1"
assert report["status"]=="PASS_SOURCE_IMPORT_CONTROLS_ONLY"
assert report["actual_CPython"] is True and report["primary_present"] is False
assert report["complete_fixture_identity"]=={"blob_sha":"846cf790860b6b3c8423dcbc73e4741c42449689","bytes":271887,"sha256":"840bd276fddf015a81942c6857da093bb965794f385e747c6f1cf1d6d2212907"}
fixture_path=Path("continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/public-probe-relocations-v1/fixture-input.json")
fixture_raw=fixture_path.read_bytes()
assert identity(fixture_raw)=={"blob_sha":"846cf790860b6b3c8423dcbc73e4741c42449689","bytes":271887,"sha256":"840bd276fddf015a81942c6857da093bb965794f385e747c6f1cf1d6d2212907"}
fixture=json.loads(fixture_raw)
component_path=Path(fixture["runtime_loading_component"]["path"])
component_raw=component_path.read_bytes()
assert identity(component_raw)=={"blob_sha":"df5bd0f94a1375770aa2dc8ae07fd3affe176da5","bytes":213183,"sha256":"8098e869ed5a21ef0c3121c52ec5f8bc624278bf327ed1d1c234b4249ae8cd50"}
component=json.loads(component_raw)
assert report["complete_runtime_loading_component"]=={"path":"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/public-probe-relocations-v1/runtime-loading-component.json","blob_sha":"df5bd0f94a1375770aa2dc8ae07fd3affe176da5","bytes":213183,"sha256":"8098e869ed5a21ef0c3121c52ec5f8bc624278bf327ed1d1c234b4249ae8cd50"}
assert fixture["candidate"]=={"path":"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/public-probe-relocations-v1/candidate-tensors.py","blob_sha":"cec6635048eade66b58ea186f505b3bddd78d7de","bytes":151092,"sha256":"00b0f76029d7285a8aea873c78fb9a48e16291e03191390c577a6a4b9c38e383"}
assert component["current_parent_fixture"]=={"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/public/fixture-input.json","blob_sha":"da99949c66272f7275b08eded74960154c2d172e","bytes":238643,"sha256":"49d0a2825f9d34a4188e0e0e9332c95bedba278bf9c60b6ca1b9a89b560d0f13"}
assert component["owner_component"]=={"path":"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/owner-metadata-component.json","blob_sha":"a7f3d5c089fc45af60d4e0cbee08f73a8dc2643f","bytes":44146,"sha256":"66a44e4573658e7fe42e2b4001cd9bf3e18c488bc4352ce51cbd3ce77902adc1"}
assert component["owner_source"]=={"path":"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/owners.hepta","blob_sha":"8438302f616cb34c2ff245ce0839422509a3fb73","bytes":49169,"sha256":"97deafd2dd8161954ac4949247b48346d617e0ac929dc129d30791e6599a145e"}
assert component["complete_core_unit_inputs"]=={"path":"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/complete-64-unit-inputs.json","blob_sha":"ef86ee20a394baf1a5fe5c876ca7ede1884b05bf","bytes":152900,"sha256":"c5be0a8852991322c5891abb1fee2ca344f99bf42aa783232db24e558b568e60"}
assert component["changed_public_methods"]==["Runtime._load","Runtime._save"]
assert component["all_public_methods_except_loader_unchanged"] is False
assert component["all_public_methods_except_loader_and_terminal_receipt_unchanged"] is True
assert component["terminal_provenance_source"]=={"path":"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/public/terminal_provenance.py","blob_sha":"abddc2d501e5c994bc981a8bcd72530e5c3886f7","bytes":9753,"sha256":"d7822217dc918723c99a039d913a4baf61da77f297e3168fed6fdddc8144e5e0"}
assert len(component["terminal_receipt_edits"])==1
assert component["later_bool_parser_fix_included"] is True
assert component["original_Owner_Session_EventJournal_unchanged"] is False
assert component["original_Session_source_unchanged"] is component["original_EventJournal_source_unchanged"] is True
assert component["all63_predecessor_non_owner_units_unchanged"] is True
assert component["whole_parent_route_roles"]==["public11","public_mean","native_union","public4019","f32_mean100","arg164","reductions_union","scalar_index","export_closed_native_union","composition_v2","integer_axis","integer_canonical","scalar_owner_canonical"]
assert component["complete_current_c7_source_verifier"]=={"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/public/package_verifier.py","blob_sha":"31f06d7c4faf36f966fb3b1811895607fdb14050","bytes":89658,"sha256":"d042b0b0222cbf43abac5cdfa8e8e9661bb35e9877ac5a1b296189364324af00"}
assert component["current_c7_complete_unit_inputs"]=={"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/complete-64-unit-inputs.json","blob_sha":"d8aace08b061b94515fd2560d558d4342ca2f03f","bytes":152888,"sha256":"4aa0b3451818dbc48fc43474d297a2a224e0916e6944c9603af60dc736b2c3f4"}
assert component["direct_c7_owner_route"]["before"]=={"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/owners.hepta","blob_sha":"c7cc035dc34abf1015f264d3cae42cda02a1a1f2","bytes":47630,"sha256":"1be678d28bb9893a92d0b9f0b832e60481e74735a8c081e2a0a2ef885e5ad8cd"}
assert component["direct_c7_owner_route"]["after"]=={"path":"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/owners.hepta","blob_sha":"8438302f616cb34c2ff245ce0839422509a3fb73","bytes":49169,"sha256":"97deafd2dd8161954ac4949247b48346d617e0ac929dc129d30791e6599a145e"}
assert len(component["direct_c7_owner_route"]["edits"])==1
assert len(component["complete_owner_route"]["edits"])==4
assert component["exact_F64_metadata_domain_successor_verified"] is True
assert component["arithmetic4019_core_unchanged"] is component["C11_execution_bridge_unchanged"] is True
assert component["changed_support_language"]=="HIA" and component["changed_support_unit"]=="owners"
assert component["complete_native_admission_body"]=={"blob_sha":"53038417c8c63f972dbcc578a9a6c9fa2c516c5e","bytes":10457,"sha256":"2b858ea8756b6b58eef05667aca5fac778152e67acbf768de02753547a2d6819"}
assert fixture_path.read_bytes()==fixture_raw and component_path.read_bytes()==component_raw
assert len(report["complete_compiled_inputs"])==246
assert len(report["complete_imported_helper_modules"])==18
assert report["complete_unique_input_paths"]==len(report["complete_source_inputs"])==624
assert report["all_programs_fully_compiled"] is True
assert report["source_rejection_control_count"]==len(report["complete_negative_controls"])==15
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
assert terminal_meta["program"]=={"path":"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/public/terminal_provenance.py","blob_sha":"abddc2d501e5c994bc981a8bcd72530e5c3886f7","bytes":9753,"sha256":"d7822217dc918723c99a039d913a4baf61da77f297e3168fed6fdddc8144e5e0"}
terminal=json.loads(terminal_raw)
assert terminal["schema"]=="heptatorch.f64-metadata-owner-preservation.terminal-provenance-source-controls.v1"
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
assert {"immediate-c7-Owner-build-cannot-be-selected","immediate-c7-Owner-source-cannot-be-selected"} <= {row["name"] for row in report["complete_negative_controls"]}
summary=dict(schema="heptatorch.f64-metadata-owner-preservation.actual-canonical-source-gate.v1",
      status="PASS_ACTUAL_F64_METADATA_OWNER_CANONICAL_SOURCE_ONLY",
      complete_report_identity=identity(raw), complete_fixture={"path":"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/public-probe-relocations-v1/fixture-input.json","blob_sha":"846cf790860b6b3c8423dcbc73e4741c42449689","bytes":271887,"sha256":"840bd276fddf015a81942c6857da093bb965794f385e747c6f1cf1d6d2212907"},
      source_program={"path":"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/public/source_controls.py","blob_sha":"428a9709cd6ac11c926282c0b00c6414e0bb3f20","bytes":34092,"sha256":"5bec1ca87d39a57c1a89d8afc2ada7524f0c95bd675c4ec6f2186fa2a68f8361"},
      runtime={"path":"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/public-probe-relocations-v1/candidate-tensors.py","blob_sha":"cec6635048eade66b58ea186f505b3bddd78d7de","bytes":151092,"sha256":"00b0f76029d7285a8aea873c78fb9a48e16291e03191390c577a6a4b9c38e383"}, runtime_component={"path":"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/public-probe-relocations-v1/runtime-loading-component.json","blob_sha":"df5bd0f94a1375770aa2dc8ae07fd3affe176da5","bytes":213183,"sha256":"8098e869ed5a21ef0c3121c52ec5f8bc624278bf327ed1d1c234b4249ae8cd50"},
      current_c7_verifier={"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/public/package_verifier.py","blob_sha":"31f06d7c4faf36f966fb3b1811895607fdb14050","bytes":89658,"sha256":"d042b0b0222cbf43abac5cdfa8e8e9661bb35e9877ac5a1b296189364324af00"},
      owner_source={"path":"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/owners.hepta","blob_sha":"8438302f616cb34c2ff245ce0839422509a3fb73","bytes":49169,"sha256":"97deafd2dd8161954ac4949247b48346d617e0ac929dc129d30791e6599a145e"},
      owner_component={"path":"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/owner-metadata-component.json","blob_sha":"a7f3d5c089fc45af60d4e0cbee08f73a8dc2643f","bytes":44146,"sha256":"66a44e4573658e7fe42e2b4001cd9bf3e18c488bc4352ce51cbd3ce77902adc1"},
      complete_unit_inputs={"path":"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/complete-64-unit-inputs.json","blob_sha":"ef86ee20a394baf1a5fe5c876ca7ede1884b05bf","bytes":152900,"sha256":"c5be0a8852991322c5891abb1fee2ca344f99bf42aa783232db24e558b568e60"},
      complete_input_paths=624, compiled=246, imported_helper_modules=18,
      original_import_controls=5, rejection_controls=15, class_source_checks=44,
      controlled_component_mutations=5, scalar_behavior_controls=75,
      terminal_provenance_controls=14, complete_parent_routes=13,
      original_Owner_literal_edits=4, immediate_c7_Owner_literal_edits=1,
      all63_non_Owner_units_unchanged=True, current_integer_axis_and_scalar_methods_unchanged=True,
      actual_CPython=True, actual_native=False, actual_Torch=False, actual_HIA_compiler=False,
      Runtime_instantiated=False, Tensor_operations_executed=False,
      numerical_qualification_claimed=False, primary_present=False,
      complete_cleanup_errors=[], complete_retention_errors=[])
summary_raw=(json.dumps(summary,sort_keys=True,indent=2,allow_nan=False)+"\n").encode("utf-8")
summary_path=directory/"canonical-source-gate.json"
with summary_path.open("xb") as stream:
    stream.write(summary_raw)
assert summary_path.read_bytes()==summary_raw
print(json.dumps(summary,sort_keys=True))

# The preceding complete legacy gate remains in its independent F64 output domain.
# Current Float32 SOURCE uses the complete current verifier and report validator.
G=C.source_module(layout_inputs,FIXED["current_public_gate"],"complete_current_public_SOURCE_gate_reader")
GI=C.decode(layout_inputs.read(FIXED["current_public_gate_input"]))
assert GI["program"]==FIXED["current_public_gate"]
current_fixture=C.decode(layout_inputs.read(GI["current"]["fixture"]))
assert GI["current"]["fixture"]==C.FIXED["canonical_source_fixture"]
assert current_fixture["programs"]["source_controls"]==C.FIXED["canonical_source_program"]
current_directory=C.native_source_directory(Path(os.environ["OWNER_COLLECTOR_SOURCE_DIR"]),"public_source")
current_path=current_directory/"controls/source-controls-report.json"
current_raw,current_fact=C.whole(current_path,limit=C.SOURCE_REPORT_LIMIT)
current_report=C.decode(current_raw)
assert C.encode(current_report)==current_raw
current_runtime=layout_inputs.read(GI["current"]["runtime"])
specifications=G.public_source_specs(layout_inputs.read(GI["retained"]["source_controls"]))+(
    G.loader_proof(layout_inputs.read(current_fixture["parents"]["reductions_union"]["runtime"]),
        current_runtime,current_fixture["source_control_contract"]["loader_literal_edits"]),
    C.decode(layout_inputs.read(GI["current"]["component"]))["integer_axis_actual_source_report"])
G.validate_public_report(current_report,current_fixture,GI["current"]["fixture"],
    current_runtime,layout_inputs.read(GI["current"]["qualifier"]),specifications)
current_binding=G.replay_current_public_bindings(root,layout_inputs.read,current_fixture,GI["current"])
current_supplemental=G.validate_supplemental_sources(current_report,current_path)
assert current_binding["complete_parent_route_count"]==14
assert current_binding["complete_component"]==C.decode(layout_inputs.read(GI["current"]["component"]))
current_summary=dict(schema="heptatorch.float32-metadata-owner-preservation.actual-canonical-source-gate.v1",
    status="PASS_ACTUAL_FLOAT32_METADATA_OWNER_CANONICAL_SOURCE_ONLY",
    complete_report=current_fact,complete_report_identity=identity(current_raw),
    complete_fixture=GI["current"]["fixture"],source_program=C.FIXED["canonical_source_program"],
    runtime=GI["current"]["runtime"],runtime_component=GI["current"]["component"],
    complete_current_binding=current_binding,complete_original_supplemental_SOURCE=current_supplemental,
    complete_input_paths=656,compiled=260,declared_pin_occurrences=893,imported_helper_modules=18,
    original_import_controls=5,rejection_controls=17,class_source_checks=44,
    controlled_component_mutations=5,scalar_behavior_controls=75,terminal_provenance_controls=14,
    complete_parent_routes=14,all63_non_Owner_units_unchanged=True,
    current_integer_axis_and_scalar_methods_unchanged=True,actual_CPython=True,
    actual_native=False,actual_Torch=False,actual_HIA_compiler=False,
    Runtime_instantiated=False,Tensor_operations_executed=False,numerical_qualification_claimed=False,
    primary_present=False,complete_cleanup_errors=[],complete_retention_errors=[],
    ancestral_F64_summary_path=str(directory/"canonical-source-gate.json"),
    complete_current_SOURCE_input_readback=layout_inputs.recheck())
assert C.whole(current_path,current_fact["identity"])[1]==current_fact
C.write(current_directory/"canonical-source-gate.json",current_summary)
print(json.dumps(dict(status=current_summary["status"],complete_parent_routes=14,
    actual_CPython=True,actual_native=False),sort_keys=True),flush=True)

C.write(Path(os.environ["OWNER_COLLECTOR_SOURCE_DIR"])/"source-gate-summary.json",source_summary)
print(json.dumps(source_summary,sort_keys=True),flush=True)
