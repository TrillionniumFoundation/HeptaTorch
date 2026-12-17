"""Eight exact alias/view successors around the complete original239 code."""
import hashlib
from pathlib import Path
import struct
import types

def need(value,message):
    if not value:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def closure(fn):
    return dict(zip(fn.__code__.co_freevars,(cell.cell_contents for cell in fn.__closure__ or ())))
NATIVE_FIELDS={'dtype','device','element_size','shape','strides','numel','storage_bytes',
    'storage_offset_elements','storage_offset_bytes','version','requires_grad','is_leaf','is_view',
    'grad_fn','grad_is_none','retains_grad','tensor_identity','storage_identity','base_tensor_identity',
    'native_version_identity','native_public_token','native_node','logical','storage','owner'}
REFERENCE_FIELDS={'dtype','device','element_size','shape','strides','numel','storage_offset',
    'storage_bytes','version','requires_grad','is_leaf','is_view','retains_grad','history_present',
    'grad_is_none','tensor_identity','storage_identity','base_tensor_identity','logical','storage'}
EQUAL_FIELDS=('dtype','device','element_size','shape','strides','numel','storage_bytes','version',
              'requires_grad','is_leaf','is_view','grad_is_none','retains_grad')

class Successor:
    def __init__(self,sqrt,inputs,context):
        self.sqrt=sqrt
        self.division,self.addsub,self.negation,self.multiplication=(
            sqrt.division,sqrt.addsub,sqrt.negation,sqrt.multiplication)
        self.repository,self.reader=sqrt.repository,sqrt.reader
        self.context=context
        self.reference=context.alias_reference(inputs)
        actual=self.reference['actual']
        self.rows={row['spec']['label']:row for row in actual['rows']}
        self.cases=actual['cases']
        labels=[case['label'] for case in self.cases]
        need(len(labels)==len(self.rows)==8 and all(self.rows[label]['accepted'] is True for label in labels),
             'all and only eight independently observed exact alias/view inputs')
        self.proof=dict(schema='heptatorch.common2662.original47.exact-alias4-view4-successors.v1',
            original47_denominator=47,original_entry_requests=239,
            existing_arithmetic_successors=88,existing_sqrt_successors=2,
            added_alias_successors=4,added_view_successors=4,retained_refusals=141,
            accepted_successors=8,labels=labels,reference=self.reference['proof'],
            original7497_entry_bytes_unchanged=True,original90_dispatch_predicates_unchanged=True,
            original69_refusals_retained=True,actual_complete_Tensor_and_Storage_compared=True,
            expected_numerical_outputs_computed_on_host=False,
            separate_finite8_lifetime_reference_preserved=True,
            original239_source_Tensors_never_mutated_by_new_successors=True,
            original_v4_failure_preserved=True,old_native_PASS_transferred=False,
            full_process_heap_coverage_claimed=False)

    def observe(self,driver,token,wanted,label):
        actual=driver.n.tensor(token)
        need(set(actual)==NATIVE_FIELDS and set(wanted)==REFERENCE_FIELDS,
             'all actual native and independent Torch fields explicitly covered')
        for key in EQUAL_FIELDS:driver.check(label+'/'+key,actual[key],wanted[key])
        driver.check(label+'/storage-offset-elements',actual['storage_offset_elements'],wanted['storage_offset'])
        driver.check(label+'/storage-offset-bytes',actual['storage_offset_bytes'],wanted['storage_offset']*wanted['element_size'])
        driver.check(label+'/history-present',actual['grad_fn'] is not None,wanted['history_present'])
        driver.check(label+'/base-present',actual['base_tensor_identity'] is not None,wanted['base_tensor_identity'] is not None)
        for key in ('tensor_identity','storage_identity'):
            need(isinstance(actual[key],str) and actual[key].isdecimal() and int(actual[key])>0
                 and isinstance(wanted[key],str) and wanted[key].isdecimal() and int(wanted[key])>0,
                 'complete actual positive process-local identities')
        need(type(actual['native_node']) is int and actual['native_node']>0
             and type(actual['native_version_identity']) is int and actual['native_version_identity']>0
             and actual['native_public_token']==token and type(token) is int and token>0,
             'public observation is tied to the exact real Tensor and Version')
        for kind in ('logical','storage'):
            expected=self.reference['blob'](wanted[kind])
            driver.check(label+'/whole-'+kind,actual[kind],expected)
            driver.check(label+'/complete-four-'+kind+'-bytes',len(actual[kind]),4)
        driver.marks.append(dict(label=label,observed={k:v for k,v in actual.items() if k not in ('logical','storage')},
            logical_bytes=len(actual['logical']),logical_sha256=sha(actual['logical']),
            storage_sha256=sha(actual['storage']),complete_original_eight_reference_sha256=self.reference['report_sha256'],
            actual_reference_source_index=self.rows[label.split('/')[0]]['index']))
        return actual

    def wrap_entry(self,original_entry):
        old_execute=self.sqrt.wrap_entry(original_entry);old=closure(old_execute)
        names={'accepted_mul','accepted_neg','accepted_addsub','accepted_fe','accepted_div','accepted_sqrt','cloned','self'}
        need(set(old)==names and old['self'] is self.sqrt,'exact complete predecessor sqrt terminal closure')
        entry=old['cloned'];accepted_mul,accepted_neg=old['accepted_mul'],old['accepted_neg']
        accepted_addsub,accepted_fe,accepted_div,accepted_sqrt=(old['accepted_addsub'],old['accepted_fe'],
                                                              old['accepted_div'],old['accepted_sqrt'])
        all_previous=(accepted_mul,accepted_neg,accepted_addsub,accepted_fe,accepted_div,accepted_sqrt)
        need(entry.__code__ is original_entry.__code__ and not any(all_previous),
             'every original239 code byte and six fresh predecessor ordered logs')
        old_reject=entry.__globals__['reject']
        codes=[code for code in self.sqrt.wrap_entry.__code__.co_consts
               if isinstance(code,types.CodeType) and code.co_name=='reject']
        cells=closure(old_reject)
        need(len(codes)==1 and old_reject.__code__ is codes[0] and cells['self'] is self.sqrt
             and cells['accepted_sqrt'] is accepted_sqrt,
             'all90 predecessor numerical, Owner, source and RNG predicates remain the same callable')
        accepted=[]
        def reject(driver,label,body,expected,**kwargs):
            if label not in self.rows:return old_reject(driver,label,body,expected,**kwargs)
            need(not kwargs and expected==7 and len(accepted)<8 and label==self.proof['labels'][len(accepted)],
                 'only the eight exact original ordered refusal slots gain new observed success predicates')
            row=self.rows[label];case=row['spec'];dtype=case['dtype'];opcode=case['opcode']
            before,before_endpoint,before_raw=driver.n.capture(label+'/whole-before')
            source=None
            source_observed=None
            if case['same_frame_factory']:
                exact=self.context.lowrank.view.original_FE_packet(dtype)
            else:
                source=driver.live['F16' if dtype==5 else 'BF16']
                if opcode==111:
                    cfg=struct.pack('<10Q',1,2,0,0,0,1,0,0,0,0)
                    exact=b'HTORCH03'+struct.pack('<3Q',1,176,0)+struct.pack('<8Q',111,source,96,80,0,0,0,0)+cfg
                else:
                    need(opcode in (19,55),'only exact detach/data aliases')
                    exact=b'HTORCH03'+struct.pack('<3Q',1,96,0)+struct.pack('<8Q',opcode,source,0,0,0,0,0,0)
                source_observed=self.observe(driver,source,row['input'],label+'/source-before')
            need(body==exact,'complete original command envelope, padding, descriptor and literal payload unchanged')
            status,records=driver.n.exchange(body,label)
            driver.operations.append(dict(label=label,request_sha256=sha(body),actual_status=status,
                expected_status=0,record_count=len(records),predecessor_expected_status=7,
                successor_reference_index=row['index'],successor_kind=case['operation'],
                original_same_frame_factory=case['same_frame_factory']))
            driver.check(label+'/actual-frame-status',status,0)
            driver.check(label+'/exact-result-opcodes',[r['opcode'] for r in records],
                         [97,111] if case['same_frame_factory'] else [opcode])
            if case['same_frame_factory']:
                source,result=[r['value'] for r in records]
            else:
                result=records[0]['value']
            after,after_endpoint,after_raw=driver.n.capture(label+'/whole-after')
            owner=driver.owner
            source_node,result_node=[owner.public_node(after,t) for t in (source,result)]
            need(source!=result and source_node!=result_node,'two real distinct public Tensor descriptors')
            source_role=owner.half_role(after,source_node);result_role=owner.half_role(after,result_node)
            need(source_role['dtype']==result_role['dtype']==dtype,'both complete original Half roles have the observed dtype')
            left=self.observe(driver,source,row['input'],label+'/source-after')
            right=self.observe(driver,result,row['result'],label+'/result')
            driver.check(label+'/different-Tensor',left['tensor_identity']!=right['tensor_identity'],
                         row['relation']['same_Tensor'] is False)
            driver.check(label+'/same-Storage',left['storage_identity']==right['storage_identity'],
                         row['relation']['same_Storage'])
            driver.check(label+'/source-base-absent',left['base_tensor_identity'] is None,
                         row['relation']['source_base_absent'])
            driver.check(label+'/result-base-source',right['base_tensor_identity']==left['tensor_identity'],
                         row['relation']['result_base_is_source'])
            driver.check(label+'/result-base-absent',right['base_tensor_identity'] is None,
                         row['relation']['result_base_absent'])
            inferred=row['version_relation_inferred_from_actual_mutations']
            need(inferred['inference_not_a_direct_Torch_Version_identity'] is True,
                 'actual Torch Version sharing remains an inference from retained full mutation observations')
            driver.check(label+'/actual-native-Version-sharing',left['native_version_identity']==right['native_version_identity'],
                         inferred['source_changed_after_alias_write'])
            if opcode==111:
                need(result_role['role']=='single-view111' and result_role['actual_base_node']==source_node
                     and source_role['role']=='single-view111-base',
                     'exact full84-word single view/base ownership pair')
            else:
                need(owner.w(after['nodes'][str(result_node)],664)==0
                     and owner.w(after['nodes'][str(result_node)],408)==0,
                     'ordinary detach/data alias has no invented ViewInfo')
            if source_observed is not None:
                need(set(source_observed)==set(left),'whole original source metadata census')
                for key in left:
                    if key!='owner':driver.check(label+'/source-unchanged/'+key,left[key],source_observed[key])
            else:
                need(source_role['actual_version_value']==0 and result_role['actual_version_value']==0,
                     'two actual same-frame outputs have initial Version0')
            role='half-alias-view-successor/'+label
            need(role not in driver.live,'one fresh temporary result role')
            driver.live[role]=result
            if case['same_frame_factory']:
                base_role=role+'/factory-source';need(base_role not in driver.live,'fresh same-frame source role')
                driver.live[base_role]=source
            driver.rng_unchanged(label+'/successful-original-slot')
            driver.drop(role)
            if case['same_frame_factory']:driver.drop(base_role)
            cleaned,cleaned_endpoint,cleaned_raw=driver.n.capture(label+'/whole-after-temporary-release')
            for name,node in before['nodes'].items():
                if owner.w(node,304):
                    owner._f64_source_unchanged(before,cleaned,int(name))
            need(not owner.w(cleaned['nodes'].get(str(result_node),[0]*84),304),
                 'actual newly published result Tensor is released after its original control slot')
            if case['same_frame_factory']:
                need(not owner.w(cleaned['nodes'].get(str(source_node),[0]*84),304),
                     'actual same-frame factory Tensor released after its result view')
            else:
                final=self.observe(driver,source,row['input'],label+'/source-after-result-release')
                for key in source_observed:
                    if key!='owner':driver.check(label+'/source-still-unchanged/'+key,final[key],source_observed[key])
            driver.rng_unchanged(label+'/after-new-temporary-release')
            accepted.append(label)
            return status
        namespace=dict(entry.__globals__);namespace['reject']=reject
        cloned=types.FunctionType(original_entry.__code__,namespace,original_entry.__name__,
                                  original_entry.__defaults__,original_entry.__closure__)
        cloned.__kwdefaults__=original_entry.__kwdefaults__
        need(cloned.__code__ is original_entry.__code__,'whole original239 code object retained')
        def execute(driver):
            need(not driver.operations and not any((*all_previous,accepted)),
                 'fresh original239 driver and all seven ordered successor logs')
            details=cloned(driver)
            need(details['actual_refusals']==len(driver.operations)==239
                 and accepted_mul==self.multiplication.proof['labels']
                 and accepted_neg==self.negation.proof['labels']
                 and accepted_addsub==self.addsub.proof['single_command_labels']
                 and accepted_fe==self.addsub.proof['same_frame_FE_labels']
                 and accepted_div==self.division.proof['labels']
                 and accepted_sqrt==self.sqrt.proof['labels']
                 and accepted==self.proof['labels'],'all239 requests and all98 successes in original order')
            successes=[r for r in driver.operations if r['expected_status']==0]
            retained=[r for r in driver.operations if r['expected_status']!=0]
            domains=((self.multiplication.rows,accepted_mul),(self.negation.rows,accepted_neg),
                (self.addsub.rows,accepted_addsub),(self.addsub.fe_rows,accepted_fe),
                (self.division.rows,accepted_div),(self.sqrt.rows,accepted_sqrt),(self.rows,accepted))
            need(len(successes)==98 and len(retained)==141
                 and all([r['label'] for r in successes if r['label'] in domain]==labels for domain,labels in domains)
                 and [r['label'] for r in successes if r['label'] in self.addsub.rows or r['label'] in self.addsub.fe_rows]==self.addsub.proof['labels']
                 and all(r['actual_status']==r['expected_status'] for r in driver.operations),
                 'complete141 original refusals plus90 predecessor and8 explicit new successes')
            for labels in (self.addsub.proof['retained_actual_Bool_error_labels'],
                           self.addsub.proof['retained_private3_protocol_refusal_labels'],
                           [f'half-binary-{side}-{half}-3-4' for half in (5,6) for side in ('left','right')],
                           ['half-view-5-69','half-view-6-69']):
                found=[r for r in retained if r['label'] in labels]
                need([r['label'] for r in found]==labels and all(r['actual_status']==r['expected_status']==7 for r in found),
                     'original actual Bool errors and exact private3/opcode69 refusals retained')
            need(sum(self.addsub.operations[label]==1 for label in accepted_addsub)==22
                 and sum(self.addsub.operations[label]==2 for label in accepted_addsub)==18,
                 'unchanged exact original add/sub partition')
            return dict(details,actual_refusals=141,actual_successful_multiplications=22,
                actual_successful_negations=2,actual_successful_additions=24,actual_successful_subtractions=18,
                actual_successful_addsub=42,actual_successful_single_command_addsub=40,
                actual_successful_FE_addsub=2,actual_successful_divisions=22,actual_successful_sqrt=2,
                actual_successful_aliases=4,actual_successful_views=4,
                actual_successful_direct_views=2,actual_successful_FE_views=2,original_entry_requests=239,
                multiplication_successor=self.multiplication.proof,negation_successor=self.negation.proof,
                addsub_successor=self.addsub.proof,division_successor=self.division.proof,
                sqrt_successor=self.sqrt.proof,alias_view_successor=self.proof)
        return execute
