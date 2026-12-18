def admit_rank(proof,SOURCE):
 def need(v,m):
  if not v:raise ValueError(m)
 rankproof=proof
 need(rankproof['schema']=='heptatorch.mse-native-node3619.source.v5' and
      rankproof['status']=='PASS_COMPLETE_MSE_DIRECT_RANK_SOURCE_ONLY' and
      rankproof['source']==SOURCE and
      rankproof['previous_source']=={"bytes":11677336,"sha256":"6800cedbdb5d93d144b9348ee6f5aac45eb13916bdbd440997206bbd6fcb8a34"} and
      rankproof['v4_source_proof_identity']=={"bytes":82538,"sha256":"b79ba11480e0fd3f44acd122fd07f093e027632325e5a33bccb3b549120427aa"} and
      rankproof['functions']==3619 and
      rankproof['changed_functions']==['gradient_direct'] and
      rankproof['added_functions']==[] and
      rankproof['unchanged_previous_functions']==3618 and
      rankproof['complete_original_v4_composer_executed'] and
      rankproof['whole_previous_v4_source_inverse'] and
      rankproof['whole_gradient_direct_body_inverse'] and
      len(rankproof['all_five_whole_source_inverses'])==5 and
      all(x['complete_byte_inverse'] for x in rankproof['all_five_whole_source_inverses']) and
      [x['name'] for x in rankproof['all_five_whole_source_inverses']]==['previous_v4','contribution_hooks3619','core3617','original3608','l1_3602'] and
      [x['functions'] for x in rankproof['all_five_whole_source_inverses']]==[3619,3619,3617,3608,3602] and
      rankproof['all_original_source_controls_reexecuted'] and
      rankproof['original_source_control_count']==18 and
      [(x['name'],x['count'],x['all_rejected']) for x in rankproof['original_source_control_groups']]==[('v4',3,True),('original3608',3,True),('core3617',3,True),('capacity',4,True),('contribution_hooks3619',5,True)] and
      rankproof['all_inputs_unchanged'] and
      rankproof['highest_SSA_slot']<=2047 and
      rankproof['original_SSA_ceiling']==2047 and
      rankproof['original_max_block_arguments']==16 and
      len(rankproof['negative_controls'])==4 and
      all(x['status']=='REJECTED' for x in rankproof['negative_controls']) and
      [x['name'] for x in rankproof['negative_controls']]==['removed_parent_rank_predicate','rank_branch_bypassed','parent_rank_read_wrong_ABI','duplicate_gradient_direct'] and
      rankproof['rank_guard']['function']=='gradient_direct' and
      rankproof['rank_guard']['previous_body']=={'bytes':2792,'sha256':'45ee76cbaa6a9a7f08d5cdc07f7b5ec9efee205010f1d183624897aa5420fe12'} and
      rankproof['rank_guard']['derived_body']=={'bytes':2920,'sha256':'f2c94049d2191f7b0c1aef947ca0df77cc6473d328ee09420fd1197ca65771cf'} and
      rankproof['rank_guard']['parent_rank_read']=='getw(count_s,mh28)' and
      rankproof['rank_guard']['comparison']=='parent_rank == count_rank' and
      rankproof['rank_guard']['conjunction']=='numel_equal AND rank_equal' and
      rankproof['rank_guard']['branch_predicate']=='mh42' and
      rankproof['rank_guard']['added_instructions']==3 and
      rankproof['rank_guard']['old_nonoverlap_and_ND_fallback_unchanged'] and
      rankproof['dense_envelope']['functions']==3619 and
      rankproof['public_opcode']==60121 and
      rankproof['graph_tags']==[63280,63281,63282] and
      rankproof['explicit_edge_slots']==[0,1] and
      rankproof['same_parent_edges_preserved'] and
      rankproof['actual_reduced_scalar_data_capacity'] and
      rankproof['original_public_wire_and_numeric_rules_unchanged'] and
      not rankproof['numerical_qualification_transferred'] and
      not rankproof['native_compilation_executed'] and
      not rankproof['fixed_torch_reference_executed'] and
      not rankproof['numerical_tests_executed'],
      'complete leading-rank source proof and original limits')
 proof=rankproof['complete_v4_source_proof']
 return proof
