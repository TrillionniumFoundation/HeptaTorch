"""Public slice_scatter60007 finite model with the original complete Owner reader."""
import importlib.util
from pathlib import Path
import struct

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('slice_scatter60007_fixed_public_plan',HERE/'cases.py')
cases=importlib.util.module_from_spec(spec);spec.loader.exec_module(cases)
MASK=(1<<64)-1

def need(ok,message):
    if not ok:raise AssertionError(message)

def operation(wire,base,src,dim,start,end,step):
    flags=int(start is not None)|(int(end is not None)<<1)
    payload=struct.pack('<4Q',flags,(0 if start is None else start)&MASK,
                        (0 if end is None else end)&MASK,step&MASK)
    return (cases.WIRE,1,1,base,src,dim&MASK,wire.Payload(payload),len(payload))

def create(wire,row):
    values=[row['dtype'],len(row['shape']),row['offset'],row['storage_elements'],*row['shape'],*row['strides']]
    geometry=struct.pack('<'+'Q'*len(values),*values);raw=bytes.fromhex(row['physical_hex'])
    return (147,1,1,wire.Payload(geometry),len(geometry),wire.Payload(raw),len(raw),0)

def queries(handles):
    return [q for handle in handles for q in ((147,1,2,handle),(147,1,3,handle))]

def snapshot(tensor):
    row={k:tensor[k] for k in ('shape','strides','offset','numel','width','storage_bytes','physical_hex','logical_hex','version','is_view','requires_grad')}
    row.update(dtype=cases.DTYPES[tensor['dtype']][1],is_leaf=True,grad_fn=None,has_grad=False,device='cpu',layout='torch.strided')
    need(set(row)==set(cases.FIELDS),'complete literal17 snapshot')
    return row

def owned(handles,all_handles,sample):
    result=set(handles.values())
    if sample['src_kind']=='shared_slice' and 'src' in handles:result.add(all_handles['base'])
    return sorted(result)

def observe(run,stage,handles,all_handles,sample,expected,query_results,history):
    memory=run.observer.Memory(run.owner(stage)['bytes'])
    memory.population(owned(handles,all_handles,sample),list(handles.values()))
    need(len(query_results)==2*len(handles),'all actual query/read responses')
    snapshots={};identities={};actuals={}
    for i,(name,handle) in enumerate(handles.items()):
        actual=memory.tensor(handle);value=snapshot(actual)
        need(value==expected[name],(stage,name,'entire17 candidate model',value,expected[name]))
        q,r=query_results[2*i:2*i+2]
        need(q['opcode']==r['opcode']==147 and q['value']==r['value']==handle,'actual query result binding')
        words=struct.unpack('<'+'Q'*(len(q['payload'])//8),q['payload'])
        want=(1,actual['dtype'],actual['rank'],actual['numel'],actual['offset'],
            actual['storage_bytes']//actual['width'],actual['storage'],actual['version_handle'],actual['version'],
            0,int(actual['is_view']),actual['base_handle'],actual['geometry_hold'],actual['geometry_bytes'],
            *actual['shape'],*actual['strides'])
        need(words==want and r['payload'].hex()==actual['logical_hex'],'entire actual protocol metadata and logical bytes')
        snapshots[name]=value;actuals[name]=actual
        identities[name]={k:actual[k] for k in ('token','node','incarnation','storage','version_handle','geometry_hold','geometry_storage','base_handle')}
    for left,a in actuals.items():
        for right,b in actuals.items():
            if left==right:continue
            need(all(a[k]!=b[k] for k in ('token','node','incarnation')),'separate actual public Tensor identities')
            shared=sample['src_kind']=='shared_slice' and {left,right}=={'base','src'}
            need((a['storage']==b['storage'])==shared and (a['version_handle']==b['version_handle'])==shared,
                'exact declared input alias and independent output Storage/Version')
    relations=[]
    for left,a in actuals.items():
        for right,b in actuals.items():
            if left!=right:
                relations.append(dict(left=left,right=right,same_tensor=a['node']==b['node'] and a['incarnation']==b['incarnation'],
                    same_storage=a['storage']==b['storage'],left_version=a['version'],right_version=b['version']))
    history.append(dict(stage=stage,snapshots=snapshots,identities=identities,relations=relations))
    return memory

def initialize(run):
    run.call([],label='initialize')
    initial=run.observer.Memory(run.owner('initial-empty')['bytes'])
    need(initial.q(8)==1 and all(not initial.live_rows(k) for k in range(1,9))
         and all(initial.q(base+i*8)==0 for base in (4096,6144) for i in range(256)),
         'initial sentinel and all eight Owner tables empty')

def inputs(run,sample,history):
    base_row=sample['base'];src_row=cases.source_row(sample)
    expected={'base':cases.snapshot(base_row,0),'src':cases.snapshot(src_row,0)}
    records=run.call([create(run.wire,base_row),*queries([run.wire.reference(1)])],label='create-base')
    base=records[0]['value'];need(base!=0 and records[0]['payload']==b'','actual public base creation')
    handles={'base':base}
    memory=observe(run,'base-created',handles,handles,sample,expected,records[1:],history)
    before=run.observer.source_witness(memory,base)
    if sample['src_kind']=='shared_slice':
        view=sample['source_slice']
        start=0 if view['start'] is None else view['start']
        end=cases.MAX if view['end'] is None else view['end']
        command=(160,1,3,base,view['dim']&MASK,start&MASK,end&MASK,view['step']&MASK)
    else:
        need(sample['src_kind']=='independent','separate public input construction')
        command=create(run.wire,src_row)
    records=run.call([command,*queries([base,run.wire.reference(1)])],label='create-source')
    src=records[0]['value'];need(src not in (0,base) and records[0]['payload']==b'','actual public source creation')
    handles['src']=src
    memory=observe(run,'inputs-created',handles,handles,sample,expected,records[1:],history)
    after=run.observer.source_witness(memory,base)
    if sample['src_kind']=='shared_slice':run.observer.unchanged_source(before,after,1)
    else:need(after==before,'independent source creation preserves whole base')
    return handles,expected,memory

def release_all(run,sample,order,handles,expected,history,memory):
    remaining=dict(handles);all_handles=dict(handles)
    sequence=order.split('_')
    need(set(sequence)==set(handles) and len(sequence)==len(handles),'complete fixed release permutation')
    for step,role in enumerate(sequence):
        token=remaining.pop(role)
        run.call([(147,1,5,token)],label='release-'+role)
        memory=run.observer.Memory(run.owner('released-'+role)['bytes'])
        memory.population(owned(remaining,all_handles,sample),list(remaining.values()))
        if remaining:
            before=memory.raw
            records=run.call(queries(remaining.values()),label='query-after-release-'+role)
            memory=observe(run,'survivors-after-'+role,remaining,all_handles,sample,expected,records,history)
            need(memory.raw==before,'complete Owner value unchanged by public observation')
        run.call([operation(run.wire,token,all_handles['src'],sample['dim'],sample['start'],sample['end'],sample['step'])],
                 label='refuse-stale-'+role,error=1)
    need(not remaining,'all public handles released')
    return memory

def complete_record(sample,order,history,control=False):
    count=cases.counts(sample,control)
    need(sum(len(h['snapshots']) for h in history)==count['snapshots'],'complete fixed snapshot denominator')
    need(sum(len(h['relations']) for h in history)==count['relations'],'complete directed alias/Version denominator')
    return dict(input=sample,input_sha256=cases.digest(sample),release_order=order,observations=history,
        control=control,all_owners_reclaimed=True,
        status='PASS_PUBLIC_REFUSAL_CONTROL' if control else 'PASS_LITERAL_NATIVE_MODEL_ONLY',**count)

def execute(run,sample,order):
    need(order in cases.RELEASE_ORDERS,'fixed independent release order')
    if sample['src_kind']=='same_tensor':
        return execute_same_tensor(run,sample,order)
    history=[];initialize(run)
    handles,expected,memory=inputs(run,sample,history)
    before={k:run.observer.source_witness(memory,h) for k,h in handles.items()}
    command=operation(run.wire,handles['base'],handles['src'],sample['dim'],sample['start'],sample['end'],sample['step'])
    records=run.call([command,*queries([handles['base'],handles['src'],run.wire.reference(1)])],label='slice-scatter')
    output=records[0]['value'];need(output not in (0,*handles.values()) and records[0]['payload']==b'','fresh public slice_scatter output')
    handles['output']=output;outrow=cases.expected_output(sample);expected['output']=cases.snapshot(outrow,0)
    memory=observe(run,'scattered',handles,handles,sample,expected,records[1:],history)
    need(all(run.observer.source_witness(memory,handles[k])==v for k,v in before.items()),'both complete inputs unchanged by slice_scatter')
    output_witness=run.observer.source_witness(memory,output)
    records=run.call([(163,1,1,handles['src'],0,0,0,0),*queries(handles.values())],label='fill-source-zero')
    expected.update(cases.after_source_zero(sample))
    memory=observe(run,'source-mutated',handles,handles,sample,expected,records[1:],history)
    need(run.observer.source_witness(memory,output)==output_witness,'shared or independent source mutation cannot alter new output')
    input_witness={k:run.observer.source_witness(memory,handles[k]) for k in ('base','src')}
    records=run.call([(163,1,1,output,0,0,0,0),*queries(handles.values())],label='fill-output-zero')
    expected['output']=cases.snapshot(cases.zeroed(outrow),1)
    memory=observe(run,'output-mutated',handles,handles,sample,expected,records[1:],history)
    need(all(run.observer.source_witness(memory,handles[k])==v for k,v in input_witness.items()),'output mutation leaves both input witnesses unchanged')
    for refusal in cases.refusals(sample):
        run.call([operation(run.wire,handles['base'],handles['src'],refusal['dim'],refusal['start'],refusal['end'],refusal['step'])],
                 label='refuse-'+refusal['name'],error=refusal['status'])
    run.call([command,operation(run.wire,handles['base'],handles['src'],sample['dim'],sample['start'],sample['end'],0)],
             label='late-valid-copy-then-step-error',error=2)
    release_all(run,sample,order,handles,expected,history,memory)
    need(len(history)==7,'all seven accepted public checkpoints')
    return complete_record(sample,order,history)

def execute_control(run,sample,order):
    need(order in cases.CONTROL_RELEASE_ORDERS,'separate fixed public control release order')
    history=[];initialize(run);handles,expected,memory=inputs(run,sample,history)
    command=operation(run.wire,handles['base'],handles['src'],sample['dim'],sample['start'],sample['end'],sample['step'])
    run.call([command],label='public-domain-or-argument-refusal',error=sample['status'])
    run.call([create(run.wire,cases.tensor([],seed=7)),command],
             label='late-public-create-then-refusal',error=sample['status'])
    release_all(run,sample,order,handles,expected,history,memory)
    need(len(history)==3,'all separate control public checkpoints')
    return complete_record(sample,order,history,True)

def execute_same_tensor(run,sample,order):
    need(sample['src_kind']=='same_tensor' and order in cases.RELEASE_ORDERS,'fixed identical-input recipe')
    history=[];initialize(run)
    records=run.call([create(run.wire,sample['base']),*queries([run.wire.reference(1)])],label='create-base')
    base=records[0]['value'];need(base!=0 and records[0]['payload']==b'','one actual public input Tensor')
    handles={'base':base};expected={'base':cases.snapshot(sample['base'],0)}
    memory=observe(run,'base-created',handles,handles,sample,expected,records[1:],history)
    before=memory.raw
    records=run.call(queries([base]),label='bind-same-public-input')
    memory=observe(run,'identical-input-bound',handles,handles,sample,expected,records,history)
    need(memory.raw==before,'the second argument is the same public Tensor, without another allocation')
    input_witness=run.observer.source_witness(memory,base)
    command=operation(run.wire,base,base,sample['dim'],sample['start'],sample['end'],sample['step'])
    records=run.call([command,*queries([base,run.wire.reference(1)])],label='slice-scatter-identical-inputs')
    output=records[0]['value'];need(output not in (0,base) and records[0]['payload']==b'','fresh output from identical public inputs')
    handles['output']=output;outrow=cases.expected_output(sample);expected['output']=cases.snapshot(outrow,0)
    memory=observe(run,'scattered',handles,handles,sample,expected,records[1:],history)
    need(run.observer.source_witness(memory,base)==input_witness,'identical input remains unchanged by scatter')
    output_witness=run.observer.source_witness(memory,output)
    records=run.call([(163,1,1,base,0,0,0,0),*queries(handles.values())],label='fill-identical-source-zero')
    expected['base']=cases.snapshot(cases.zeroed(sample['base']),1)
    memory=observe(run,'source-mutated',handles,handles,sample,expected,records[1:],history)
    need(run.observer.source_witness(memory,output)==output_witness,'input mutation cannot alter copied output')
    input_witness=run.observer.source_witness(memory,base)
    records=run.call([(163,1,1,output,0,0,0,0),*queries(handles.values())],label='fill-output-zero')
    expected['output']=cases.snapshot(cases.zeroed(outrow),1)
    memory=observe(run,'output-mutated',handles,handles,sample,expected,records[1:],history)
    need(run.observer.source_witness(memory,base)==input_witness,'output mutation cannot alter identical input')
    for refusal in cases.refusals(sample):
        run.call([operation(run.wire,base,base,refusal['dim'],refusal['start'],refusal['end'],refusal['step'])],
                 label='refuse-'+refusal['name'],error=refusal['status'])
    run.call([command,operation(run.wire,base,base,sample['dim'],sample['start'],sample['end'],0)],
             label='late-valid-copy-then-step-error',error=2)
    remaining=dict(handles);all_handles=dict(handles)
    sequence=['base','output'] if order==cases.RELEASE_ORDERS[0] else ['output','base']
    for role in sequence:
        token=remaining.pop(role)
        run.call([(147,1,5,token)],label='release-'+role)
        memory=run.observer.Memory(run.owner('released-'+role)['bytes'])
        memory.population(owned(remaining,all_handles,sample),list(remaining.values()))
        if remaining:
            before=memory.raw
            records=run.call(queries(remaining.values()),label='query-after-release-'+role)
            memory=observe(run,'survivors-after-'+role,remaining,all_handles,sample,expected,records,history)
            need(memory.raw==before,'complete Owner value unchanged by identical-input observation')
        run.call([operation(run.wire,token,base,sample['dim'],sample['start'],sample['end'],sample['step'])],
                 label='refuse-stale-'+role,error=1)
    need(not remaining and len(history)==6,'both actual Tensor handles released and six public checkpoints')
    record=complete_record(sample,order,history)
    record.update(input_tensor_identity_alias=True,unique_release_order=sequence)
    return record
