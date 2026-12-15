def half_terminal(driver,cloned,previous,semantic,accepted_mul,accepted_neg,accepted_addsub,accepted_fe,accepted_div,accepted_semantic,typed,accepted_detach,alias,accepted_alias):
    require(not driver.operations and not any((accepted_mul,accepted_neg,accepted_addsub,accepted_fe,accepted_div,accepted_semantic,accepted_detach,accepted_alias)),
        'fresh complete239 entry driver and all five successor logs')
    details=cloned(driver)
    require(details['actual_refusals']==len(driver.operations)==239
        and accepted_mul==previous.multiplication.proof['labels'] and accepted_neg==previous.negation.proof['labels']
        and accepted_addsub==previous.addsub.proof['single_command_labels']
        and accepted_fe==previous.addsub.proof['same_frame_FE_labels'] and accepted_div==previous.proof['labels']
        and accepted_semantic==semantic.labels and accepted_detach==['unsupported-half5-detach','unsupported-half6-detach']
        and accepted_alias==['unsupported-half5-data-alias','unsupported-half6-data-alias'],
        'all239 original requests, original88 arithmetic, six semantic, two typed detach and two data-alias successes execute in exact original order')
    successful=[row for row in driver.operations if row['expected_status']==0]
    retained=[row for row in driver.operations if row['expected_status']!=0]
    domains=((previous.multiplication.rows,accepted_mul),(previous.negation.rows,accepted_neg),
        (previous.addsub.rows,accepted_addsub),(previous.addsub.fe_rows,accepted_fe),(previous.rows,accepted_div),(semantic.rows,accepted_semantic),(typed.rows,accepted_detach),(alias.rows,accepted_alias))
    require(len(successful)==98 and len(retained)==141
        and all([row['label'] for row in successful if row['label'] in domain]==labels for domain,labels in domains)
        and [row['label'] for row in successful if row['label'] in previous.addsub.rows or row['label'] in previous.addsub.fe_rows]==previous.addsub.proof['labels']
        and all(row['actual_status']==row['expected_status'] for row in driver.operations),
        'exact141 refusals plus22/2/40/2/22 prior successes,2sqrt/4view,2detach and2data-alias with no unmatched request')
    for labels in (previous.addsub.proof['retained_actual_Bool_error_labels'],previous.addsub.proof['retained_private3_protocol_refusal_labels']):
        actual=[row for row in retained if row['label'] in labels]
        require([row['label'] for row in actual]==labels and all(row['expected_status']==row['actual_status']==7 for row in actual),
            'all four actual Bool subtraction errors and eight private3 add/sub refusals stay intact')
    private_div=[f'half-binary-{side}-{half}-3-4' for half in (5,6) for side in ('left','right')]
    actual=[row for row in retained if row['label'] in private_div]
    require([row['label'] for row in actual]==private_div and all(row['actual_status']==row['expected_status']==7 for row in actual),
        'all four original private3 division requests remain explicit refusals')
    require(sum(previous.addsub.operations[label]==1 for label in accepted_addsub)==22
        and sum(previous.addsub.operations[label]==2 for label in accepted_addsub)==18,'unchanged actual add/sub partition')
    return dict(details,actual_refusals=141,actual_successful_multiplications=22,
        actual_successful_negations=2,actual_successful_additions=24,actual_successful_subtractions=18,
        actual_successful_addsub=42,actual_successful_single_command_addsub=40,actual_successful_FE_addsub=2,
        actual_successful_divisions=22,original_entry_requests=239,
        multiplication_successor=previous.multiplication.proof,negation_successor=previous.negation.proof,
        addsub_successor=previous.addsub.proof,division_successor=previous.proof,
        actual_successful_sqrts=2,actual_successful_views=4,actual_new_semantic_successors=6,
        semantic_successor=semantic.proof,actual_successful_detaches=2,typed_detach_successor=typed.proof,
        semantic_six_is_preserved_predecessor_scoped_contract=True,
        actual_successful_data_aliases=2,data_alias_successor=alias.proof)
