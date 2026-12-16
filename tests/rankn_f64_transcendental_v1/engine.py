"""Rank-N wire execution and physical replay using whole original Owner predicates."""
from types import SimpleNamespace
import binding
import compare
import population
CONTRACT=dict(schema='heptatorch.rankn-f64-math2449.comparison-contract.v1',
    nonzero_finite_max_ulp=2,any_zero_requires_exact_word=True,any_infinity_requires_exact_word=True,
    NaN_requires_both_NaN=True,NaN_payload_sign_and_quiet_bit_differences_recorded=True,
    legacy_neg_abs_sign_bitwise_exact=True,all_observed_shape_stride_offset_Storage_Version_fields_exact=True,
    all_original_source_witness_and_Owner_census_predicates_retained=True,
    every_frame_has_two_complete_physical_Owner_endpoints=True,rank_min=0,rank_max=64,
    noAD_only=True,constructor_boundaries=list(population.BOUNDARIES),altered_after_observing_results=False)

def endpoint(state):
    return dict(pointer=state['pointer'],length=state['length'],live=state['live'],**binding.identity(state['bytes']))

def live_class(s):
    class Live(s.Run):
        def __init__(self,*args,**kwargs):
            super().__init__(*args,**kwargs);self.endpoints=[]
        def call(self,commands,*,label,error=0):
            before=self.owner(label+'-complete-frame-before')
            try:return super().call(commands,label=label,error=error)
            finally:
                after=self.owner(label+'-complete-frame-after')
                self.endpoints.append(dict(frame=self.session.frames,label=label,before=endpoint(before),after=endpoint(after)))
    return Live

class Replay:
    def __init__(self,path,bound,cas,observer,record,original):
        self.base=original.Session(path,bound,cas,observer,record['finish'])
        self.path,self.observer=path,observer
        self.wire=SimpleNamespace(Payload=original.Payload,packet=original.encode,parse=original.response,reference=original.ref)
        self.session=SimpleNamespace(frames=0);self.endpoints=[]
    def owner(self,label):
        row,raw=self.base.owner(label)
        return dict(bytes=raw,pointer=row['pointer'],length=row['length'],live=row['live'])
    def call(self,commands,*,label,error=0):
        before=self.owner(label+'-complete-frame-before')
        try:return self.base.call(commands,label,error)
        finally:
            self.session.frames=self.base.at
            after=self.owner(label+'-complete-frame-after')
            self.endpoints.append(dict(frame=self.base.at,label=label,before=endpoint(before),after=endpoint(after)))
    def finish(self):
        self.base.finish();return dict(self.base.terminal)

def mathematical(actual,expected,action):
    if action>=12:return compare.compare_bytes(actual,expected)
    binding.need(len(actual)==len(expected) and len(actual)%8==0,'whole legacy result words')
    bad=[i//8 for i in range(0,len(actual),8) if actual[i:i+8]!=expected[i:i+8]]
    return dict(elements=len(actual)//8,accepted=not bad,mismatches=bad,
        actual_hex=actual.hex(),expected_hex=expected.hex(),legacy_bitwise_exact=True)

def observe(run,unary,handle,reference,query,read,*,action=None):
    memory=run.observer.Memory(run.owner('observe-%d-%d'%(run.session.frames,handle))['bytes'])
    actual=memory.tensor(handle);expected=dict(reference)
    if action is not None:expected['logical_hex']=actual['logical_hex']
    value=unary.observe(memory,handle,expected,query,read);snapshot=unary.snapshot(value)
    metadata=lambda x:{k:v for k,v in x.items() if k not in ('logical_hex','physical_hex')}
    binding.need(metadata(snapshot)==metadata(reference),'every actual Torch metadata field and Version')
    if action is None:
        binding.need(snapshot==reference,'whole actual input bytes and metadata');numerical=None
    else:
        binding.need(value['offset']==0 and value['storage_bytes']==8*value['numel'],'fresh dense output with zero offset')
        numerical=mathematical(bytes.fromhex(value['logical_hex']),bytes.fromhex(reference['logical_hex']),action)
    return memory,value,snapshot,numerical

def execute(run,row,s,unary):
    observed=row['observation'];sample=observed['input'];name=sample['id'];recipe=sample['input']
    run.call([],label=name+'/initialize')
    if sample['constructor_boundary']:
        run.call([s.create(run.wire,recipe)],label=name+'/inherited-constructor-refusal',error=2)
        run.observer.Memory(run.owner(name+'/constructor-reclaimed')['bytes']).population([],[])
        return dict(index=row['index'],id=name,status='OPEN_INHERITED_CONSTRUCTOR_BOUNDARY',math_executed=False,
            actual_Torch_reference_accepted=True,original_native_status=2,not_counted_as_math_success=True)
    first=run.call([s.create(run.wire,recipe),(147,1,2,run.wire.reference(1)),
        (147,1,3,run.wire.reference(1))],label=name+'/create')
    source=first[0]['value'];binding.need(first[0]['payload']==b'','full input response schema')
    memory,source_tensor,_,_=observe(run,unary,source,observed['initial']['snapshot'],first[1],first[2])
    memory.population([source],[source]);source_witness=run.observer.source_witness(memory,source)
    outputs=[];snapshots={};numerics=[]
    for call in observed['calls']:
        action=call['action'];binding.need(population.ACTION[action]==call['operation'],'original action order')
        answer=run.call([(170,1,action,source,0,0,0,0),(147,1,2,run.wire.reference(1)),
            (147,1,3,run.wire.reference(1))],label=name+'/unary-%d'%action)
        handle=answer[0]['value']
        binding.need(answer[0]['payload']==b'' and handle not in [source,*outputs],'fresh complete output response')
        after,tensor,snapshot,numeric=observe(run,unary,handle,call['snapshot'],answer[1],answer[2],action=action)
        binding.need(tensor['storage']!=source_tensor['storage'] and tensor['version_handle']!=source_tensor['version_handle'],
            'independent output Storage and Version')
        for old in [source,*outputs]:
            binding.need(run.observer.source_witness(after,old)==run.observer.source_witness(memory,old),
                'every complete input and prior output witness unchanged')
        for old in outputs:
            previous=after.tensor(old)
            binding.need(tensor['storage']!=previous['storage'] and tensor['version_handle']!=previous['version_handle'],
                'each output has its own Storage and Version')
        outputs.append(handle);snapshots[action]=snapshot
        numerics.append(dict(action=action,operation=call['operation'],**numeric))
        after.population([source,*outputs],[source,*outputs]);memory=after
    binding.need(run.observer.source_witness(memory,source)==source_witness,'whole source after all seven operations')
    released=run.call([(147,1,5,source)],label=name+'/release-input')
    binding.need(released[0]['value']==1 and released[0]['payload']==b'','complete input release')
    memory=run.observer.Memory(run.owner(name+'/input-released')['bytes']);memory.population(outputs,outputs)
    queried=run.call([command for h in outputs for command in ((147,1,2,h),(147,1,3,h))],label=name+'/surviving-outputs')
    after=run.observer.Memory(run.owner(name+'/after-output-queries')['bytes'])
    binding.need(after.raw==memory.raw,'all successful output queries preserve the entire Owner')
    after.population(outputs,outputs)
    for i,(call,handle) in enumerate(zip(observed['calls'],outputs)):
        actual=unary.observe(after,handle,snapshots[call['action']],queried[2*i],queried[2*i+1])
        binding.need(unary.snapshot(actual)==snapshots[call['action']],'all physical outputs survive input release')
    released=run.call([(147,1,5,h) for h in outputs],label=name+'/release-outputs')
    binding.need(all(x['value']==1 and x['payload']==b'' for x in released),'release every public output')
    run.observer.Memory(run.owner(name+'/all-reclaimed')['bytes']).population([],[])
    return dict(index=row['index'],id=name,status='PASS' if all(x['accepted'] for x in numerics) else 'FAIL_NUMERICAL',
        math_executed=True,operations=7,numerical=numerics,inputs_unchanged=True,outputs_survive_input_release=True,
        all_owners_reclaimed=True)

def controls(run,s,unary,fixture):
    recipe=fixture['input'];run.call([],label='controls/initialize')
    source=run.call([s.create(run.wire,recipe)],label='controls/create')[0]['value']
    before=run.observer.Memory(run.owner('controls/input')['bytes']);witness=run.observer.source_witness(before,source)
    def command(action):return [170,1,action,source,0,0,0,0]
    refusals=0
    for field,values in ((1,(0,2,s.MASK)),(2,(0,4,5,6,7,8,9,10,11,16,s.MASK)),
                         (4,(1,s.MASK)),(5,(1,s.MASK)),(6,(1,s.MASK)),(7,(1,s.MASK))):
        for value in values:
            op=command(12);op[field]=value
            run.call([op],label='controls/invalid-%d-%d'%(field,value),error=7);refusals+=1
    for action in population.ACTION:
        run.call([command(action),(s.MASK,)],label='controls/late-unknown-%d'%action,error=4);refusals+=1
    for handle in (0,s.MASK,before.tensor(source)['storage'],before.tensor(source)['version_handle']):
        run.call([[170,1,12,handle,0,0,0,0]],label='controls/invalid-handle-%d'%handle,error=1);refusals+=1
    after=run.observer.Memory(run.owner('controls/after-refusals')['bytes'])
    binding.need(run.observer.source_witness(after,source)==witness,'whole input survives every rollback')
    after.population([source],[source]);run.call([(147,1,5,source)],label='controls/release')
    run.observer.Memory(run.owner('controls/all-reclaimed')['bytes']).population([],[])
    return dict(status='PASS',refusals=refusals,complete_rollback=True,all_owners_reclaimed=True)

def baseline(run,s,sample):
    name='baseline/'+sample['id'];run.call([],label=name+'/initialize')
    source=run.call([s.create(run.wire,sample['input'])],label=name+'/create')[0]['value']
    memory=run.observer.Memory(run.owner(name+'/input')['bytes']);memory.population([source],[source])
    witness=run.observer.source_witness(memory,source)
    for action in (12,13,14,15):
        run.call([(170,1,action,source,0,0,0,0)],label=name+'/original-refusal-%d'%action,error=7)
    after=run.observer.Memory(run.owner(name+'/after')['bytes'])
    binding.need(run.observer.source_witness(after,source)==witness,'entire baseline input preserved')
    run.call([(147,1,5,source)],label=name+'/release')
    run.observer.Memory(run.owner(name+'/all-reclaimed')['bytes']).population([],[])
    return dict(status='PASS_ORIGINAL2448_REFUSAL_OBSERVED',rank=len(sample['input']['shape']),refusals=4)
