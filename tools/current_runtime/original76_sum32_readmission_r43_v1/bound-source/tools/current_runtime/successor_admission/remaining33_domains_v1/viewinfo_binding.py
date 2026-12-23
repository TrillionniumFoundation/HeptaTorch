"""Bind all six original ViewInfo roots to their already complete source proof."""
import hashlib
from pathlib import Path
ROOTS=("to_view_root_retain","to_view_base_node","to_view_base_release","node_retain","node_release","graph_reset")
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,msg):
    if not ok:raise ValueError("original35 ViewInfo source binding: "+msg)
def roots(bodies,published_pins,names,proof,inputs):
    inputs.bind(Path(__file__).resolve())
    need(tuple(names)==ROOTS,"entire unchanged six-root domain and order")
    need(proof["schema"]=="heptatorch.successor.original35-constructor-source-proof.v1"
         and proof["actual_source_sha256"]=="5d582fd8071689102005a5e6bf3da3d7c0f80538e23956238986bacf8d937379"
         and proof["actual_native_sha256"]=="f84698a4747b14eaf27291c12f3149c23e3e27489748063d542fc14ab6236d31"
         and proof["actual_functions"]==3950 and proof["actual_units"]==42
         and proof["selected_whole_bodies"]==27 and proof["source_admission_only"]is True
         and proof["original_observe_frozen_domain_unchanged"]is True
         and proof["native_execution_performed"]is False
         and proof["numerical_qualification_transferred"]is False,"whole already executed constructor source proof for the exact current image")
    current=proof["actual_selected_function_pins"];old=proof["historical_selected_function_pins"];domain=proof["actual_constructor_domain"]
    need(len(current)==len(old)==27 and domain["selected_whole_bodies"]==27
         and domain["unchanged_whole_bodies"]==21
         and domain["actual_body_sha256"]==current and domain["historical_body_sha256"]==old
         and set(domain["changed_functions"])=={"graph_reset","to_view_base_node","to_view_base_release","cross_entropy_probs","linear","to_view_root_retain"}
         and domain["source_admission_only"]is True
         and domain["complete_original35_numeric_owner_and_journal_gate_still_required"]is True
         and domain["original_observe_frozen_domain_unchanged"]is True,"complete original27 domain and all semantic proof outputs")
    inverse=proof["complete_actual_source_inverse"]
    need(inverse["source_sha256"]==proof["actual_source_sha256"]
         and inverse["canonical_source_sha256"]=="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
         and inverse["whole_source_inverse_exact"]is True and inverse["whole_round_trip_exact"]is True
         and inverse["all_definitions_and_order_accounted_for"]is True,"whole actual3950 to historical800 inverse retained")
    need(all(name in current and name in old and name in bodies and current[name]==sha(bodies[name])
             and old[name]==published_pins[name]for name in ROOTS),"every historical published root pin and every actual complete root body")
    for name in ("to_view_root_retain","to_view_base_node","to_view_base_release"):
        row=domain["ViewInfo_body_inverses"][name]
        need(row["whole_body_inverse_exact"]is True and row["all_other_instructions_and_old_writes_unchanged"]is True
             and row["actual_sha256"]==current[name] and row["historical_sha256"]==old[name],"complete ViewInfo body inverse")
    need(domain["private_base_domain"]["unfinished_branches"]==0
         and domain["private_base_domain"]["discarded_branches"]==0
         and domain["graph_reset_domain"]["all_lengths_proved_by_induction"]is True
         and domain["graph_reset_domain"]["original_physical_validation_still_required"]is True,"complete private-base and graph-reset domains")
    prefixes=domain["actual_ViewInfo_prefix_domains"]
    need(prefixes["all_original_markers"]==[0,1,3] and prefixes["original_rank_bounds"]==[0,4]
         and prefixes["original_dtype"]==0 and prefixes["ng_root_is_zero_from_actual_callers_not_assumed"]is True
         and len(prefixes["complete_added_caller_prefixes"])==18
         and prefixes["all_actual_release_callers"]==["tad218_previous_tensor_row_release","tb221_previous_tensor_row_release","ua2019_tensor_row_release"]
         and len(prefixes["actual_component_prefix"]["partitions"])==3
         and len(prefixes["actual_release_prefix"]["partitions"])==2
         and prefixes["every_original_continuation_instruction_and_write_retained"]is True,
         "all current ViewInfo dispatcher and release-caller domains")
    root=domain["actual_root_retain_domain"]
    need(root["whole_body_inverse_exact"]is True
         and root["complete_original_instructions_preserved_after_explicit_guard_parameter_and_tail_inverse"]is True
         and root["zero_word_propagated_on_every_original_edge"]is True
         and len(root["original_prefix_partitions"])==3
         and len(root["command_mode_dispatch"]["all_original57_opcode_partitions"])==57
         and root["mandatory_current_physical_domain"]==dict(all35_journals=True,all6344_frames=True,
          every_live_owner_gradient_mode_word4080=0,all_actual_wire_opcodes_within_original0_56=True,
          all_original84word_markers_in=[0,1,3]),
         "complete original root-retain writes and explicit new physical mode obligation")
    leaf=domain["private_base_domain"]["new_leaf_readonly"]
    need(len(leaf["complete_read_only_closure"])==31 and leaf["state_writes"]==leaf["external_calls"]==0
         and leaf["result_abstract_domain"]==[0,1] and leaf["abstract_success_not_assumed"]is True
         and leaf["guard_language_and_budgets_unchanged"]is True
         and leaf["original_full84word_owner_rank_and_highwater_bounds_required"]is True,
         "entire additional read-only closure and both results, with original bounds")
    linear=domain["actual_linear_domain"]
    need(linear["source_proof_and_helper_bound_exactly"]is True
         and linear["original_all35_and6344_physical_frame_checks_still_required"]is True
         and linear["additional_all48_physical_matrix_inputs_required"]is True
         and linear["already_executed_source_proof"]["required_actual_input_dtype"]==0
         and linear["already_executed_source_proof"]["required_actual_input_rank"]==2
         and linear["already_executed_source_proof"]["required_actual_network_matrix_shapes"]==[[6,2],[6,4]],
         "full existing linear proof plus all48 actual physical matrix checks remain mandatory")
    probability=domain["probability_constructor_domain"]
    need(len(probability["current_prefix_corruption_controls"])==5
         and all(r["rejected"]for r in probability["current_prefix_corruption_controls"])
         and domain["explicit_probability_geometry_source_addition"]["original_probability_guard_and_control_predicates_unchanged"]is True,
         "all original probability predicates and corruption controls")
    return {name:current[name]for name in ROOTS}

