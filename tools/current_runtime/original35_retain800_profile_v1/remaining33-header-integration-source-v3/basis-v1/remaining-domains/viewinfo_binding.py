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
         and proof["actual_source_sha256"]=="8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2"
         and proof["actual_native_sha256"]=="b689e489a4c3aae20161effccabfa24cea4a04051c8ef4806aba22d37489b057"
         and proof["actual_functions"]==3632 and proof["actual_units"]==31
         and proof["selected_whole_bodies"]==27 and proof["source_admission_only"]is True
         and proof["original_observe_frozen_domain_unchanged"]is True
         and proof["native_execution_performed"]is False
         and proof["numerical_qualification_transferred"]is False,"whole already executed constructor source proof for the exact current image")
    current=proof["actual_selected_function_pins"];old=proof["historical_selected_function_pins"];domain=proof["actual_constructor_domain"]
    need(len(current)==len(old)==27 and domain["selected_whole_bodies"]==27
         and domain["unchanged_whole_bodies"]==23
         and domain["actual_body_sha256"]==current and domain["historical_body_sha256"]==old
         and set(domain["changed_functions"])=={"graph_reset","to_view_base_node","to_view_base_release","cross_entropy_probs"}
         and domain["source_admission_only"]is True
         and domain["complete_original35_numeric_owner_and_journal_gate_still_required"]is True
         and domain["original_observe_frozen_domain_unchanged"]is True,"complete original27 domain and all semantic proof outputs")
    inverse=proof["complete_actual_source_inverse"]
    need(inverse["source_sha256"]==proof["actual_source_sha256"]
         and inverse["canonical_source_sha256"]=="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
         and inverse["whole_source_inverse_exact"]is True and inverse["whole_round_trip_exact"]is True
         and inverse["all_definitions_and_order_accounted_for"]is True,"whole actual3632 to historical800 inverse retained")
    need(all(name in current and name in old and name in bodies and current[name]==sha(bodies[name])
             and old[name]==published_pins[name]for name in ROOTS),"every historical published root pin and every actual complete root body")
    for name in ("to_view_base_node","to_view_base_release"):
        row=domain["ViewInfo_body_inverses"][name]
        need(row["whole_body_inverse_exact"]is True and row["all_other_instructions_and_old_writes_unchanged"]is True
             and row["actual_sha256"]==current[name] and row["historical_sha256"]==old[name],"complete ViewInfo body inverse")
    need(domain["private_base_domain"]["unfinished_branches"]==0
         and domain["private_base_domain"]["discarded_branches"]==0
         and domain["graph_reset_domain"]["all_lengths_proved_by_induction"]is True
         and domain["graph_reset_domain"]["original_physical_validation_still_required"]is True,"complete private-base and graph-reset domains")
    return {name:current[name]for name in ROOTS}

