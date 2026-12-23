"""Six exact old Half47 requests with independent success and complete ownership.

The original239 entry code object and its existing88 success dispatchers remain
intact. The six newly successful slots have explicit names and reference rows;
the other145 requests keep their exact original rejection path.
"""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import types

HERE=Path(__file__).resolve().parent
sha=lambda raw:hashlib.sha256(raw).hexdigest()


def need(value,message):
    if not value:raise ValueError(message)


def module(path,name,inputs):
    inputs.bind(path);spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value)
    need(Path(value.__file__).resolve()==path.resolve(),'actual bound semantic helper')
    return value


def closure(function):
    return dict(zip(function.__code__.co_freevars,(cell.cell_contents for cell in function.__closure__ or ())))


class Successor:
    def __init__(self,previous,inputs):
        self.previous=previous;self.repository=previous.repository;self.reader=previous.reader
        inputs.bind(Path(__file__).resolve())
        self.owner=module(HERE/'semantic_half47_owner.py','canonical933_half47_owner',inputs)
        self.terminal=module(HERE/'semantic_half47_terminal.py','canonical933_half47_terminal',inputs)
        self.terminal.verify(self.repository,inputs)
        reference=module(HERE/'semantic_reference_reader.py','canonical933_half47_reference',inputs)
        self.reference=reference.read_locator(self.repository,inputs)
        self.rows=self.reference['half47'];self.labels=list(self.rows)
        need(len(self.rows)==6,'exactly six declared Half47 successful old requests')
        self.proof=dict(schema='heptatorch.canonical933.half47-six-successors.v1',
            labels=self.labels,original_request_count=239,predecessor_actual_successes=88,
            new_actual_successes=6,new_sqrt_successes=2,new_view_successes=4,
            retained_refusals=145,total_actual_successes=94,
            original_entry_sha256='7b1db2c47be5e94c23455ea49fd4a74fde9184516f1e4c400a9d46538222fc0a',
            original_entry_bytes=7497,original_entry_code_object_preserved=True,
            old88_dispatchers_reused_unchanged=True,reference_sha256=self.reference['report_sha256'],
            reference_locator_sha256=self.reference['locator_sha256'],reference_case_sha256=self.reference['case_sha256'],
            reference_admission=self.reference['admission'],actual_Torch_expected_values=True,
            host_expected_values_computed=False,old_refusal_evidence_rewritten=False)

    def observe(self,driver,token,expected,label,base_identity=None):
        got=driver.n.tensor(token)
        keys=('dtype','shape','strides','numel','element_size','storage_bytes','version',
              'requires_grad','is_leaf','is_view','retains_grad')
        for key in keys:driver.check(label+'/'+key,got[key],expected[key])
        driver.check(label+'/device',got['device'],'cpu')
        driver.check(label+'/storage-offset-elements',got['storage_offset_elements'],expected['storage_offset'])
        driver.check(label+'/storage-offset-bytes',got['storage_offset_bytes'],expected['storage_offset']*expected['element_size'])
        driver.check(label+'/history-present',got['grad_fn'] is not None,expected['history_present'])
        driver.check(label+'/grad-is-none',got['grad_is_none'],True)
        driver.check(label+'/exact-original-base',got['base_tensor_identity'],base_identity)
        driver.check(label+'/all-logical-bits',got['logical'],self.reference['blob'](expected['logical']))
        driver.check(label+'/all-storage-bits',got['storage'],self.reference['blob'](expected['storage']))
        return got

    def unary(self,driver,label,body,row,wire):
        dtype=row['spec']['dtype'];source=driver.live['F16' if dtype==5 else 'BF16']
        exact=wire.packet([(3,11,source)])
        need(body==exact and len(body)==96,'complete original sqrt opcode, source, envelope and padding')
        before=self.observe(driver,source,row['input'],label+'/input')
        old,_,_=driver.n.capture(label+'/before')
        status,records=driver.n.exchange(body,label)
        after,_,_=driver.n.capture(label+'/after')
        driver.check(label+'/actual-status',status,0)
        driver.check(label+'/exact-result-opcode',[r['opcode'] for r in records],[3])
        driver.check(label+'/empty-result-payload',records[0]['payload'],b'')
        result=records[0]['value'];source_node=driver.owner.public_node(old,source)
        result_node=driver.owner.public_node(after,result)
        driver.owner._f64_source_unchanged(old,after,source_node)
        role=driver.owner.half_role(after,result_node)
        need(role['dtype']==dtype,'sqrt result preserves exact actual Half dtype')
        driver.owner._half_fresh_result(old,after,result_node,[source_node])
        key='half-sqrt-successor/'+label;need(key not in driver.live,'fresh sqrt output role');driver.live[key]=result
        got=self.observe(driver,result,row['result'],label+'/result')
        for field in ('tensor_identity','storage_identity','native_version_identity'):
            driver.check(label+'/fresh-'+field,got[field]!=before[field],True)
        preserved=driver.n.tensor(source)
        need(set(before)==set(preserved),'complete old source observation fields')
        for field in before:
            if field!='owner':driver.check(label+'/input-unchanged/'+field,preserved[field],before[field])
        driver.rng_unchanged(label+'/sqrt');driver.drop(key)
        return status,records,dict(kind='sqrt',released_result=True,all_original_source_fields_preserved=True)

    def view(self,driver,label,body,row,wire):
        spec=row['spec'];dtype=spec['dtype'];same_frame=spec['same_frame_factory']
        config=struct.pack('<10Q',1,2,0,0,0,1,0,0,0,0)
        source=None if same_frame else driver.live['F16' if dtype==5 else 'BF16']
        if same_frame:
            raw=struct.pack('<2H',1,2);first=struct.pack('<8Q',97,dtype,160,0,0,0,0,0)
            factory=struct.pack('<8Q',1,0,2,0,0,0,224,4)
            second=struct.pack('<8Q',111,wire.reference(1),232,80,0,0,0,0)
            exact=b'HTORCH03'+struct.pack('<3Q',2,312,0)+first+second+factory+raw+bytes(4)+config
            commands=[[97,dtype,160,0,0,0,0,0],[111,wire.reference(1),232,80,0,0,0,0]]
        else:
            exact=wire.packet([(111,source,wire.Payload(config),80)])
            commands=[[111,source,96,80,0,0,0,0]]
        need(body==exact and len(body)==(312 if same_frame else 176),
             'all original view request bytes, both FE commands, aligned config and literal factory bytes')
        with self.owner.role_scope(driver.owner) as role_proof:
            before=None if same_frame else self.observe(driver,source,row['input'],label+'/input')
            status,records,owner=self.owner.exchange_view(driver,label,body,commands,dtype,source,same_frame=same_frame)
            driver.check(label+'/actual-status',status,0)
            driver.check(label+'/exact-result-opcodes',[r['opcode'] for r in records],[97,111] if same_frame else [111])
            root_cap,view_cap=owner['root_cap'],owner['view_cap']
            root_key='half-view-factory/'+label;view_key='half-view-result/'+label
            need(view_key not in driver.live and root_key not in driver.live,'fresh explicit lifetime roles')
            if same_frame:driver.live[root_key]=root_cap
            driver.live[view_key]=view_cap
            root=self.observe(driver,root_cap,row['input'],label+'/root')
            value=self.observe(driver,view_cap,row['result'],label+'/view',root['tensor_identity'])
            driver.check(label+'/fresh-Tensor',value['tensor_identity']!=root['tensor_identity'],True)
            for field in ('storage_identity','native_version_identity'):
                driver.check(label+'/exact-shared-'+field,value[field],root[field])
            if same_frame:
                driver.drop(root_key)
                retained,_,_=driver.n.capture(label+'/root-released-view-alive')
                expected=list(owner['root_descriptor']);expected[25]=0
                driver.check(label+'/all84-retained-root-words',retained['nodes'][str(owner['root'])],expected)
                driver.check(label+'/actual-Torch-root-retained',bool(driver.owner.w(expected,304)),
                             row['root_alive_after_public_root_release'])
                self.observe(driver,view_cap,row['result_after_public_root_release'],
                             label+'/view-after-root-release',root['tensor_identity'])
            driver.rng_unchanged(label+'/view');driver.drop(view_key)
            released,_,_=driver.n.capture(label+'/view-released')
            driver.check(label+'/view-retired',bool(driver.owner.w(released['nodes'][str(owner['view'])],304)),False)
            if same_frame:
                driver.check(label+'/actual-Torch-root-finally-retired',
                    not bool(driver.owner.w(released['nodes'][str(owner['root'])],304)),
                    row['root_dead_after_final_result_release'])
                for kind,token in (('2',owner['storage']),('3',owner['version'])):
                    current=released['tables'][kind][(token&0xffffff)-1]
                    driver.check(label+'/shared-owner-retired/'+kind,bool(current[1]),False)
            else:
                expected=list(owner['root_descriptor']);expected[26]-=1;expected[75]-=1
                driver.check(label+'/all84-original-root-restored',released['nodes'][str(owner['root'])],expected)
                restored=driver.n.tensor(source)
                need(set(before)==set(restored),'complete original source observation after view release')
                for field in before:
                    if field!='owner':driver.check(label+'/original-source-restored/'+field,restored[field],before[field])
            return status,records,dict(kind='view',same_frame_factory=same_frame,owner_transition=owner,
                owner_predicate_derivation=role_proof,complete_expected_result_observed=True,
                public_root_released_first=same_frame,final_result_released=True,
                original_full_snapshot_and_frame_predicates_preserved=True)

    def wrap_entry(self,original_entry):
        previous=self.previous;old_execute=previous.wrap_entry(original_entry);old=closure(old_execute)
        needed={'accepted_mul','accepted_neg','accepted_addsub','accepted_fe','accepted_div','cloned','self'}
        need(set(old)==needed and old['self'] is previous,'exact unchanged88 predecessor wrapper closure')
        entry=old['cloned'];old_reject=entry.__globals__['reject']
        need(entry.__code__ is original_entry.__code__ and all(old[k]==[] for k in needed if k.startswith('accepted_')),
             'full original239 entry code and fresh five predecessor logs')
        original_raw=Path(original_entry.__code__.co_filename).read_bytes()
        node=next(n for n in ast.parse(original_raw).body if isinstance(n,ast.FunctionDef) and n.name=='entry_controls')
        fragment=b''.join(original_raw.splitlines(keepends=True)[node.lineno-1:node.end_lineno])
        need(sha(fragment)==self.proof['original_entry_sha256'] and len(fragment)==7497,'exact frozen original239 recipe bytes')
        codes=[c for c in previous.wrap_entry.__code__.co_consts if isinstance(c,types.CodeType) and c.co_name=='reject']
        need(len(codes)==1 and old_reject.__code__ is codes[0] and closure(old_reject)['self'] is previous,
             'reuse exact previous arithmetic and rejection dispatcher')
        accepted=[];wire=entry.__globals__['WIRE']
        def reject(driver,label,body,expected,**kwargs):
            if label not in self.rows:return old_reject(driver,label,body,expected,**kwargs)
            need(not kwargs and expected==7 and len(accepted)<6 and label==self.labels[len(accepted)],
                 'only the six predeclared exact original requests change outcome')
            row=self.rows[label]
            if row['spec']['kind']=='unary':status,records,details=self.unary(driver,label,body,row,wire)
            else:status,records,details=self.view(driver,label,body,row,wire)
            driver.operations.append(dict(label=label,request_sha256=sha(body),actual_status=status,
                expected_status=0,record_count=len(records),predecessor_expected_status=7,
                successor_reference_index=row['index'],successor_reference_sha256=self.reference['report_sha256'],
                original_request_bytes=len(body),original_request_hex=body.hex(),semantic_successor_details=details))
            accepted.append(label);return status
        namespace=dict(entry.__globals__);namespace['reject']=reject
        cloned=types.FunctionType(original_entry.__code__,namespace,original_entry.__name__,
                                  original_entry.__defaults__,original_entry.__closure__)
        cloned.__kwdefaults__=original_entry.__kwdefaults__
        need(cloned.__code__ is original_entry.__code__,'whole original239 code object, no recipe rewritten')
        def execute(driver):
            return self.terminal.terminal(driver,cloned,previous,self,old['accepted_mul'],old['accepted_neg'],
                old['accepted_addsub'],old['accepted_fe'],old['accepted_div'],accepted)
        return execute


def adapter_type(original):
    class Adapter(original):
        def bind_package(self,inputs):
            # The original readers perform additional imports while reading
            # their complete strict references, after their initial import.
            import sys
            tests=Path(self.repository).resolve(strict=True)/'tests'
            package=tests/'current_refusal_successors'
            package_names=('__init__.py','cases.py','reference.py','reader.py','native.py','run.py')
            origins={str((package/name).resolve(strict=True)) for name in package_names}
            for name in package_names:
                inputs.bind(package/name)
            def bind_loaded():
                for name,value in tuple(sys.modules.items()):
                    if name=='current_refusal_successors' or name.startswith('current_refusal_successors.'):
                        need(value is not None and getattr(value,'__file__',None) is not None,
                             'ordinary same-repository current successor module')
                        origin=Path(value.__file__).resolve(strict=True)
                        need(str(origin) in origins,
                             'every lazily imported current successor belongs to this exact source tree')
                        inputs.bind(origin)
            bind_loaded()
            original_path=list(sys.path)
            try:
                sys.path.insert(0,str(tests))
                digest=super().bind_package(inputs)
                self.half_div_successor=Successor(self.half_div_successor,inputs)
                bind_loaded()
                need(all(name in sys.modules for name in ('current_refusal_successors',
                         'current_refusal_successors.cases','current_refusal_successors.reader')),
                     'complete actual companion imports occurred during the original reference read')
                return digest
            finally:
                sys.path[:]=original_path
    return Adapter
