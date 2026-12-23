"""An explicit future composition boundary, with no admitted current native profile."""
import copy

ADMITTED_COMPOSITION = None

def need(value, message):
    if not value:
        raise ValueError("logical finite admission HELD: " + message)

def require_composition(value=ADMITTED_COMPOSITION):
    need(type(value) is dict, "no canonical/profile/native composition is admitted")
    required = {"schema","status","profile","admission_schema","source_report_schema","source_report_status",
                "canonical_fixture","runtime","initializer","functional","component","common_build_fixture",
                "owner_source","owner_component","complete_core_unit_inputs","logical_frontend_component",
                "floating_owner_ancestor","tracked_metadata_source","tracked_refusal_whole_call_scope",
                "source_control_contract","staging_contract","numerical_qualification_transferred"}
    need(set(value) == required
         and value["schema"] == "heptatorch.public-logical.complete-finite-composition.v1"
         and value["status"] == "ADMITTED_SOURCE_AND_BUILD_ONLY_PENDING_THIS_FINITE_SUITE"
         and value["profile"] == "public4019-logical-reductions-complete-owner-v1"
         and value["admission_schema"] == "heptatorch.public-logical.complete-public-native-admission.v1"
         and value["source_report_schema"] == "heptatorch.public-logical.canonical-admission-source.v1"
         and value["source_report_status"] == "PASS_ACTUAL_COMPLETE_LOGICAL_CANONICAL_SOURCE_ONLY"
         and value["numerical_qualification_transferred"] is False
         and value["tracked_refusal_whole_call_scope"] ==
             {"dtypes":[0,1,2,4,5,6],"metadata_opcodes":[13,96],
              "requires_grad_and_history_present_not_omitted":True,"exact_pointer_length_live_and_bytes":True}
         and value["staging_contract"] == {"original_roles":26,"additional_roles":4,
                                          "logical_module_filename":"logical_reductions.py"},
         "one explicitly versioned complete public logical profile")
    for field in ("canonical_fixture","runtime","initializer","functional","component","common_build_fixture",
                  "owner_source","owner_component","complete_core_unit_inputs","logical_frontend_component",
                  "floating_owner_ancestor","tracked_metadata_source"):
        pin = value[field]
        need(type(pin) is dict and set(pin) == {"path","blob_sha","bytes","sha256"}
             and type(pin["path"]) is str and type(pin["bytes"]) is int and pin["bytes"] > 0
             and len(pin["blob_sha"]) == 40 and len(pin["sha256"]) == 64,
             "complete future composition identity " + field)
    need(value["logical_frontend_component"] == LOGICAL_FRONTEND
         and value["floating_owner_ancestor"] == FLOATING_ANCESTOR
         and value["owner_source"] != FLOATING_ANCESTOR
         and value["tracked_metadata_source"] == value["owner_source"],
         "published frontend, exact no-grad ancestor and separately admitted tracked successor")
    contract = value["source_control_contract"]
    need(type(contract) is dict and set(contract) == {"whole_parent_routes","fields","complete_control_groups"}
         and type(contract["whole_parent_routes"]) is list and contract["whole_parent_routes"]
         and type(contract["fields"]) is dict and contract["fields"]
         and type(contract["complete_control_groups"]) is dict and contract["complete_control_groups"],
         "future canonical SOURCE whole report contract must be explicit")
    return copy.deepcopy(value)

def verify_terminal(base, terminal, proof, profile, composition):
    expected = require_composition(composition)
    need(type(terminal) is dict and type(proof) is dict and profile == expected["profile"]
         and proof["schema"] == expected["admission_schema"]
         and proof["status"] == "PASS_ACTUAL_CANDIDATE_BUILD_ONLY_PENDING_PUBLIC_EXECUTION"
         and proof["fixture"] == expected["canonical_fixture"]
         and proof["build_fixture"] == expected["common_build_fixture"]
         and proof["public_runtime_component"] == expected["component"]
         and proof["logical_frontend_component"] == LOGICAL_FRONTEND
         and proof["tracked_metadata_source"] == expected["tracked_metadata_source"]
         and proof["whole_public_refusal_owner_scope"] == expected["tracked_refusal_whole_call_scope"]
         and terminal["owner_successor_profile"] == profile
         and terminal["complete_original_build_readback"] == proof
         and proof["original_Owner_source_unchanged"] is False
         and terminal["original_Owner_source_unchanged"] is False
         and proof["exact_owner_successor_verified"] is True
         and proof["all63_predecessor_non_owner_units_unchanged"] is True
         and proof["actual_native_application"] is False and proof["actual_Torch"] is False
         and proof["old_image_qualification_transferred"] is False,
         "complete actual terminal and exact current composed-source build proof")
    for field,terminal_field in (("owner_source","owner_successor_source"),
                                ("owner_component","owner_successor_component"),
                                ("complete_core_unit_inputs","owner_successor_complete_units")):
        proof_field = "complete_unit_inputs" if field == "complete_core_unit_inputs" else field
        need(proof[proof_field] == terminal[terminal_field] == expected[field],
             "complete actual Owner/64-unit identity " + field)
    return True

LOGICAL_FRONTEND = {"path":"continuation/public_tensor_logical_reductions_v1/frontend-source-v1/frontend-component.json","blob_sha":"a3aff9e4b3542231a82277f95423cde9fefc9918","bytes":506000,"sha256":"455c84bda7daf68beb6b13df366743b5ccd333c20f857cff40d04e74a8c1dd20"}
FLOATING_ANCESTOR = {"path":"continuation/public_tensor_4019_reductions_union_v1/floating-metadata-owner-preservation-v1/owners.hepta","blob_sha":"a626b5c0bf2b1092cb5cc66424fa6e7d6c4d10ef","bytes":50085,"sha256":"b0e97fdf6a6cb7ae867d7e95da58a47d3129b59785e87dbe4d5fe106df4cd65b"}
