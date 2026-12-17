"""Map the original negation controls to complete, shared actual Torch records."""
from negation_source import need,identity,encoded

def physical_tensor(value):
    # The unchanged original expected() excludes these process-local identities.
    return {key:item for key,item in value.items() if key not in ('tensor_identity','storage_identity')}

class Controls:
    def __init__(self,family,unary_module,unary_reference,native_module):
        self.family=family;self.module=unary_module;self.reference=unary_reference;self.native_module=native_module

    def selected(self,row,rectification,group):
        need(group==self.family and (group,row['index']) in rectification['controls'],
             'one exact original negation control in the full shared776 admission')
        selected=rectification['controls'][group,row['index']]
        need(selected['original_spec']==row['spec'],'every original negation recipe field')
        typed=selected['row'];mapping=selected['mapping']
        need(typed==rectification['report']['rows'][mapping['reference_case_index']]
             and typed['spec']['input']==row['spec']['input'] and physical_tensor(typed['input'])==physical_tensor(row['input']),
             'same literal geometry and actual complete Torch input in both operations')
        return selected,typed

    def unary(self,n,row,source,result,generator,rectification,group,operation):
        selected,typed=self.selected(row,rectification,group)
        need(operation in (11,12,13,14,15) and typed['spec']['input']['dtype'] in (4,5,6),
             'only the fifteen now-supported original floating unary slots')
        entry=self.reference['controls']['typed_relu',typed['index'],operation]
        need(entry['original_spec']==typed['spec'] and physical_tensor(entry['row']['input'])==physical_tensor(typed['input']),
             'complete actual15 and actual776 input equality before selecting expected bytes')
        observed=self.module.compare(n,typed,source,result,generator,self.reference,'typed_relu',operation)
        return dict(group=group,original_case_index=row['index'],original_case_name=row['spec']['name'],
            original_negation_recipe=identity(encoded(row['spec'])),original_ReLU_mapping=selected['mapping'],
            actual_unary_observation=observed,shared_ReLU_report_sha256=rectification['report_sha256'],
            shared_unary_report_sha256=self.reference['report_sha256'],original_negation_result_preserved=True,
            reference_rows_or_values_modified=False)

    def native_leaf(self,n,row,source,result,generator,rectification,factory_packet):
        selected,typed=self.selected(row,rectification,'wide_neg')
        need(row['index']==typed['index']==404 and row['spec']['input']['dtype']==4,
             'only the one original F64 factory control')
        self.native_module.f64_factory_leaf(n,typed,source,result,generator,factory_packet)

    def qualify(self,report,rectification):
        expected=[(369,774),(370,775)] if self.family=='half_neg' else [(404,404)]
        actual=[]
        for saved in report['results']:
            result=saved.get('result',{})
            for row in result.get('explicit_unary_successors',[]):
                actual.append(row)
        pairs=[(row['original_case_index'],row['actual_unary_observation']['operation']) for row in actual]
        need(pairs==[(i,op) for i,_ in expected for op in (11,12,13,14,15)],'every exact explicit unary control, once and in original order')
        for row in actual:
            old_index=row['original_case_index'];observed=row['actual_unary_observation'];op=observed['operation']
            typed_index=dict(expected)[old_index]
            mapping=self.reference['controls']['typed_relu',typed_index,op]['mapping']
            need(all(observed[key]==value for key,value in mapping.items()) and
                 observed['original_expected_status']==7 and observed['actual_status']==0 and observed['elements']==2 and
                 observed['fresh_tensor_storage_version'] and observed['complete_source_and_relu_result_preserved'] and
                 observed['complete_generator_preserved'] and observed['result_released'] and
                 row['shared_ReLU_report_sha256']==rectification['report_sha256'] and
                 row['shared_unary_report_sha256']==self.reference['report_sha256'] and
                 row['reference_rows_or_values_modified'] is False,'all original numerical and full Owner successor predicates')
        leaves=sum(saved['result']['native_F64_leaf_structure_controls'] for saved in report['results'])
        need(leaves==int(self.family=='wide_neg'),'exact native-only F64 factory control census')
        return dict(explicit_unary_slots=len(actual),bitwise_unary_elements=2*len(actual),native_F64_leaf_structure_slots=leaves,
            records=actual,actual_shared_ReLU_report_sha256=rectification['report_sha256'],
            actual_shared_unary_report_sha256=self.reference['report_sha256'],
            original_control_slots=46,original_failures_reclassified=False,F64_leaf_Torch_numerical_compatibility_claimed=False)
