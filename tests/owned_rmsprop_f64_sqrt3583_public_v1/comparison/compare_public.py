#!/usr/bin/env python3
"""Exact independent public-response replay and fixed-Torch observation join.

Reads only saved ordinary files. This module never launches a native executable,
imports an optimizer implementation, or computes an RMSprop expected value.
"""
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import stat
import struct
import sys

SOURCE={'bytes':11554242,'sha256':'a34325a1a11606729e5eb0dbccd3133a1ac95635ea99d8b5daaac30912995b9e'}
NATIVE={'bytes':13058048,'sha256':'e5945e5e4e1bf2214a2d5bdabb7980dd584611577b1ada807f180476f15944e0'}
CASE_PIN={'bytes':96157,'sha256':'4f19878630a3f6110ef50a3c62afbac702b80e23f13da88a518bcdcda0c440ce'}
OPTIONS=('lr','alpha','eps','weight_decay','momentum','centered','maximize')
STATES=('step','square_avg','grad_avg','momentum_buffer')
FIELDS=('dtype','element_size','shape','strides','numel','storage_bytes','storage_offset',
        'version','requires_grad','is_leaf','retains_grad','logical_hex')
OLD_COMMON=('name','initial','cycles','held_gradients','held_states_after_optimizer_release','snapshots')
COMMON=OLD_COMMON+('default_dtype_trace',)
BAD=('timed_out','error','execution_error','resource_violation','forced_cleanup','cleanup_errors',
     'terminated_process_groups','running_descendants_after_cleanup')
def need(v,message):
    if not v:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
    path=Path(path);a=path.lstat()
    need(stat.S_ISREG(a.st_mode) and not path.is_symlink(),'ordinary whole file '+str(path))
    raw=path.read_bytes();z=path.lstat()
    need(all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')),
         'stable whole file '+str(path))
    return raw
def save(path,obj):
    with path.open('x') as stream:stream.write(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n')
def words(raw):
    need(len(raw)%8==0,'complete integer word payload')
    return struct.unpack('<'+'Q'*(len(raw)//8),raw)
def Q(values):return struct.pack('<'+'Q'*len(values),*values)
def option_words(options):
    return [struct.unpack('<Q',struct.pack('<d',options[k]))[0] for k in OPTIONS[:5]]+[
        int(options[k]) for k in OPTIONS[5:]]+[0]
def complete_process(receipt,directory,admit):
    need(receipt['started'] and receipt['pid']>0 and receipt['exit_code']==0 and
         receipt['stdout_EOF'] and receipt['stderr_EOF'] and receipt['stderr_bytes']==0 and
         not any(receipt.get(k) for k in BAD),'all unchanged process terminal predicates')
    for stream in ('stdout','stderr'):
        admit(directory/('runner.'+stream),dict(bytes=receipt[stream+'_bytes'],sha256=receipt[stream+'_sha256']))

def outer_frames(raw,magic):
    result=[];at=0
    while at<len(raw):
        need(at+16<=len(raw),'complete outer frame header')
        got,size=struct.unpack_from('<8sQ',raw,at)
        need(got==magic and 32<=size<=1<<20 and at+16+size<=len(raw),'whole normal public frame')
        result.append(raw[at:at+16+size]);at+=16+size
    need(at==len(raw),'whole transcript consumed')
    return result
def decode_request(frame):
    body=frame[16:];magic,count,size,reserved=struct.unpack_from('<8s3Q',body)
    need(magic==b'HTORCH03' and size==len(body) and reserved==0 and 32+64*count<=len(body),
         'complete public request envelope')
    return body,[struct.unpack_from('<8Q',body,32+64*i) for i in range(count)]
def decode_response(frame):
    body=frame[16:];magic,version,count,status=struct.unpack_from('<8s3Q',body)
    need(magic==b'HTORSP03' and version==3 and status==0,'successful public response envelope')
    at=32;result=[]
    for _ in range(count):
        need(at+32<=len(body),'complete response record')
        opcode,error,value,size=struct.unpack_from('<4Q',body,at);at+=32
        need(error==0 and at+size<=len(body),'complete successful public response record')
        result.append((opcode,value,body[at:at+size]));at+=size
    need(at==len(body),'every response byte consumed')
    return result
def literal(body,command):
    need(command[0]==97 and command[1] in (0,4) and command[2]==96 and not any(command[3:]),'exact public F32/F64 factory command')
    dtype=command[1];width=4 if dtype==0 else 8;format='f' if dtype==0 else 'd'
    cfg=struct.unpack_from('<8Q',body,96);rank,requires=cfg[:2];shape=list(cfg[2:2+rank]);offset,size=cfg[6:]
    need(rank<=4 and requires in (0,1) and not any(cfg[2+rank:6]) and offset==160 and
         offset+size==len(body) and size==width*math.prod(shape),'complete public literal input layout')
    need(all(math.isfinite(x) for x in struct.unpack('<'+format*(size//width),body[offset:])),'finite literal values')
    return dict(dtype=dtype,shape=shape,requires=bool(requires),logical_hex=body[offset:].hex())
def encoded_input(description):
    dtype=description['dtype'];need(dtype in (0,4),'explicit finite F32/F64 input dtype')
    return dict(dtype=dtype,shape=description['shape'],requires=bool(description.get('requires',False)),
                logical_hex=struct.pack('<'+('f' if dtype==0 else 'd')*len(description['values']),*description['values']).hex())

def reported_snapshots(row):
    result=[];state_order=[]
    def phase(parameters):
        for index,p in enumerate(parameters):
            need(set(p)=={'parameter','gradient','state_mask','state'},'complete reported parameter phase')
            mask=0
            for field,name in enumerate(STATES,1):
                if name in p['state']:
                    mask|=1<<field;result.append(p['state'][name]);key=f'{index}:{name}'
                    if key not in state_order:state_order.append(key)
            need(set(p['state']).issubset(STATES) and p['state_mask']==mask,'all report state fields and mask')
            result.append(p['parameter'])
            if p['gradient'] is not None:result.append(p['gradient'])
    phase(row['initial']['parameters'])
    for cycle in row['cycles']:phase(cycle['before']);phase(cycle['after'])
    result.extend(row['held_gradients'])
    need(set(state_order)==set(row['held_states_after_optimizer_release']),'every held state reported after normal release')
    result.extend(row['held_states_after_optimizer_release'][key] for key in state_order)
    need(len(result)==row['snapshots'],'every reported snapshot counted')
    for value in result:
        need(set(value)==set(FIELDS) and (value['dtype'],value['element_size']) in ((0,4),(4,8)) and
             value['numel']==math.prod(value['shape']) and len(value['strides'])==len(value['shape']),
             'all twelve declared snapshot fields')
        raw=bytes.fromhex(value['logical_hex'])
        need(len(raw)==value['element_size']*value['numel'] and all(math.isfinite(x) for x in struct.unpack('<'+('f' if value['dtype']==0 else 'd')*value['numel'],raw)),
             'all reported finite F32/F64 words')
    return result

def replay(spec,row,directory,admit):
    transport=json.loads(admit(directory/'transport.json'))
    need(transport==row['transport'] and transport['pid']==row['actual_pid'] and transport['exit_code']==0 and
         transport['stdin_closed_normally'] and transport['stdout_EOF'] and transport['stderr_EOF'] and
         transport['only_public_protocol_used'] and not transport['process_memory_accessed'] and transport['native']==NATIVE,
         'actual normal native transport terminal')
    need(not admit(directory/'stderr.bin',transport['stderr']) and
         not admit(directory/'stdout-after-eof.bin',transport['stdout_after_final_response']),'both actual clean native EOFs')
    request_raw=admit(directory/'requests.frames.bin',transport['requests'])
    response_raw=admit(directory/'responses.frames.bin',transport['responses'])
    requests=outer_frames(request_raw,b'HTOWNR01');responses=outer_frames(response_raw,b'HTOWNS01')
    ledger=json.loads(admit(directory/'frames.json'))
    need(len(requests)==len(responses)==len(ledger)==row['frames']==transport['frames'],'complete paired frame populations')
    need(json.loads(admit(directory/'report.json'))==row,'actual case file equals combined row')
    snapshots=[];params=[];factories=[];mutations=[];counts=Counter();opt=None;groups=[];pending=None
    published={};state_inventory={};tensor_identities={};state_generations={};audit=0;released=[]
    group_reads=[];state_reads=[];gradient_reads=[];ambient=0;default_dtype_trace=[]
    def group_words(g):
        mask=0;opts=[0]*8
        for key,value in g['overrides'].items():
            i=OPTIONS.index(key);mask|=1<<i
            opts[i]=struct.unpack('<Q',struct.pack('<d',value))[0] if i<5 else int(value)
        return [len(g['params']),mask,*opts,*[params[i] for i in g['params']]]
    additions=iter(g for cycle in spec['cycles'] for g in cycle.get('add_groups',[]))
    for index,(request,response,entry) in enumerate(zip(requests,responses,ledger,strict=True)):
        body,commands=decode_request(request);actual=decode_response(response)
        need(len(commands)==len(actual) and [c[0] for c in commands]==[r[0] for r in actual]==entry['opcodes'] and
             entry['frame']==index+1 and entry['pid']==row['actual_pid'] and entry['request']==pin(request) and
             entry['response']==pin(response),'actual complete frame ledger identities')
        opcodes=[c[0] for c in commands]
        if opcodes==[13,96,94]:
            need(pending is None and len({c[1] for c in commands})==1,'one complete Tensor metadata sequence')
            w=words(actual[0][2]);typed=words(actual[1][2]);retains=actual[2][1]
            need(len(w)==16 and len(typed)==4 and not actual[2][2],'all public metadata words')
            rank,numel,requires=w[:3];dtype,width,generation,leaf=typed
            need(rank<=4 and (dtype,width) in ((0,4),(4,8)) and generation>0 and requires in (0,1) and leaf in (0,1) and retains in (0,1),
                 'actual finite CPU F32/F64 Tensor public metadata')
            shape=list(w[3:3+rank]);strides=list(w[7:7+rank]);storage,version_id,version,offset,storage_bytes=w[11:]
            need(math.prod(shape)==numel and offset%width==0,'actual public shape and element offset')
            token=commands[0][1];identity=(storage,version_id,generation)
            if token in tensor_identities:need(tensor_identities[token]==identity,'stable public Tensor identity')
            else:tensor_identities[token]=identity
            pending=(token,dict(dtype=dtype,element_size=width,shape=shape,strides=strides,numel=numel,storage_bytes=storage_bytes,
                storage_offset=offset//width,version=version,requires_grad=bool(requires),is_leaf=bool(leaf),retains_grad=bool(retains)))
        elif opcodes==[98]:
            c=commands[0];r=actual[0]
            need(pending is not None and c[1]==pending[0] and c[2]==0 and c[3]==pending[1]['numel'] and
                 r[1]==c[3] and len(r[2])==pending[1]['element_size']*c[3],'complete public logical output for preceding Tensor metadata')
            value=pending[1];value['logical_hex']=r[2].hex();snapshots.append(value);pending=None
        else:need(pending is None,'uninterrupted complete Tensor snapshot')
        for c,r in zip(commands,actual,strict=True):
            op,value,payload=r;counts[op]+=1
            need(op in (13,41,53,71,72,73,74,75,76,77,78,79,91,92,94,96,97,98,60080,60081),'declared normal public protocol only')
            if op==60080:
                need(c[1] in (0,4) and not any(c[2:]) and value==1 and not payload,'whole normal scalar dtype set command/result')
                ambient=c[1];mutations.append((60080,ambient))
            elif op==60081:
                need(not any(c[1:]) and value==ambient and not payload,'whole normal scalar dtype get command/result')
                default_dtype_trace.append(value)
            elif op==97:
                desc=literal(body,c);need(value>0 and not payload,'normal public literal publication')
                factories.append((value,desc))
                if len(params)<len(spec['parameters']):params.append(value)
            elif op==71:
                need(opt is None and c[1]==4 and c[2]==96 and c[3]==160 and not any(c[4:]) and value>0,
                     'normal kind-4 creation with complete scalar/group payloads')
                opt=value;groups.extend(spec['initial_groups']);group_payload=[len(groups)]
                for g in groups:group_payload.extend(group_words(g))
                need(body[96:160]==Q(option_words(spec['defaults'])) and body[160:]==Q(group_payload),
                     'all exact F64 default words, override masks, and creation members')
                total=sum(len(g['params']) for g in groups)
                need(words(payload)==(len(groups),total,total,0),'complete normal creation inventory')
                mutations.append((71,))
            elif op==79:
                g=next(additions);need(c[1]==opt and c[2]==96 and not any(c[3:]) and body[96:]==Q(group_words(g)),
                                     'complete actual add_group payload')
                groups.append(g);total=sum(len(x['params']) for x in groups)
                need(value>0 and words(payload)==(len(groups),total,total,0),'complete actual add_group result')
                mutations.append((79,))
            elif op==74:
                need(c[1]==opt and c[2]<len(groups),'live normal group selection');gi=c[2];g=groups[gi];w=words(payload)
                need(len(w)==10+2*len(g['params']) and w[:2]==(gi,len(g['params'])) and value==len(g['params']) and
                     list(w[2:10])==option_words(dict(spec['defaults'],**g['overrides'])),'complete actual inherited F64 group options')
                for pi,p in enumerate(g['params']):need(w[10+2*pi]>0 and w[11+2*pi]==params[p],'actual group member/incarnation')
                group_reads.append(dict(params=list(g['params']),option_words=[f'{x:016x}' for x in w[2:10]]))
            elif op==75:
                need(c[1]==opt and value==params[groups[c[2]]['params'][c[3]]] and not payload,'actual parameter publication')
            elif op==76:
                need(c[1]==opt,'normal state selection');key=(c[2],c[3]);g=groups[c[2]];pindex=g['params'][c[3]]
                options=dict(spec['defaults'],**g['overrides']);expected=6|(8 if options['centered'] else 0)|(16 if options['momentum']>0 else 0)
                w=words(payload);need(len(w)==10 and w[0]>0 and w[1] in (0,expected) and value==int(w[1]!=0),'all four independent state slots')
                for field in range(1,5):
                    generation,token=w[2*field:2*field+2];statekey=(pindex,field)
                    if w[1]&(1<<field):
                        need(generation>0 and token in (0,published.get(statekey,0)),'actual active state identity')
                        if statekey in state_generations:need(generation==state_generations[statekey],'stable public state incarnation')
                        else:state_generations[statekey]=generation
                        if statekey in published:need(token==published[statekey],'previously published active state token')
                    else:need(generation==token==0,'independent absent state slot')
                state_inventory[key]=w;state_reads.append((pindex,w[1]))
            elif op==77:
                need(c[1]==opt and not payload,'normal state publication');key=(c[2],c[3]);w=state_inventory[key]
                field=c[4];need(1<=field<=4 and bool(value)==bool(w[1]&(1<<field)),'optional state publication matches independent mask')
                if value:
                    statekey=(groups[c[2]]['params'][c[3]],field)
                    if statekey in published:need(value==published[statekey],'stable public state handle')
                    else:published[statekey]=value
            elif op in (72,73,78):
                need(c[1]==opt and value>0 and not payload,'successful normal optimizer mutation')
                mutations.append((op,c[2]) if op==73 else (op,))
            elif op==92:
                need(c[1] in params and value>0 and not payload,'successful normal public gradient assignment')
                mutations.append((92,c[1],c[2]))
            elif op==91:
                need(c[1] in params and not payload,'complete public gradient publication');gradient_reads.append((c[1],value))
            elif op==53:
                need(value==1 and not payload,'successful normal full runtime audit');audit+=1
            elif op==41:
                need(value>0 and not payload and c[1] not in released,'one ordinary release per handle');released.append(c[1])
    need(pending is None and next(additions,None) is None,'all complete snapshot and declared group sequences')
    need(len(params)==len(spec['parameters']) and len(set(params))==len(params),'distinct actual parameters')
    expected_factories=[encoded_input(p) for p in spec['parameters']];expected_mutations=[];factory_index=len(params)
    if spec.get('default_scalar_dtype',0):expected_mutations.append((60080,spec['default_scalar_dtype']))
    expected_mutations.append((71,))
    for cycle in spec['cycles']:
        if 'default_scalar_dtype' in cycle:expected_mutations.append((60080,cycle['default_scalar_dtype']))
        expected_mutations.extend((79,) for _ in cycle.get('add_groups',[]));action=cycle['action']
        if action in ('none','zero'):expected_mutations.append((73,int(action=='none')))
        elif action=='set':
            for token,p,g in zip(params,spec['parameters'],cycle['gradients'],strict=True):
                if g is None:grad=0
                else:
                    expected_factories.append(encoded_input(dict(dtype=p['dtype'],shape=p['shape'],values=g,requires=False)))
                    need(factory_index<len(factories),'actual gradient factory present');grad=factories[factory_index][0];factory_index+=1
                expected_mutations.append((92,token,grad))
        else:need(action=='reuse','declared public cycle action')
        expected_mutations.append((72,))
    expected_mutations.extend(((73,1),(78,)))
    need([f[1] for f in factories]==expected_factories and mutations==expected_mutations,'every declared finite input and complete mutation sequence')
    need(audit==2 and counts[71]==counts[78]==1 and counts[72]==len(spec['cycles']) and counts[79]==len(groups)-len(spec['initial_groups']),
         'complete normal public operation counts')
    need(set(published.values()).isdisjoint(params) and len(set(published.values()))==len(published),'independent parameter/state publications')
    need(set(released)==set(params)|{f[0] for f in factories}|set(published.values())|{g for _,g in gradient_reads if g},
         'all observed ordinary published handles released')
    contract=scalar_contract(spec,row)
    need(default_dtype_trace==contract['trace'],'every scalar getter independently decoded from actual responses')
    actual_report=reported_snapshots(row)
    need(snapshots==actual_report,'every report snapshot equals independently decoded native response bytes')
    expected_groups=list(row['initial']['groups'])
    for cycle in row['cycles']:expected_groups.extend(cycle['groups'])
    need(group_reads==expected_groups,'all group observations equal independent transcript decode')
    expected_states=[];active_groups=list(spec['initial_groups'])
    def phase_masks(phase):
        members={p for group in active_groups for p in group['params']}
        for index,p in enumerate(phase):
            if index in members:expected_states.extend([(index,p['state_mask'])]*2)
            else:need(p['state_mask']==0 and not p['state'],'unregistered parameter has no optimizer state')
    phase_masks(row['initial']['parameters'])
    for cycle,observed in zip(spec['cycles'],row['cycles'],strict=True):
        active_groups.extend(cycle.get('add_groups',[]));phase_masks(observed['before']);phase_masks(observed['after'])
    need(state_reads==expected_states,'every reported mask equals both actual independent state inventories')
    for index,token in enumerate(params):
        tokens=[token]+[published[(index,field)] for field in range(1,5) if (index,field) in published]
        storage=[tensor_identities[value][0] for value in tokens]
        need(len(storage)==len(set(storage)),'public identities show independent parameter/state storage')
    return dict(name=spec['name'],pid=row['actual_pid'],frames=len(requests),snapshots=len(snapshots),
        f32_words=sum(s['numel'] for s in snapshots if s['dtype']==0),f64_words=sum(s['numel'] for s in snapshots if s['dtype']==4),
        metadata_fields=11*len(snapshots),scalar_contract=contract,
        state_inventory_responses=len(state_reads),group_inventory_responses=len(group_reads),
        normal_operation_counts={str(k):v for k,v in sorted(counts.items())},
        every_input_and_mutation_matched=True,every_snapshot_matched=True,every_independent_state_slot_checked=True,
        complete_normal_release=True,requests=pin(request_raw),responses=pin(response_raw))

def compare(left,right,path,differences):
    if type(left) is not type(right):differences.append(dict(path=path,reference=left,native=right));return
    if isinstance(left,dict):
        if set(left)!=set(right):differences.append(dict(path=path+'/keys',reference=sorted(left),native=sorted(right)))
        for key in sorted(set(left)&set(right)):compare(left[key],right[key],path+'/'+key,differences)
    elif isinstance(left,list):
        if len(left)!=len(right):differences.append(dict(path=path+'/length',reference=len(left),native=len(right)))
        for i,(a,b) in enumerate(zip(left,right)):compare(a,b,path+'/'+str(i),differences)
    elif left!=right:differences.append(dict(path=path,reference=left,native=right))

def scalar_contract(spec,row):
    current=spec.get('default_scalar_dtype',0);trace=[0,current];seen={}
    def phase(parameters):
        for index,p in enumerate(parameters):
            need(p['parameter']['dtype']==spec['parameters'][index]['dtype'] and (p['gradient'] is None or p['gradient']['dtype']==p['parameter']['dtype']),
                 'parameter and gradient factory dtypes match their declared F32/F64 inputs')
            for name,value in p['state'].items():
                if name=='step':
                    if index not in seen:seen[index]=current
                    need(value['dtype']==seen[index] and value['element_size']==(8 if seen[index]==4 else 4) and
                         value['shape']==[] and value['strides']==[] and value['numel']==1,
                         'lazy step allocation and existing scalar state retain their own actual dtype')
                else:need(value['dtype']==spec['parameters'][index]['dtype'],'moment tensors retain their individual parameter dtype')
    phase(row['initial']['parameters'])
    for declared,cycle in zip(spec['cycles'],row['cycles'],strict=True):
        current=declared.get('default_scalar_dtype',current);trace.extend([current,current])
        phase(cycle['before']);phase(cycle['after'])
    trace.append(current)
    need(row['default_dtype_trace']==trace,'complete actual default scalar dtype trace')
    for key,value in row['held_states_after_optimizer_release'].items():
        index,name=key.split(':');expected=seen[int(index)] if name=='step' else spec['parameters'][int(index)]['dtype']
        need(value['dtype']==expected,'normal optimizer release preserves every held state dtype')
    return dict(trace=trace,parameter_step_dtypes={str(k):v for k,v in seen.items()})

def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    for name in ('cases','reference-output','native-output','reference-source','native-source','prior-public-root','output'):
        parser.add_argument('--'+name,type=Path,required=True)
    a=parser.parse_args();need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
                             'isolated checked independent comparator')
    a.output.mkdir(parents=True,exist_ok=False);inputs={}
    def admit(path,want=None):
        raw=read(path);identity=pin(raw)
        if want is not None:need(identity==want,'complete admitted comparison input '+str(path))
        inputs[str(Path(path).resolve())]=identity;return raw
    plan=json.loads(admit(a.cases,CASE_PIN));need(plan['case_count']==63 and len(plan['cases'])==63 and plan['cycles']==314,
                                               'all 63 frozen finite public cases, retaining every earlier 31 case')
    prior_plan=json.loads(admit(a.native_source/'parent-public-cases.json',dict(bytes=47141,sha256='8a0324861d37e26d5593ebb090596cfe46219f796ef3cf650ee89deee3f82647')))
    need(plan['cases'][:31]==prior_plan['cases'],'all earlier 31 case dictionaries remain unchanged')
    prior_reference=json.loads(admit(a.prior_public_root/'public-reference-observed-v2/reference.json',dict(bytes=1096197,sha256='a888c3035b5c1bd074328acb36e34c13ecb1baa8f0a145e7f7fa8c1b6b361695')))
    prior_native=json.loads(admit(a.prior_public_root/'public-native-observed-v1/native/report.json',dict(bytes=1137728,sha256='bff764686df359e9c261ad025aff32ef36c7d577eee37760695a199c63962d69')))
    need(prior_reference['cases']==prior_native['cases']==31 and prior_reference['snapshots']==prior_native['snapshots']==1740,
         'complete actually qualified earlier observations retained')
    custody=json.loads(admit(a.reference_output/'report.json'))
    reference=json.loads(admit(a.reference_output/'reference.json',custody['reference']))
    need(custody['status']=='PASS_FIXED_REFERENCE_CUSTODY_AND_FINITE_OBSERVATION' and custody['entire_before_after_custody_equal'] and
         custody['lock_released'] and custody['custody_before']==custody['custody_after'],'whole fixed installation custody')
    before=admit(a.reference_output/'custody-before.json',custody['custody_before'])
    need(before==admit(a.reference_output/'custody-after.json',custody['custody_after']),'entire actual before/after custody bytes')
    complete_process(custody['process'],a.reference_output/'process',admit)
    need(reference['status']=='PASS_ALL_FIXED_PUBLIC_REFERENCE_OBSERVATIONS' and not reference['failed_cases'] and
         reference['torch_version']=='2.15.0+cpu' and reference['torch_build']=='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e' and
         reference['inventory_commit']=='31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457' and
         reference['cpu_capability']=='avx2' and reference['threads']==1 and reference['fields']==list(FIELDS) and
         reference['cases_file']==CASE_PIN,'actual fixed Torch public reference and complete profile')
    outer=json.loads(admit(a.native_output/'report.json'));native=json.loads(admit(a.native_output/'native/report.json',outer['native_report']))
    need(outer['status']=='PASS_RESOURCE_OBSERVED_PUBLIC_NATIVE_ONLY' and outer['source']==SOURCE and outer['native']==NATIVE and
         outer['only_public_protocol_used'] and not outer['process_memory_accessed'] and outer['original_resource_limits_unchanged'] and
         outer['whole_original_supervisor_preserved'],'complete actually executed public production native resource gate')
    complete_process(outer['process'],a.native_output/'control',admit)
    need(json.loads(admit(a.native_output/'control/terminal.json'))==outer['process'],'entire actual native terminal receipt')
    resources=json.loads(admit(a.native_output/'control/resource-report.json',outer['resource_report']))
    need(resources['sample_count']>0 and resources['actual_process_resource_violation'] is None and
         resources['final_resource_violation'] is None,'all actual normal public process resource samples')
    need(native['status']=='PASS_ALL_PUBLIC_NATIVE_OBSERVATIONS' and not native['failed_cases'] and native['source']==SOURCE and
         native['native']==NATIVE and native['only_public_protocol_used'] and not native['process_memory_accessed'] and
         native['HIA_native_executed'] and not native['Torch_executed'] and not native['host_expected_numeric_values_computed'] and
         native['cases_file']==CASE_PIN,'all actual public native observations')
    for source,name,want in ((a.reference_source,'reference-source-manifest.json',custody['reference_source_manifest']),
                             (a.native_source,'native-source-manifest.json',outer['native_manifest'])):
        manifest=json.loads(admit(source/name,want))
        for filename,identity in manifest['files'].items():admit(source/filename,identity)
    need(pin(admit(a.reference_source/'reference.py'))==reference['producer'],'actual reference producer identity')
    for obj in (native,outer):
        for path,identity in obj['inputs'].items():admit(path,identity)
    names=[spec['name'] for spec in plan['cases']]
    need(len(set(names))==63 and names==[row['name'] for row in reference['rows']]==[row['name'] for row in native['rows']],
         'complete ordered unique public case populations')
    need(reference['cases']==native['cases']==outer['cases']==63 and reference['cycles']==native['cycles']==outer['cycles']==314 and
         reference['snapshots']==native['snapshots']==outer['snapshots']==3660 and native['frames']==outer['frames']==16119,
         'complete actual case/cycle/snapshot/frame counts')
    differences=[];replays=[];regression_differences=[]
    for index,(spec,ref,row) in enumerate(zip(plan['cases'],reference['rows'],native['rows'],strict=True)):
        need(ref['status']=='PASS_FIXED_PUBLIC_REFERENCE_OBSERVATION' and row['status']=='PASS_PUBLIC_NATIVE_OBSERVATION' and
             row['normal_public_releases_complete'] and row['only_public_protocol_used'] and not row['process_memory_accessed'] and
             not row.get('error') and not row.get('finish_error') and not row.get('cleanup_errors'),'every actual complete case succeeded')
        need(len(ref['cycles'])==len(row['cycles'])==len(spec['cycles']),'complete declared cycles')
        reported_snapshots(ref);scalar_contract(spec,ref)
        if index<31:
            for role,old,current in (('reference',prior_reference['rows'][index],ref),('native',prior_native['rows'][index],row)):
                compare({k:old[k] for k in COMMON},{k:current[k] for k in COMMON},role+'/'+spec['name'],regression_differences)
        compare({k:ref[k] for k in COMMON},{k:row[k] for k in COMMON},spec['name'],differences)
        replays.append(replay(spec,row,a.native_output/'native'/f'{index:02d}',admit))
    need(sum(r['snapshots'] for r in replays)==3660 and sum(r['frames'] for r in replays)==16119,'all independent public replays complete')
    need(sum(r['snapshots'] for r in replays[:31])==1740 and sum(r['f32_words'] for r in replays[:31])==5488 and
         sum(r['f64_words'] for r in replays[:31])==16,'complete earlier 31-case regression population')
    need(sum(r['f64_words'] for r in replays)==5390 and sum(r['f32_words'] for r in replays)==5908,
         'all independently counted F32/F64 parameters, gradients, and scalar/moment states')
    differences.extend(regression_differences)
    admit(Path(__file__))
    for path,want in inputs.items():need(pin(read(path))==want,'all comparison inputs unchanged after whole read')
    report=dict(schema='heptatorch.owned-rmsprop-f64-sqrt3583.public-exact-join.v1',
        status='PASS_ALL_PUBLIC_EXACT_AND_TRANSCRIPTS' if not differences else 'FAIL_PUBLIC_DIFFERENCES',
        cases=63,cycles=314,snapshots=3660,fields_per_snapshot=12,metadata_fields=11*3660,
        f32_words=sum(r['f32_words'] for r in replays),f64_words=sum(r['f64_words'] for r in replays),frames=16119,difference_count=len(differences),differences=differences,
        source=SOURCE,native=NATIVE,cases_file=CASE_PIN,reference=custody['reference'],native_report=outer['native_report'],
        reference_actual_pid=custody['process']['pid'],native_actual_pids=[row['pid'] for row in replays],
        replays=replays,inputs=inputs,all_inputs_unchanged=True,full_reference_custody_equal=True,
        only_public_protocol_used=True,process_memory_accessed=False,independent_raw_public_response_decode=True,
        expected_numeric_values_computed=False,whole_production_source_and_paired_native_bound=True,
        original_math_cases_unchanged=26,original_math_cases_public_F32_compatible=25,
        public_F64_scalar_step_qualified=not differences,original_mathematical_F64_case_publicly_observed=True,
        public_F64_parameter_and_moment_state_qualified=not differences,
        scalar_step_dtype_independent_of_parameter_dtype=True,qualified_parameter_ranks=[0,1,2],
        parameter_dtypes=[0,4],original_F64_parameter_variants=31,mixed_dtype_cases=1,
        original_public_regression=dict(cases=31,cycles=154,snapshots=1740,f32_words=5488,f64_words=16,
            difference_count=len(regression_differences),differences=regression_differences),
        default_dtype_scope='Only RMSprop lazy scalar step consumes the ambient F32/F64 setting.',
        complete_torch_set_default_dtype_coverage=False,whole_PyTorch_rewrite_complete=False)
    save(a.output/'report.json',report)
    print(json.dumps({k:report[k] for k in ('status','cases','cycles','snapshots','metadata_fields','f32_words','f64_words','frames','difference_count')}),flush=True)
    return int(bool(differences))

if __name__=='__main__':raise SystemExit(main())
