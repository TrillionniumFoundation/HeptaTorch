def wrap_entry(self, original_entry, alias):
    require(Path(original_entry.__code__.co_filename).resolve()==self.reader/'controls736.py'
        and original_entry.__name__=='entry_controls','complete unchanged original87 entry code')
    original_entry,accepted_sqrt=self.sqrt.prepare_entry(original_entry)
    original_entry,accepted_views=self.view.prepare_entry(original_entry,original_entry.__globals__['WIRE'])
    original_entry,accepted_detach=self.typed_detach_successor.prepare_entry(original_entry,original_entry.__globals__['WIRE'])
    original_entry,accepted_alias=alias.prepare_entry(original_entry,original_entry.__globals__['WIRE'])
    original_reject=original_entry.__globals__['reject'];accepted=[]
    arithmetic_globals=self.arithmetic.wrap_entry.__func__.__globals__
    arithmetic_labels=arithmetic_globals['LABELS'];fe=arithmetic_globals['FE'];retained_bool=arithmetic_globals['RETAINED_BOOL']
    def reject(driver,label,body,expected,**kwargs):
        if label not in self.rows:return original_reject(driver,label,body,expected,**kwargs)
        require(not kwargs and expected==7 and label==arithmetic_labels[len(accepted)],
            'only the23 exact ordered original arithmetic requests receive successors')
        status=(self.fe_success(driver,label,body,expected,original_entry.__globals__['WIRE'])
            if label==fe else self.single_success(driver,label,body,expected))
        accepted.append(label);return status
    namespace=dict(original_entry.__globals__);namespace['reject']=reject
    clone=types.FunctionType(original_entry.__code__,namespace,original_entry.__name__,
        original_entry.__defaults__,original_entry.__closure__);clone.__kwdefaults__=original_entry.__kwdefaults__
    cloned,accepted_neg=self.negation.prepare_entry(clone)
    require(cloned.__code__ is original_entry.__code__,'all original87 recipe code preserved through all three hooks')
    def execute(driver):
        require(not driver.operations and not accepted and not accepted_neg and not accepted_views and not accepted_sqrt and not accepted_detach and not accepted_alias,'fresh complete87 entry-only driver')
        details=cloned(driver)
        require(details['actual_refusals']==len(driver.operations)==87 and accepted==list(arithmetic_labels)
            and accepted_neg==['unsupported-F64-neg'] and accepted_views==list(LABELS) and accepted_sqrt==[LABEL] and accepted_detach==['unsupported-F64-detach'] and accepted_alias==['unsupported-F64-data-alias'],
            'every original request and each exact successor executed')
        successful=[row for row in driver.operations if row['expected_status']==0]
        retained=[row for row in driver.operations if row['expected_status']!=0]
        expected_labels=list(arithmetic_labels[:-1])+[LABEL,'unsupported-F64-neg',fe]
        require(len(retained)==58 and [row['label'] for row in successful if row['label'] not in (*LABELS,'unsupported-F64-detach','unsupported-F64-data-alias')]==expected_labels
            and [row['label'] for row in successful if row['label'] in LABELS]==list(LABELS)
            and len(successful)==29 and all(row['actual_status']==row['expected_status'] for row in driver.operations),
            'exact58 original refusals,25 numeric,2 view,1 typed detach and1 data-alias successors')
        bool_rows=[row for row in retained if row['label'] in retained_bool]
        require([row['label'] for row in bool_rows]==list(retained_bool)
            and all(row['actual_status']==7 and row['record_count']==0 for row in bool_rows),
            'both actual Bool subtraction refusals retain the exact original contract')
        return dict(details,actual_refusals=58,actual_successful_negations=1,
            actual_successful_mixed_arithmetic=23,actual_successful_FE_arithmetic=1,
            actual_successful_views=2,original_entry_requests=87,negation_successor=self.negation.proof,
            public_f64_arithmetic_successor=self.proof,public_f64_view_successor=self.view.proof,
            actual_successful_sqrts=1,explicit_f64_sqrt_successor=self.sqrt.proof,
            actual_successful_detaches=1,typed_detach_successor=self.typed_detach_successor.proof,
            actual_successful_data_aliases=1,data_alias_successor=alias.proof)
    return execute
