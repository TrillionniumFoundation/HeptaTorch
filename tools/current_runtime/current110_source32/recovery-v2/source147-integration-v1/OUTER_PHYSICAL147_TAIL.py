 old_endpoint=endpoint["ci_previous_unified_endpoint"];old_q=endpoint["ci_previous_unified_request"];Old=endpoint["ci_previous_unified_helper"]
 old_cp=M.parse_source(old_endpoint["after"]["source82"][RP]);old_delta=H.function_delta(pp,old_cp)
 need(H.ci147_delta_counts(old_delta)==dict(changed=69,added=9,removed=0,unchanged=4392),"complete original unified69/9/4392 population retained")
 old_e09_rows=[dict(function=n,before=previous_rows[n]["before"]if n in previous_rows else None,after=pin(old_cp["definitions"][n]))for n in sorted(old_cp["definitions"])]
 old_e09_delta=dict(legacy_functions=4460,current_functions=4470,added=[x["function"]for x in old_e09_rows if x["before"]is None],removed=[],
  changed=[x["function"]for x in old_e09_rows if x["before"]is not None and x["before"]!=x["after"]],unchanged=sum(x["before"]==x["after"]for x in old_e09_rows),rows=old_e09_rows)
 shape=static_gate["physical"];old_shape=shape["complete_previous_unified_gate"]
 previous_review=ci147_verify_previous_unified_physical(S,old_q,old_endpoint,dict(physical=old_shape),M,Old,
  old_endpoint["after"],old_cp,pp,old_delta,old_e09_delta,previous_rows,old_current,prior,legacy_index,old_q["current_endpoint"],dict(Old.K["counts"]))
 PG=module(S,q["physical_gate"],ident(q["physical_gate"]),"_source147_outer_complete_physical_gate")
 context=endpoint["ci_outer_physical_context"];previous_context=PG.ci_previous_unified_context(context)
 need(context["after"]==actual and context["physical_parsed"]==cp and previous_context["after"]==old_endpoint["after"] and previous_context["physical_parsed"]==old_cp,"two independently read and parsed actual source domains")
 whole_current=PG.ci_canonical_source_endpoint(context);whole_delta=PG.ci_complete_physical_delta(context,previous_context)
 need(whole_delta["complete_prior47_to_current_function_delta"]==delta and whole_delta["complete_e09_to_current_function_delta"]==e09_delta,"all current4470 and entire historical deltas independently agree")
 binding=shape["complete_current_input_binding"]
 expected_binding=dict(schema="heptatorch.current110.complete-canonical-physical-input-binding.v1",current_endpoint=EP,
  complete_source110_binding=whole_current,complete_previous_unified_binding=previous_review["complete_binding"],
  complete_physical_function_relation=whole_delta,complete_prior47_to_current_function_delta=delta,complete_e09_to_current_function_delta=e09_delta,
  all_previous_unified_gates_reexecuted_in_current_process=True,historical_SOURCE_or_machine_qualification_transferred=False)
 need(binding==expected_binding and old_shape["complete_current_input_binding"]==previous_review["complete_binding"],"complete current147 physical binding equals all independent source and historical relations")
 need(shape["schema"]=="heptatorch.current110.complete-physical-source-gates.v1" and shape["counts"]==COUNTS
  and shape["all_previous_unified64_gates_reexecuted"]is True and shape["eighteen_whole_HIA_function_changes_bound"]is True
  and shape["all64_original14"]is True and shape["original_limits"]==LIMITS and shape["original_native_ssa_limit"]==2047
  and shape["all_declared_names_unique"]is True and shape["all_CFGs_reachable"]is True and shape["physical_source_not_projected"]is True
  and shape["original_prior47_gate_reexecuted"]is True and len(shape["unit_comparisons"])==64,"all current64 original14 SSA CFG and historical gate predicates")
 return dict(all_six_original_raw_indexes_verified=True,all110_current_members_verified=True,
  complete_matching_lineage_independently_recomputed=True,both_original_current_raw_indexes_verified=True,
  prior47_original9126_byte_predicate_body_reexecuted=True,full33_physical_semantic_inverse_recomputed=True,
  full134_plus14_whole_runtime_inverse_recomputed=True,full147_plus14_whole_runtime_inverse_recomputed=True,
  all70_and19_original_edit_prefixes_verified=True,all_original130_132_134_relations_reexecuted=True,
  complete_original69_changed9_added4392_unchanged_functions_verified=True,
  complete_current18_function_change_domain_verified=True,complete_current_delta=H.ci147_delta_counts(delta),
  all_original24_and_current17_construction_refusals_reexecuted=True,all12_pin_cache_controls_reexecuted=True,
  complete_current64_and4498_proof_equal=True,all28_current_client_members_verified=True,new_model_or_native_started=False)
