spec=importlib.util.spec_from_file_location('core3692_v6_complete_source_admission',HERE/'source_admission.py')
S=importlib.util.module_from_spec(spec);spec.loader.exec_module(S)
successor,source_admission=S.admit(source,HERE/'source-package',admit)
save(a.output/'complete-source-admission.json',source_admission)
need(successor['status']=='PASS_COMPLETE_CORE3675_SOURCE_ONLY' and successor['source']==S.COMMON and
     successor['parent']==PARENT and successor['previous_core']==PRIOR and successor['functions']==3675 and
     successor['whole_parent_byte_inverse'] and successor['unchanged_parent_functions']==3578 and
     len(successor['replaced_functions'])==17 and len(successor['added_functions'])==80 and
     len(successor['new_replaced_functions'])==3 and len(successor['new_added_functions'])==5 and
     successor['unchanged_previous_core_functions']==3667 and
     len(successor['all_ten_whole_source_inverses'])==10 and
     all(row['complete_byte_inverse'] for row in successor['all_ten_whole_source_inverses']) and
     successor['complete_original_core_composer_executed'] and successor['complete_corrected_ND_composer_executed'] and
     successor['original_five_core_controls_reexecuted'] and successor['original_nineteen_ND_controls_reexecuted'] and
     successor['all_sixteen_new_ND_controls_reexecuted'] and successor['complete_donor_source_inputs_retained']==75 and
     successor['unchanged_original_RMSprop_math_functions']==16 and successor['whole_Adagrad_component_bodies_unchanged'] and
     successor['whole_cumsum_component_bodies_unchanged'] and successor['both_NaN_corrections_unchanged'] and
     successor['all_eighteen_ND_predecessor_functions_unchanged'] and successor['all_eight_frozen_builders_unchanged'] and
     successor['highest_SSA_slot']<=2047 and successor['original_SSA_ceiling']==2047 and
     successor['original_max_block_arguments']==16 and successor['all_inputs_unchanged'] and
     len(successor['negative_controls'])==3 and all(c['status']=='REJECTED' for c in successor['negative_controls']) and
     successor['source_inputs_only'] and not successor['numerical_qualification_transferred'] and
     not successor['MSE_included'] and successor['original_link_and_ND_numerical_failures_retained'],
     'complete corrected shared core, ten whole-source inverses and all original source gates')
donor=successor['complete_corrected_ND_source_proof']
need(donor['candidate']==ND_SOURCE and donor['functions']==3618 and donor['whole_parent_inverse'] and
     len(donor['complete_original_ND_negative_controls'])==19 and
     all(c['status']=='REJECTED' for c in donor['complete_original_ND_negative_controls']) and
     len(successor['complete_corrected_ND_negative_controls'])==16 and
     all(c['status']=='REJECTED' for c in successor['complete_corrected_ND_negative_controls']),
     'whole corrected N-D donor and all35 actual inherited/new source controls')
proof=successor['complete_original_core_source_proof']
need(proof['status']=='PASS_COMPLETE_CORE3670_SOURCE_ONLY' and proof['source']==PRIOR and
     proof['functions']==3670 and proof['whole_parent_byte_inverse'] and
     proof['unchanged_parent_functions']==3581 and len(proof['replaced_functions'])==14 and
     len(proof['added_functions'])==75 and len(proof['component_proofs'])==6 and
     all(p['whole_source_reproduced'] and p['whole_parent_inverse'] for p in proof['component_proofs']) and
     len(proof['all_eight_whole_source_inverses'])==8 and
     all(p['complete_byte_inverse'] for p in proof['all_eight_whole_source_inverses']) and
     proof['unchanged_previous_core_functions']==3637 and len(proof['complete_ND_predecessor_aliases'])==6 and
     len(proof['both_NaN_corrections_preserved'])==2 and proof['unchanged_original_RMSprop_math_functions']==16 and
     proof['whole_Adagrad_component_bodies_unchanged'] and proof['whole_cumsum_component_bodies_unchanged'] and
     proof['all_inputs_unchanged'] and proof['highest_SSA_slot']<=2047 and
     proof['original_SSA_ceiling']==2047 and proof['original_max_block_arguments']==16 and
     len(proof['negative_controls'])==5 and all(c['status']=='REJECTED' for c in proof['negative_controls']) and
     proof['previous_three_source_controls_retained'] and proof['complete_original_composer_inverse'] and
     not proof['numerical_qualification_transferred'],
     'all six complete stages, dependent parents and eight whole-source inverses')
