expected='PASS_96_F64_BINARY_BOUNDED_GATE'+('_FULL_RAW_REPLAY' if mode=='replay' else '')
need(report['status']==expected and report['cases']==report['sessions']==96 and report['failed_cases']==0
 and report['actual_backward_calls']==237 and report['genuine_Saved_errors']==12
 and report['new_same_shape_both_grad_cases']==84 and report['legacy_single_grad_numeric_cases']==1
 and report['unchanged_or_deferred_refusal_cases']==11 and report['all96_PyTorch_numeric_equivalence_claimed'] is False,
 'complete96 original population with explicit supported/control scopes')
