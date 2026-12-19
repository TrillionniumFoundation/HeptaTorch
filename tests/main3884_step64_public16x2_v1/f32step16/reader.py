#!/usr/bin/env python3
"""Read complete saved public traffic and fixed-reference data; execute neither backend."""
import sys
AUDIT=dict(process_attempts=0,Torch_import_attempts=0)
def audit(event,args):
    if event=="import" and args and str(args[0]).split(".")[0]=="torch":
        AUDIT["Torch_import_attempts"]+=1;raise RuntimeError("pure reader cannot import Torch")
    if event in ("subprocess.Popen","os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp") or event.startswith(("os.exec","os.spawn")):
        AUDIT["process_attempts"]+=1;raise RuntimeError("pure reader cannot launch a process")
sys.addaudithook(audit)
import argparse,collections,hashlib,json,math,stat,struct
from pathlib import Path
FIELDS=("dtype","element_size","shape","strides","numel","storage_bytes","storage_offset","version","requires_grad","is_leaf","retains_grad","logical_hex")
FULL=FIELDS+("is_view","storage_hex")
STATES=("step","exp_avg","exp_avg_sq","max_exp_avg_sq")
OPTIONS=("lr","beta1","beta2","eps","weight_decay","amsgrad","maximize")
BAD=("timed_out","error","execution_error","resource_violation","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def wire_words(values):
    return struct.pack("<"+"Q"*len(values),*values)


def command_words(command):
    need(1<=len(command)<=8,"one complete declared public command")
    return tuple(command)+(0,)*(8-len(command))


def decode_saved_frames(requests,responses,ledger,pid):
    """Decode both complete saved streams; retain the bytes of every command."""
    at=bt=0;decoded=[]
    for index,record in enumerate(ledger):
        request_start,response_start=at,bt
        need(at+16<=len(requests) and bt+16<=len(responses),"complete saved outer envelopes")
        request_magic,request_size=struct.unpack_from("<8sQ",requests,at)
        response_magic,response_size=struct.unpack_from("<8sQ",responses,bt)
        at+=16;bt+=16
        need(request_magic==b"HTOWNR01" and response_magic==b"HTOWNS01" and
             32<=request_size<=1<<20 and 32<=response_size<=1<<20,"normal saved outer envelopes")
        body=requests[at:at+request_size];reply=responses[bt:bt+response_size]
        at+=request_size;bt+=response_size
        need(len(body)==request_size and len(reply)==response_size,"every saved frame byte present")
        magic,count,total,flags=struct.unpack_from("<8s3Q",body)
        magic2,version,response_count,status=struct.unpack_from("<8s3Q",reply)
        wide=struct.unpack_from("<Q",body,32)[0] in (71,72,79) if len(body)>=40 else False
        need((magic,flags)==((b"HTOPT067",1) if wide else (b"HTORCH03",0)) and (not wide or count==1) and total==len(body) and 0<count and
             32+64*count<=len(body) and magic2==b"HTORSP03" and version==3 and
             response_count==count and status==0,"complete successful saved public frame")
        commands=[struct.unpack_from("<8Q",body,32+64*i) for i in range(count)]
        values=[];pos=32
        for command in commands:
            need(pos+32<=len(reply),"complete saved response record")
            opcode,error,value,size=struct.unpack_from("<4Q",reply,pos);pos+=32
            payload=reply[pos:pos+size];pos+=size
            need(opcode==command[0] and error==0 and len(payload)==size,"matching successful whole response")
            values.append((value,payload))
        need(pos==len(reply),"every response record byte consumed")
        need(record["frame"]==index+1 and record["pid"]==pid and
             record["opcodes"]==[c[0] for c in commands] and
             record["request"]==pin(requests[request_start:at]) and
             record["response"]==pin(responses[response_start:bt]),"exact saved frame ledger")
        decoded.append(dict(commands=commands,responses=values,body=body))
    need(at==len(requests) and bt==len(responses),"both complete saved streams at EOF")
    return decoded


def literal_description(description):
    dtype=description['dtype'];shape=description['shape'];values=description['values']
    need(dtype in (0,4) and len(shape)<=4 and all(type(n) is int and n>=0 for n in shape),
         'declared finite dense CPU F32/F64 literal shape')
    need(len(values)==math.prod(shape) and all(math.isfinite(x) for x in values),'complete finite literal values')
    raw=struct.pack('<'+('f' if dtype==0 else 'd')*len(values),*values)
    return dict(dtype=dtype,shape=shape,requires=int(description.get('requires',False)),raw_hex=raw.hex())


def literal_factory_frame(frame,description):
    """Read the exact factory words and every literal byte from the saved request."""
    raw=bytes.fromhex(description['raw_hex']);shape=description['shape']
    dtype=description['dtype'];requires=description['requires'];width=4 if dtype==0 else 8
    need(dtype in (0,4) and len(shape)<=4 and all(type(n) is int and n>=0 for n in shape) and
         requires in (0,1) and len(raw)==math.prod(shape)*width,'complete finite floating literal profile')
    need(all(math.isfinite(x) for x in struct.unpack('<'+('f' if dtype==0 else 'd')*math.prod(shape),raw)),
         'every saved floating literal finite')
    need(frame['commands']==[command_words((97,dtype,96))] and len(frame['body'])==160+len(raw),
         'actual literal factory command and complete body')
    actual=struct.unpack_from('<8Q',frame['body'],96)
    expected=tuple([len(shape),requires,*shape,*([0]*(4-len(shape))),160,len(raw)])
    need(actual==expected and frame['body'][actual[6]:actual[6]+actual[7]]==raw,
         'exact saved literal dtype, shape, requires_grad, offsets, extent and bytes')
    value,payload=frame['responses'][0]
    need(value>0 and not payload,'actual literal Tensor publication')
    return value


def scalar_option_words(options):
    return tuple(struct.unpack('<Q',struct.pack('<d',options[k]))[0] for k in OPTIONS[:5])+(int(options['amsgrad']),int(options['maximize']),0)


def group_payload(group,parameters):
    mask=0;words=[0]*8
    need(set(group['overrides']).issubset(OPTIONS),'only declared optimizer options')
    for key,value in group['overrides'].items():
        i=OPTIONS.index(key);mask|=1<<i
        words[i]=struct.unpack('<Q',struct.pack('<d',value))[0] if i<5 else int(value)
    return [len(group['params']),mask,*words,*[parameters[i] for i in group['params']]]


def optimizer_create_frame(frame,options,groups,parameters,algorithm):
    need(algorithm in (1,2),'declared original Adam or AdamW algorithm')
    payload=[len(groups)]
    for group in groups:payload.extend(group_payload(group,parameters))
    need(frame['commands']==[command_words((71,algorithm,96,160))] and len(frame['body'])==160+8*len(payload),
         'complete actual Adam-family creation packet')
    need(frame['body'][96:160]==wire_words(scalar_option_words(options)) and frame['body'][160:]==wire_words(payload),
         'every actual binary64 default, override mask, group member and reserved word')
    value,reply=frame['responses'][0];total=sum(len(g['params']) for g in groups)
    need(value>0 and reply==wire_words([len(groups),total,total,0]),'complete actual Adam-family creation response')
    return value


def group_inventory_response(response,index,options,members):
    value,payload=response
    need(value==len(members) and len(payload)==80+16*len(members),'one complete actual parameter-group record')
    words=struct.unpack('<'+'Q'*(len(payload)//8),payload)
    need(words[:2]==(index,len(members)) and words[2:10]==scalar_option_words(options),
         'all actual group scalar and reserved words')
    for i,parameter in enumerate(members):
        need(words[10+2*i]>0 and words[11+2*i]==parameter,'actual group member generation and public handle')
    return words


def state_inventory_response(response,mask):
    value,payload=response
    need(mask in (0,14,30) and len(payload)==(80 if mask==30 else 64),
         'complete actual lazy, ordinary or AMSGrad state slots at their original widths')
    words=struct.unpack('<'+'Q'*(len(payload)//8),payload)
    if len(words)==8:words=words+(0,0)
    need(words[0]>0 and words[1]==mask and value==int(bool(mask)),'actual state mask and parameter entry generation')
    for field in range(1,5):
        generation,publication=words[2*field:2*field+2]
        if mask&(1<<field):need(generation>0,'positive active state incarnation')
        else:need(generation==publication==0,'both independently absent state fields are zero')
    return words


def tensor_frames(metadata,data,token,identities):
    """Recover the twelve exposed fields for this exact published Tensor."""
    need(metadata["commands"]==[command_words((13,token)),command_words((96,token,0)),command_words((94,token))] and
         len(metadata["body"])==224,"exact same-handle public Tensor metadata request")
    values=metadata["responses"]
    need(len(values)==3 and len(values[0][1])==128 and len(values[1][1])==32 and not values[2][1],
         "complete public Tensor metadata response")
    words=struct.unpack("<16Q",values[0][1]);dtype,width,generation,leaf=struct.unpack("<4Q",values[1][1])
    rank,numel,requires=words[:3];shape=list(words[3:3+rank]);strides=list(words[7:7+rank])
    storage,version_id,version,offset,storage_bytes=words[11:];retains=values[2][0]
    need(rank<=4 and (dtype,width) in ((0,4),(4,8)) and generation>0 and requires in (0,1) and
         leaf in (0,1) and retains in (0,1) and math.prod(shape)==numel and offset%width==0,
         "all actual public Tensor field domains")
    identity=(storage,version_id,generation)
    need(token not in identities or identities[token]==identity,"stable actual Tensor storage/version/incarnation identity")
    identities[token]=identity
    need(data["commands"]==[command_words((98,token,0,numel))] and len(data["body"])==96,
         "exact next complete logical read for the same Tensor")
    count,payload=data["responses"][0]
    need(count==numel and len(payload)==width*numel,"all actual logical Tensor bytes")
    if dtype!=2:
        need(all(math.isfinite(x) for x in struct.unpack("<"+("f" if dtype==0 else "d")*numel,payload)),
             "all saved floating Tensor values finite")
    return dict(dtype=dtype,element_size=width,shape=shape,strides=strides,numel=numel,storage_bytes=storage_bytes,
                storage_offset=offset//width,version=version,requires_grad=bool(requires),is_leaf=bool(leaf),
                retains_grad=bool(retains),logical_hex=payload.hex())


def plan_census(spec):
    """Count public operations and lazy state from the frozen plan, without optimizer arithmetic."""
    count=collections.Counter();parameters=len(spec['parameters']);groups=list(spec['initial_groups'])
    members={i for g in groups for i in g['params']};ready=set();gradients=[False]*parameters
    literal_gradients=0;snapshots=0;default=spec.get('default_scalar_dtype',0);trace=[0,default]
    count.update({53:2,60081:2,71:1,97:parameters})
    if default:count[60080]+=1
    def slots(index):
        matches=[g for g in groups if index in g['params']]
        need(len(matches)==1,'one complete registered parameter group')
        options=dict(spec['defaults'],**matches[0]['overrides'])
        return 4 if options['amsgrad'] else 3
    def inventory():
        count[74]+=len(groups);count[75]+=sum(len(g['params']) for g in groups)
    def phase():
        nonlocal snapshots
        count[91]+=parameters;count[76]+=2*len(members);count[77]+=sum(slots(i) for i in members)
        snapshots+=parameters+sum(slots(i) for i in ready)+sum(gradients)
    inventory();phase()
    for cycle in spec['cycles']:
        if 'default_scalar_dtype' in cycle:default=cycle['default_scalar_dtype'];count[60080]+=1
        trace.extend([default,default]);count[60081]+=2
        for group in cycle.get('add_groups',[]):
            groups.append(group);members.update(group['params']);count[79]+=1
        action=cycle['action']
        if action in ('none','zero'):
            count[73]+=1
            if action=='none':
                for i in members:gradients[i]=False
        elif action=='set':
            need(len(cycle['gradients'])==parameters,'complete declared gradient assignments')
            gradients=[g is not None for g in cycle['gradients']]
            fresh=sum(gradients);literal_gradients+=fresh;count[97]+=fresh;count[92]+=parameters
        else:need(action=='reuse','declared normal reuse action')
        for fill in cycle.get('public_step_fills',[]):
            need(set(fill)=={'parameter','value'} and type(fill['parameter']) is int and type(fill['value']) is int,
                 'declared complete public fill input')
            need(fill['parameter'] in ready and 0<=fill['value']<=2**32 and
                 spec['expected_state_creation_dtypes'][fill['parameter']]==0,
                 'public fill follows actual lazy initialization of F32 state')
            snapshots+=2;count[77]+=2;count[204]+=1
        phase();inventory();count[72]+=1
        ready.update(i for i in members if gradients[i]);phase()
    states=sum(slots(i) for i in ready);snapshots+=literal_gradients+states
    count[73]+=1;count[78]+=1;count[60081]+=1;trace.append(default)
    count[41]=parameters+literal_gradients+states
    for opcode in (13,96,94,98):count[opcode]=snapshots
    count=collections.Counter({k:v for k,v in count.items() if v})
    frames=sum(count.values())-2*snapshots
    need(snapshots==spec['expected_snapshot_count'] and literal_gradients==spec['expected_held_gradients'] and
         states==spec['expected_held_states'],'independent complete plan observation census')
    return dict(opcodes=dict(count),frames=frames,snapshots=snapshots,literal_factories=count[97],
                held_gradients=literal_gradients,held_states=states,default_dtype_trace=trace)


class SavedAdamDefaultReader:
    """Consume the complete normal public trace; no runtime or reference is executed."""
    def __init__(self,frames,row,spec):
        self.frames=frames;self.row=row;self.spec=spec;self.at=0;self.snapshots=0
        self.identities={};self.owned=[];self.held_gradients=[];self.held_states={};self.state_generations={}
        self.entry_generations={};self.group_generations={};self.gradients=[0]*len(spec['parameters'])
        self.parameters=[];self.groups=[];self.ready=set();self.step_dtypes={};self.steps={};self.current_default=0
        self.default_trace=[];self.opcodes=collections.Counter();self.factories=[];self.literal_descriptions={};self.literal_snapshots=set()

    def take(self,commands,payload=False):
        need(self.at<len(self.frames),'every declared public operation has a saved frame')
        frame=self.frames[self.at];self.at+=1
        need(frame['commands']==[command_words(c) for c in commands],'exact next declared public command and handle')
        if not payload:need(len(frame['body'])==32+64*len(commands),'no undeclared request payload')
        self.opcodes.update(c[0] for c in commands)
        return frame

    def one(self,command,value=None,empty=True):
        result=self.take([command])['responses'][0]
        if value is not None:need(result[0]==value,'actual response value for opcode '+str(command[0]))
        if empty:need(not result[1],'empty ordinary response payload for opcode '+str(command[0]))
        return result

    def keep(self,token):
        need(type(token) is int and token>0,'positive actual public Tensor handle')
        if token not in self.owned:self.owned.append(token)
        return token

    def drop(self,token):
        need(token in self.owned,'one normal release for every retained public Tensor')
        self.one((41,token));self.owned.remove(token)

    def factory(self,description):
        literal=literal_description(description)
        frame=self.take([(97,literal['dtype'],96)],payload=True)
        token=literal_factory_frame(frame,literal)
        need(token not in self.owned,'new literal publication distinct from all held Tensors')
        self.factories.append(token);self.literal_descriptions[token]=literal
        return self.keep(token)

    def snapshot(self,token,expected):
        need(token in self.owned and isinstance(expected,dict) and set(expected)==set(FIELDS),
             'complete reported snapshot of a held Tensor')
        metadata=self.take([(13,token),(96,token,0),(94,token)])
        need(len(metadata['responses'][0][1])==128,'complete metadata before logical extent')
        numel=struct.unpack('<16Q',metadata['responses'][0][1])[1]
        data=self.take([(98,token,0,numel)])
        actual=tensor_frames(metadata,data,token,self.identities)
        need(actual==expected,'every reported Tensor field reconstructed for its actual handle')
        if token in self.literal_descriptions and token not in self.literal_snapshots:
            literal=self.literal_descriptions[token]
            need(actual['dtype']==literal['dtype'] and actual['shape']==literal['shape'] and
                 actual['requires_grad']==bool(literal['requires']) and actual['logical_hex']==literal['raw_hex'],
                 'first actual factory snapshot preserves every literal input byte exactly')
            self.literal_snapshots.add(token)
        self.snapshots+=1
        return actual

    def default_dtype(self,expected):
        value,payload=self.one((60081,),value=expected)
        need(value in (0,4),'actual public scalar dtype domain')
        self.default_trace.append(value);return value

    def set_default(self,dtype):
        need(dtype in (0,4),'declared scalar dtype update');self.one((60080,dtype),value=1)

    def members(self):
        return {p:(gi,pi) for gi,g in enumerate(self.groups) for pi,p in enumerate(g['params'])}

    def gradient(self,index):
        token=self.one((91,self.parameters[index]))[0]
        need(token==self.gradients[index],'actual gradient identity follows the exact None, zero, set or reuse transition')
        if token:
            self.keep(token)
            if token not in self.held_gradients:self.held_gradients.append(token)
        return token

    def inventory(self,expected):
        need(len(expected)==len(self.groups),'complete reported group population')
        for gi,(group,row) in enumerate(zip(self.groups,expected,strict=True)):
            options=dict(self.spec['defaults'],**group['overrides']);members=[self.parameters[i] for i in group['params']]
            words=group_inventory_response(self.one((74,self.optimizer,gi),empty=False),gi,options,members)
            for pi,token in enumerate(members):
                key=(gi,pi);generation=words[10+2*pi]
                if key in self.group_generations:need(self.group_generations[key]==generation,'stable actual group member incarnation')
                else:self.group_generations[key]=generation
                self.one((75,self.optimizer,gi,pi),value=token)
            need(row==dict(params=list(group['params']),option_words=[f'{x:016x}' for x in words[2:10]]),
                 'reported complete group inventory derived from the actual response')

    def phase(self,expected):
        need(len(expected)==len(self.parameters),'complete parameter population in every phase')
        membership=self.members()
        for index,(parameter,row) in enumerate(zip(self.parameters,expected,strict=True)):
            need(set(row)=={'parameter','gradient','state_mask','state'},'complete declared normal phase fields')
            gradient=self.gradient(index);tokens=[]
            group=self.groups[membership[index][0]] if index in membership else None
            amsgrad=bool(dict(self.spec['defaults'],**group['overrides'])['amsgrad']) if group is not None else False
            mask=(30 if amsgrad else 14) if index in self.ready else 0
            names=STATES[:(4 if amsgrad else 3)]
            need(row['state_mask']==mask and set(row['state'])==(set(names) if mask else set()),
                 'exact complete lazy ordinary or AMSGrad state mask and population')
            if index in membership:
                gi,pi=membership[index];words=state_inventory_response(self.one((76,self.optimizer,gi,pi),empty=False),mask)
                if index in self.entry_generations:need(words[0]==self.entry_generations[index],'stable optimizer parameter-entry incarnation')
                else:self.entry_generations[index]=words[0]
                for field,name in enumerate(STATES,1):
                    if field==4 and not amsgrad:continue
                    token=self.one((77,self.optimizer,gi,pi,field))[0]
                    need(bool(token)==bool(mask),'actual optional state publication follows lazy initialization')
                    if not mask:continue
                    key=f'{index}:{name}';generation,publication=words[2*field:2*field+2]
                    need(publication in (0,token),'inventory and publication name the same actual state Tensor')
                    if key in self.held_states:
                        need(self.held_states[key]==token and self.state_generations[key]==generation,'stable state handle and incarnation')
                    else:
                        need(token not in self.owned,'new state Tensor publication distinct from all retained Tensors')
                        self.held_states[key]=token;self.state_generations[key]=generation
                    self.keep(token);tokens.append(token)
                    snapshot=self.snapshot(token,row['state'][name])
                    if name=='step':
                        need(snapshot['dtype']==self.step_dtypes[index] and snapshot['shape']==[] and snapshot['numel']==1,
                             'actual scalar-step dtype selected when created and retained thereafter')
                        value=struct.unpack('<f' if snapshot['dtype']==0 else '<d',bytes.fromhex(snapshot['logical_hex']))[0]
                        need(value==self.steps[index],'one rounded scalar-step addition for each defined registered gradient')
                    else:need(snapshot['dtype']==self.spec['parameters'][index]['dtype'],'moment dtype follows parameter independently of scalar step')
                after=state_inventory_response(self.one((76,self.optimizer,gi,pi),empty=False),mask)
                need(after[:2]==words[:2],'state reads preserve actual mask and parameter-entry incarnation')
                for field,name in enumerate(STATES,1):
                    pair=(words[2*field],self.held_states[f'{index}:{name}']) if mask&(1<<field) else (0,0)
                    need(after[2*field:2*field+2]==pair,'all four actual state generation/publication pairs')
            else:need(mask==0,'unregistered parameters have no optimizer state')
            p=self.snapshot(parameter,row['parameter'])
            g=self.snapshot(gradient,row['gradient']) if gradient else None
            if not gradient:need(row['gradient'] is None,'actual absent gradient has no reported Tensor')
            need(p['dtype']==self.spec['parameters'][index]['dtype'] and (g is None or g['dtype']==p['dtype']),
                 'actual parameter and gradient have the declared floating dtype')
            storages=[self.identities[parameter][0]]+[self.identities[token][0] for token in tokens]
            need(len(storages)==len(set(storages)) and len(tokens)==len(set(tokens)) and parameter not in tokens,
                 'independent actual parameter, step and sum storage identities')

    def run(self):
        row,spec=self.row,self.spec;census=plan_census(spec)
        need(row['error'] is None and not row.get('cleanup_errors') and not row.get('finish_error'),
             'normal complete observation without cleanup errors')
        self.one((53,),value=1);self.default_dtype(0)
        target=spec.get('default_scalar_dtype',0)
        if target:self.set_default(target)
        self.current_default=self.default_dtype(target)
        for description in spec['parameters']:self.parameters.append(self.factory(description))
        self.groups.extend(spec['initial_groups'])
        need(spec['algorithm'] in (1,2) and spec['optimizer']=={1:'Adam',2:'AdamW'}[spec['algorithm']],'same declared actual Adam family')
        creation=self.take([(71,spec['algorithm'],96,160)],payload=True)
        self.optimizer=optimizer_create_frame(creation,spec['defaults'],self.groups,self.parameters,spec['algorithm'])
        need(not self.ready and not self.step_dtypes and not self.steps,'no optimizer state created by construction or queries')
        need(set(row['initial'])=={'groups','parameters'},'complete initial group and parameter observation')
        self.inventory(row['initial']['groups']);self.phase(row['initial']['parameters'])
        need(len(row['cycles'])==len(spec['cycles'])==8,'all eight complete saved normal cycles')
        for index,(wanted,event) in enumerate(zip(spec['cycles'],row['cycles'],strict=True)):
            need(set(event)=={'index','action','groups','before','after','state_fills'} and event['index']==index and event['action']==wanted['action'],
                 'exact next declared cycle and all observed fields')
            if 'default_scalar_dtype' in wanted:
                self.set_default(wanted['default_scalar_dtype']);self.current_default=wanted['default_scalar_dtype']
            self.default_dtype(self.current_default)
            for group in wanted.get('add_groups',[]):
                payload=group_payload(group,self.parameters);frame=self.take([(79,self.optimizer,96)],payload=True)
                need(len(frame['body'])==96+8*len(payload) and frame['body'][96:]==wire_words(payload),'complete actual add_group words')
                self.groups.append(group);total=sum(len(g['params']) for g in self.groups)
                value,reply=frame['responses'][0]
                need(value>0 and reply==wire_words([len(self.groups),total,total,0]),'complete normal add_group response')
            action=wanted['action']
            if action in ('none','zero'):
                self.one((73,self.optimizer,int(action=='none')))
                if action=='none':
                    for i in self.members():self.gradients[i]=0
            elif action=='set':
                need(len(wanted['gradients'])==len(self.parameters),'complete normal gradient assignment population')
                for i,(parameter,values,description) in enumerate(zip(self.parameters,wanted['gradients'],spec['parameters'],strict=True)):
                    token=0 if values is None else self.factory(dict(dtype=description['dtype'],shape=description['shape'],values=values,requires=False))
                    need(self.one((92,parameter,token))[0]!=0,'normal public gradient assignment success');self.gradients[i]=token
            else:need(action=='reuse','declared normal reuse action')
            fills=wanted.get('public_step_fills',[])
            need(isinstance(event['state_fills'],list) and len(event['state_fills'])==len(fills),
                 'every declared public fill has exactly one complete event')
            for fill,record in zip(fills,event['state_fills'],strict=True):
                need(set(fill)=={'parameter','value'} and type(fill['parameter']) is int and type(fill['value']) is int,
                     'complete integer public fill declaration')
                position=fill['parameter'];value=fill['value'];key=f'{position}:step'
                need(set(record)=={'parameter','value','before','after'} and type(record['parameter']) is int and
                     type(record['value']) is int and record['parameter']==position and record['value']==value,
                     'reported fill target and value equal the exact frozen declaration')
                need(position in self.ready and key in self.held_states and self.step_dtypes[position]==0 and
                     0<=value<=2**32 and struct.unpack('<f',struct.pack('<f',float(value)))[0]==value,'existing held F32 step and exact public fill value')
                token=self.held_states[key];gi,pi=self.members()[position]
                self.one((77,self.optimizer,gi,pi,1),value=token)
                before=self.snapshot(token,record['before'])
                need(before['dtype']==0 and before['shape']==[] and before['numel']==1 and
                     struct.unpack('<f',bytes.fromhex(before['logical_hex']))[0]==self.steps[position],
                     'actual old public step value follows previous updates and fills')
                scalar=struct.pack('<f',float(value));word=struct.unpack('<Q',struct.pack('<d',float(value)))[0]
                need(self.one((204,1,2,token,4,word,1,0))[0]>0,'actual successful exact public fill command')
                after=self.snapshot(token,record['after'])
                self.one((77,self.optimizer,gi,pi,1),value=token)
                need(after['version']==before['version']+1 and after['logical_hex']==scalar.hex() and
                     {k:v for k,v in after.items() if k not in ('version','logical_hex')}==
                     {k:v for k,v in before.items() if k not in ('version','logical_hex')},
                     'saved fill has one version increment and preserves all other public fields')
                self.steps[position]=value
            self.phase(event['before']);self.inventory(event['groups'])
            need(self.one((72,self.optimizer))[0]!=0,'normal public Adam-family step response')
            for i in self.members():
                if not self.gradients[i]:continue
                if i not in self.ready:self.ready.add(i);self.step_dtypes[i]=self.current_default;self.steps[i]=0
                fmt='<f' if self.step_dtypes[i]==0 else '<d'
                self.steps[i]=struct.unpack(fmt,struct.pack(fmt,float(self.steps[i])+1.0))[0]
            self.phase(event['after']);self.default_dtype(self.current_default)
            if action=='none':need(event['before']==event['after'],'None preserves every observed parameter, gradient and state field')
        need(len(self.held_gradients)==len(row['held_gradients'])==spec['expected_held_gradients'],'every distinct actual gradient handle retained')
        for token,snapshot in zip(self.held_gradients,row['held_gradients'],strict=True):self.snapshot(token,snapshot)
        self.one((73,self.optimizer,1));need(self.one((78,self.optimizer))[0]!=0,'normal optimizer close response')
        self.default_dtype(self.current_default)
        held=row['held_states_after_optimizer_release']
        need(set(held)==set(self.held_states) and len(held)==spec['expected_held_states'],'all actual held state Tensors after normal close')
        for key,token in self.held_states.items():self.snapshot(token,held[key])
        for token in list(reversed(self.owned)):self.drop(token)
        self.one((53,),value=1)
        need(not self.owned and self.at==len(self.frames)==row['frames']==census['frames'] and
             self.snapshots==row['snapshots']==census['snapshots'],'every saved frame and snapshot consumed; all normal releases complete')
        need(len(self.literal_snapshots)==len(self.factories)==census['literal_factories'],'every literal factory has an exact first saved snapshot')
        need(self.default_trace==row['default_dtype_trace']==census['default_dtype_trace'],'all actual default dtype responses and transitions')
        need(dict(self.opcodes)==census['opcodes'],'independently derived full command and frame census')
        return dict(frames=self.at,snapshots=self.snapshots,literal_factories=len(self.factories),
                    group_inventories=self.opcodes[74],state_inventories=self.opcodes[76],state_publications=self.opcodes[77],
                    gradient_queries=self.opcodes[91],dtype_queries=self.opcodes[60081],dtype_updates=self.opcodes[60080],
                    held_gradient_identities=len(self.held_gradients),held_state_identities=len(self.held_states),
                    complete_opcode_census={str(k):v for k,v in sorted(self.opcodes.items())},
                    all_commands_consumed=True,every_snapshot_bound_to_actual_handle=True,
                    complete_literal_requests_exact=True,all_native_observer_assertions_replayed=True)


def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for name in ('source','native','reference','output'):ap.add_argument('--'+name,type=Path,required=True)
    ap.add_argument('--manifest-sha256',required=True);a=ap.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated complete pure reader')
    inputs={}
    def get(path,want=None):
        p=Path(path);before=p.lstat()
        need(stat.S_ISREG(before.st_mode) and before.st_nlink==1 and not p.is_symlink(),'ordinary complete input')
        raw=p.read_bytes();after=p.lstat()
        need(len(raw)==before.st_size and all(getattr(before,k)==getattr(after,k) for k in
             ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable full input')
        value=pin(raw)
        if want is not None:
            need(value=={k:want[k] for k in ('bytes','sha256')},'complete expected input '+str(p))
            if 'mode' in want:need(stat.S_IMODE(before.st_mode)==want['mode'],'complete expected input mode '+str(p))
        key=str(p);need(key not in inputs or inputs[key]==value,'one complete input identity');inputs[key]=value
        return raw
    def obj(path,want=None):return json.loads(get(path,want))
    def process_predicates(t,timeout=None):
        need(t['started'] and t['exit_code']==0 and t['stdout_EOF'] and t['stderr_EOF'] and t['stderr_bytes']==0 and
             not any(t.get(k) for k in BAD),'all original complete process terminal predicates')
        if timeout is not None:need(t['timeout_seconds']==timeout,'unchanged original process timeout')
    def terminal(t,directory,timeout):
        process_predicates(t,timeout)
        for stream in ('stdout','stderr'):
            get(directory/('runner.'+stream),dict(bytes=t[stream+'_bytes'],sha256=t[stream+'_sha256']))
    def ledger(rows):
        for path,want in rows.items():get(path,want)
    resource_limits=dict(schema='heptatorch.f32-triple3410.paired-resource.v1',startup_disk_bytes=8589934592,
        disk_reserve_bytes=2147483648,startup_memory_bytes=3221225472,memory_reserve_bytes=2147483648,
        group_output_cap_bytes=4294967296,stop_before_group_bytes=3758096384,sample_interval_seconds=2,timeout_seconds=3600)
    native_limits=dict(blocks=2560,blocks_per_function=256,functions=256,image_bytes=16777216,instructions=8192,
        link_bytes=33554432,object_bytes=1048576,objects=64,parameters=16,results=3,source_bytes=1048576,
        stack_bytes=8388608,stack_path_bytes=8384512,stack_reserve_bytes=4096)
    def resources(value):
        need(value['profile']==resource_limits and value['sample_count']>0 and value['final_resource_violation'] is None and
             value['actual_process_resource_violation'] is None,'all actual original resource observations')
        inverse=value['complete_original_process_inverse']
        need(inverse['complete_original_file_inverse'] and inverse['original_PID_incarnation_pidfd_cleanup_and_two_stream_EOF_logic_unchanged'] and
             inverse['original_bytes']==9586 and inverse['original_sha256']=='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523',
             'whole unchanged original supervisor inverse')
    manifest_raw=get(a.source/'source-manifest.json')
    need(pin(manifest_raw)['sha256']==a.manifest_sha256,'whole frozen application source manifest')
    manifest=json.loads(manifest_raw)
    need(set(manifest['files'])=={str(p.relative_to(a.source)) for p in a.source.rglob('*') if p.is_file()}-{'source-manifest.json'},
         'complete source population without omitted or added files')
    for rel,want in manifest['files'].items():get(a.source/rel,want)
    plan_raw=get(a.source/'cases.json',dict(bytes=50386,sha256='051cacbda7b3fed498be909665f8ca79a0f060b8e2836c9e4e5757fabbd1515c'))
    plan=json.loads(plan_raw)
    need(plan['expected_case_count']==16 and plan['expected_cycle_count']==128 and plan['expected_snapshot_count']==3104 and
         set(plan['original_tensor_fields'])==set(FULL) and tuple(plan['public_tensor_fields'])==FIELDS,
         'all frozen cases, cycles and original/public field populations')
    policy=plan['comparison']
    need(policy==dict(policy='exact_complete_finite_words_and_all_public_metadata',f32_tolerance=0,f64_tolerance=0,signed_zero_exact=True),
         'unchanged zero-tolerance finite-word policy including signed zero')
    need(get(a.source/'reference/cases.json')==plan_raw and get(a.source/'native/cases.json')==plan_raw,
         'identical independently frozen reference and native plans')
    Nouter=obj(a.native/'report.json');Nraw=get(a.native/'native/report.json',Nouter['native_report']);N=json.loads(Nraw)
    need(Nouter['status']=='PASS_RESOURCE_OBSERVED_PUBLIC_NATIVE_ONLY' and Nouter['original_resource_limits_unchanged'] and
         Nouter['whole_original_supervisor_preserved'],'actual original native resource gate')
    terminal(Nouter['process'],a.native/'control',1200)
    need(obj(a.native/'control/terminal.json')==Nouter['process'],'same complete native controller terminal')
    native_resources=obj(a.native/'control/resource-report.json',Nouter['resource_report']);resources(native_resources)
    need(N['status']=='PASS_ALL_PUBLIC_NATIVE_OBSERVATIONS' and N['cases']==16 and N['cycles']==128 and N['snapshots']==3104 and
         not N['failed_cases'] and N['only_public_protocol_used'] and not N['process_memory_accessed'] and
         N['HIA_native_executed'] and not N['Torch_executed'] and not N['host_expected_numeric_values_computed'],
         'all actual complete normal native observations')
    need(N['cases_file']==pin(plan_raw) and Nouter['source']==N['source']==manifest['source'] and
         Nouter['native']==N['native']==manifest['native'] and
         Nouter['native_manifest']==manifest['files']['native/native-source-manifest.json'],
         'same exact frozen plan, producer and actual runtime image')
    need(N['paired_build_report']==manifest['paired_build_report'] and N['resource_build_report']==manifest['resource_build_report'],
         'same independently completed paired build and resource reports')
    ledger(N['inputs']);ledger(Nouter['inputs'])
    paired_paths=[Path(path) for path,want in N['inputs'].items() if want==N['paired_build_report'] and path.endswith('/build/report.json')]
    need(len(paired_paths)==1,'one exact paired production admission')
    build_root=paired_paths[0].parent.parent
    build_outer=obj(build_root/'report.json',N['resource_build_report'])
    paired=obj(build_root/'build/report.json',N['paired_build_report'])
    need(build_outer['status']=='PASS_RESOURCE_OBSERVED_PAIRED_PUBLIC_RUNTIME_BUILD_ONLY' and build_outer['source']==N['source'] and
         build_outer['native']==N['native'] and build_outer['functions']==3708 and build_outer['units']==32 and
         build_outer['whole_3708_runtime_built'] and build_outer['all_inputs_unchanged'] and
         build_outer['all_original_resource_limits_preserved'] and build_outer['whole_original_resource_implementation_unchanged'] and
         build_outer['whole_original_supervisor_unchanged'],'actual complete production source/resource binding')
    terminal(build_outer['process'],build_root/'control',3600)
    need(obj(build_root/'control/terminal.json')==build_outer['process'],'same complete build controller terminal')
    build_resources=obj(build_root/'control/resource-report.json',build_outer['resource_report']);resources(build_resources)
    need(paired['status']=='PASS_PAIRED_COMPLETE_PUBLIC_RUNTIME_BUILD_ONLY' and paired['source']==N['source'] and paired['native']==N['native'] and
         paired['functions']==3708 and paired['units']==32 and paired['complete_products_identical'] and paired['inputs_unchanged'] and
         paired['native_limits_unchanged'] and paired['whole_3708_runtime_built'],'all exact complete paired production predicates')
    ledger(paired['inputs'])
    import importlib.util
    config=obj(a.source/'binding.json')
    need(config==obj(a.source/'native/production-binding.json') and config['source']==N['source'] and
         config['native']==N['native'] and config['native_binding_pending'] is False,
         'same complete actual common-core binding in both producer and reader')
    spec=importlib.util.spec_from_file_location('adam3695_saved_production_source_checks',a.source/'native/build_admission.py')
    A=importlib.util.module_from_spec(spec);spec.loader.exec_module(A)
    admission=obj(a.native/'native/production-admission.json',N['production_admission'])
    need(N['complete_new_production_admission'] and admission['status']=='PASS_COMPLETE_COMBINED_PRODUCTION_AND_ACTUAL_SOURCE_REPRODUCTION' and
         admission['source']==N['source'] and admission['native']==N['native'] and admission['functions']==3708 and
         admission['units']==32 and admission['paired_products']==103 and admission['compiler_link_processes']==66 and
         admission['production_source_files']==15 and admission['all_seventeen_complete_parent_source_inverses'] and
         admission['all_original_source_controls_retained'] and admission['whole_production_composer_reexecuted'] and
         admission['whole_aggregate_byte_equal'] and admission['original_native_limits_preserved'] and
         admission['original_resource_limits_preserved'] and admission['complete_product_bytes_and_modes_identical'] and
         admission['all_complete_inputs_unchanged'] and admission['all12_component_inputs_reread'] and
         admission['all353_original_source_inputs_reread'] and admission['all364_original_native_package_inputs_reread'] and
         admission['complete_original3675_source_gate_retained'] and admission['original_pow_math_unchanged'] and
         admission['original_two_F32_parameter_tail_orders_unchanged'] and admission['original16_F32_matrix_and_observer_math_unchanged'] and
         admission['complete_new_focused68_inputs_reread'] and admission['exactly_eight_integration_bodies_changed'] and
         admission['eight_F64_helpers_added'] and
         admission['initial_hyperparameter_scope']=='exact dyadic F32 option carriers widened to F64; original powuf bias domain retained' and
         not admission['full_precision_hyperparameters_qualified'] and not admission['nonexact_bias_domains_qualified'] and
         admission['complete_build_source_inverse_count']==18 and admission['external_call_sites']==32492 and
         not admission['native_executed_here'] and not admission['Torch_executed_here'] and
         not admission['compiler_or_linker_executed_here'] and not admission['numerical_qualification_granted'],
         'complete actual current production and all original source gates with exact F64 parameter source integration')
    ledger(admission['inputs'])
    expected=config['production']
    need(admission['paired_report']==N['paired_build_report']==expected['paired_report'] and
         admission['resource_report']==N['resource_build_report']==expected['resource_report'] and
         admission['source_proof']==expected['source_proof'] and admission['production_manifest']==expected['source_manifest'],
         'every exact complete new source/build binding')
    production_root=Path(config['production_root'])
    need(production_root==A.PRODUCTION_ROOT and config['basis_native']==str(A.BASIS_NATIVE) and
         config['actual_parent']==str(A.ACTUAL_PARENT),'exact previously frozen current and original producer roots')
    production=obj(production_root/'native-source-manifest.json',expected['source_manifest'])
    paths=list(production_root.rglob('*'))
    need(all(not p.is_symlink() for p in paths) and set(production['files'])|{'native-source-manifest.json'}==
         {p.relative_to(production_root).as_posix() for p in paths if p.is_file()} and
         len(production['files'])==14,'all15 complete actual production sources')
    for relative,want in production['files'].items():
        get(production_root/relative,{**want,'mode':0o644})
    J=A.module(a.source/'native/source_binding.py','adam_order_pure_source_binding')
    Rb=A.module(a.source/'native/complete_source_rebinding.py','adam_order_pure_complete_rebinding')
    source_arguments=J.arguments(build_root,production_root,config,get)
    proof_raw=get(build_root/'build/source/source-admission.json',expected['source_proof'])
    proof=json.loads(proof_raw);original_common=A.check_source_proof(proof,production_root,source_arguments,get)
    physical_raw=get(build_root/'build/complete-source-admission.json',expected['physical_source_proof'])
    source_raw=get(build_root/'build/source/aggregate.hepta',N['source'])
    current_common,current_admission=J.admit_source(build_root/'build/source',production_root,source_arguments,get)
    need(current_common==original_common and current_admission==admission['complete_new_source_admission'] and
         J.encoded(current_admission)==physical_raw,'pure full original physical source and all ancestor inputs')
    reproduced=a.native/'native/complete-production-source-reproduction'
    repeated_raw=get(reproduced/'source-admission.json',admission['reproduced_source_proof'])
    need(get(reproduced/'aggregate.hepta',N['source'])==source_raw,'whole actual reproduced aggregate bytes equal')
    repeated_common,repeated_admission=J.admit_source(reproduced,production_root,source_arguments,get)
    repeated_physical=get(a.native/'native/reproduced-physical-source-admission.json',admission['reproduced_physical_source_proof'])
    need(repeated_common==current_common and J.encoded(repeated_admission)==repeated_physical,
         'whole original3675 proof and all reproduced actual physical source bytes')
    rebinding=Rb.compare(proof_raw,repeated_raw,physical_raw,repeated_physical,
        str(build_root/'build/source'),str(reproduced),get)
    need(rebinding==admission['complete_rebinding_report'] and
         obj(a.native/'native/complete-source-rebinding.json',admission['complete_source_rebinding'])==rebinding and
         admission['source_proof_raw_bytes_equal']==(proof_raw==repeated_raw) and
         admission['actual_physical_source_proof']==pin(physical_raw),
         'actual complete two-tree inverse with exact allowed paths and whole-child dependencies')
    partition=obj(build_root/'build/partition/partition.json',admission['partition']);A.check_partition(partition)
    inverse=obj(a.native/'native/complete-build-source-inverses.json',admission['complete_build_source_inverses'])
    need(J.check_verifier(inverse)==admission['complete_build_source_inverse_counts'],
         'saved complete18/16/14/12/10 source verifiers and every original rejection and budget predicate')
    ledger(inverse['inputs'])
    need([row['phase'] for row in paired['processes']]==['source','partition','native-first','native-second'],'all four original build phases')
    for phase in paired['processes']:
        directory=build_root/'build/processes'/phase['phase'];terminal(phase['terminal'],directory,1200)
        need(obj(directory/'terminal.json')==phase['terminal'],'whole original saved phase terminal')
    products=[];compiler_link_processes=0
    for name in ('native-first','native-second'):
        directory=build_root/'build'/name;build=obj(directory/'build.json',paired['builds'][name]['report'])
        need(build['status']=='PASS_NATIVE_BUILD_ONLY' and build['source_sha256']==N['source']['sha256'] and
             build['native_sha256']==N['native']['sha256'] and build['native_bytes']==N['native']['bytes'] and build['functions']==3708 and
             build['units_planned']==len(build['units'])==32 and len(build['processes'])==33 and not build['objects_reused'] and
             build['all_inputs_unchanged'] and build['limits']==native_limits and build['link_exit']==0 and
             build['stack']['required_stack_bytes']<=8388608 and build['stack']['reserved_helper_and_startup_bytes']==4096,
             'each fresh complete build, exact budgets and all compiler/link processes')
        for process in build['processes']:process_predicates(process)
        for unit in build['units']:
            need(unit['compiler_exit']==0 and unit['compiler_stderr_bytes']==0 and unit['functions']<=256 and
                 unit['instructions']<=8192 and unit['blocks']<=2560 and unit['object_bytes']<=1048576,'every compiled source unit and object budget')
        compiler_link_processes+=len(build['processes']);ledger(build['inputs'])
        product=obj(build_root/'build'/(name+'-products.json'))
        need(len(product)==paired['builds'][name]['products']==103,'complete product population')
        for relative,want in product.items():get(directory/relative,want)
        products.append(product)
    need(products[0]==products[1] and compiler_link_processes==66,'all paired product bytes and modes equal')
    outer=obj(a.reference/'report.json',dict(bytes=29746,sha256='1c94cf27cf804237c9034920d6b2740bad424bcc5ee48d430ca71730cf43745d'))
    need(outer['status']=='PASS_FIXED_TORCH_ADAM_TRUE_F64_PARAMETER_PUBLIC16_AND_FULL_CUSTODY' and outer['all_inputs_unchanged'] and
         outer['entire_before_after_custody_equal'] and outer['lock_released_before_native_join'] and outer['private_files']==17467 and
         outer['official_members']==12567 and outer['cases']==16 and outer['cycles']==128 and outer['snapshots']==3104,
         'same previously completed actual fixed reference and full custody')
    need(outer['source_manifest']==manifest['files']['reference/source-index.json'],'same unchanged fixed-reference producer index')
    terminal(outer['process'],a.reference/'process',1200)
    need(obj(a.reference/'process/runner.json')==outer['process'] and obj(a.reference/'process/request-intent.json')==outer['request_intent'],
         'complete original reference request and terminal files')
    before=get(a.reference/'complete-private-before.json',outer['before']);after=get(a.reference/'complete-private-after.json',outer['after'])
    need(before==after and pin(before)==dict(bytes=13179663,sha256='e0cab6b08b685fad20f5fbef43b322cc75b05c579b08617daa087b80d468a8ea'),
         'entire unchanged original private-package custody before and after')
    provenance=obj(a.reference/'actual-provenance/report.json',outer['actual_eleven_report'])
    Rraw=get(a.reference/'actual-provenance/adam-true-f64-parameter-report.json',dict(bytes=2345008,sha256='8bd82949055738cb160c57ba45a7e10a56afe62c62f3aba0c012f1d8397537bd'))
    need(pin(Rraw)==outer['actual_adam_true_f64_parameter_report'],'same complete actual new Adam-family reference bytes')
    R=json.loads(Rraw);actual=provenance['actual_process'];intent=outer['request_intent']
    need(provenance['status']=='PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES' and
         R['actual_process']==actual and R['original_eleven_report']==outer['actual_eleven_report'] and
         actual['pid']==outer['process']['pid'] and actual['argv']==outer['process']['argv']==intent['argv'] and actual['cwd']==intent['cwd'] and
         actual['flags']==dict(dont_write_bytecode=1,isolated=0,no_site=0,optimize=0),'same original fixed-reference process and invocation')
    checks=provenance['oracle_provenance']['checks']
    need(len(checks)==11 and all(value is True for value in checks.values()) and provenance['oracle_provenance']['status']=='PASS' and
         provenance['all_complete_source_inputs_unchanged'] and provenance['audit']=={'process_attempts':0} and
         provenance['actual_cpu_capability']=='AVX2' and provenance['torch_threads']==1,'all eleven original actual predicates and CPU profile')
    need(provenance['oracle_provenance']['observed']['version']=='2.15.0+cpu' and
         provenance['oracle_provenance']['observed']['git_commit']=='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e',
         'exact official reference wheel build distinct from inventory commit')
    get(actual['python']['path'],actual['python'])
    need(R['status']=='OBSERVED_FIXED_TORCH_ADAM_TRUE_F64_PARAMETER_PUBLIC16' and R['cases']==16 and R['cycles']==128 and R['snapshots']==3104 and
         R['case_source']==pin(plan_raw) and R['audit']==R['original_audit']=={'process_attempts':0},'all exact actual reference observations')
    need(R['source_manifest']==outer['source_manifest'] and R['observer']==manifest['files']['reference/driver.py'] and
         R['original_tensor_fields']==plan['original_tensor_fields'] and R['rng_unchanged'] and R['inputs_unchanged'] and
         R['runtime_profile']==outer['runtime_profile'],'all unchanged original reference fields, driver and runtime custody')
    for rows in (outer['inputs'],outer['fixed_sources'],R['inputs'],provenance['inputs']):ledger(rows)
    need(outer['parameter_dtype']==4 and not outer['original_F32_reference_resampled'] and
         all(p['dtype']==4 for case in plan['cases'] for p in case['parameters']),
         'actual true F64 parameters with independent original F32 reference retained')
    differences=[];counts=dict(snapshots=0,field_comparisons=0,float32_words=0,exact_float32_words=0,
        float64_words=0,exact_float64_words=0,replayed_frames=0,replayed_snapshots=0)
    def tensor(n,r,where):
        if n is None or r is None:
            need(n is None and r is None,'same actual absent gradient '+where);return
        need(set(n)==set(FIELDS) and set(r)==set(FULL),'whole public twelve and original reference fourteen fields')
        need(type(r['is_view']) is bool and len(bytes.fromhex(r['storage_hex']))==r['storage_bytes'],'complete archived reference-only fields')
        counts['snapshots']+=1
        for field in FIELDS:
            counts['field_comparisons']+=1
            if field!='logical_hex':
                if n[field]!=r[field]:differences.append(dict(where=where+'/'+field,native=n[field],reference=r[field]))
                continue
            nb=bytes.fromhex(n[field]);rb=bytes.fromhex(r[field]);dtype=r['dtype'];width=r['element_size']
            need((dtype,width) in ((0,4),(4,8)) and len(nb)==len(rb)==r['numel']*width,'complete declared finite floating logical extent')
            total='float32_words' if dtype==0 else 'float64_words';exact='exact_'+total;fmt='<f' if dtype==0 else '<d'
            for offset in range(0,len(nb),width):
                counts[total]+=1;nn=nb[offset:offset+width];rr=rb[offset:offset+width]
                need(math.isfinite(struct.unpack(fmt,nn)[0]) and math.isfinite(struct.unpack(fmt,rr)[0]),'all actual compared floating words finite')
                if nn==rr:counts[exact]+=1
                else:differences.append(dict(where=where+'/'+field+'/'+str(offset//width),dtype=dtype,native_hex=nn.hex(),reference_hex=rr.hex()))
    def state(n,r,where):
        need(set(n)==set(r),'same complete state tensor population')
        for name in n:tensor(n[name],r[name],where+'/'+name)
    def phase(n,r,where):
        need(len(n)==len(r),'same complete parameter population')
        for index,(np,rp) in enumerate(zip(n,r,strict=True)):
            need(set(np)==set(rp)=={'parameter','gradient','state_mask','state'} and np['state_mask']==rp['state_mask'],
                 'same entire phase and state mask')
            path=where+'/'+str(index);tensor(np['parameter'],rp['parameter'],path+'/parameter')
            tensor(np['gradient'],rp['gradient'],path+'/gradient');state(np['state'],rp['state'],path+'/state')
    wire_case_reports=[]
    def replay(directory,row,spec):
        t=row['transport']
        need(t==obj(directory/'transport.json') and t['pid']==row['actual_pid'],'whole individual transport and actual PID')
        need(t['exit_code']==0 and t['stdin_closed_normally'] and t['stdout_EOF'] and t['stderr_EOF'] and
             t['only_public_protocol_used'] and not t['process_memory_accessed'] and t['native']==N['native'],
             'complete successful ordinary public transport')
        need(row['only_public_protocol_used'] and not row['process_memory_accessed'] and not row['Torch_executed'],
             'ordinary complete individual native observation')
        requests=get(directory/'requests.frames.bin',t['requests']);responses=get(directory/'responses.frames.bin',t['responses'])
        need(not get(directory/'stderr.bin',t['stderr']) and not get(directory/'stdout-after-eof.bin',t['stdout_after_final_response']),
             'both complete public EOFs clean')
        saved=obj(directory/'frames.json');need(len(saved)==t['frames']==row['frames'],'whole actual frame ledger')
        frames=decode_saved_frames(requests,responses,saved,t['pid']);checks=SavedAdamDefaultReader(frames,row,spec).run()
        counts['replayed_snapshots']+=checks['snapshots'];counts['replayed_frames']+=checks['frames']
        wire_case_reports.append(dict(name=spec['name'],**checks))
    need(len(N['rows'])==len(R['rows'])==len(plan['cases'])==16,'all actual row populations')
    for index,(spec,n,r) in enumerate(zip(plan['cases'],N['rows'],R['rows'],strict=True)):
        directory=a.native/'native'/f'{index:02d}';census=plan_census(spec)
        need(n==obj(directory/'report.json') and n['spec']==r['spec']==spec and n['name']==r['name']==spec['name'],
             'whole frozen case and complete individual actual report')
        need(n['status']=='PASS_PUBLIC_NATIVE_OBSERVATION' and r['status']=='PASS_COMPLETE_REFERENCE_OBSERVATION' and
             n['snapshots']==r['snapshots']==r['snapshot_count']==spec['expected_snapshot_count'] and n['normal_public_releases_complete'],
             'complete actual normal outcomes and snapshots')
        need(n['default_dtype_trace']==r['default_dtype_trace']==census['default_dtype_trace'],'same actual scalar dtype choices and transitions')
        replay(directory,n,spec);name=spec['name']
        need(n['initial']['groups']==r['initial']['groups'],'same complete initial groups and exact option words')
        phase(n['initial']['parameters'],r['initial']['parameters'],name+'/initial')
        need(len(n['cycles'])==len(r['cycles'])==len(spec['cycles'])==8,'all declared normal cycles')
        for cycle_index,(wanted,nc,rc) in enumerate(zip(spec['cycles'],n['cycles'],r['cycles'],strict=True)):
            where=name+'/cycles/'+str(cycle_index)
            need(nc['index']==rc['index']==cycle_index and nc['action']==rc['action']==wanted['action'] and nc['groups']==rc['groups'],
                 'same exact actions, group membership and scalar inventory')
            phase(nc['before'],rc['before'],where+'/before');phase(nc['after'],rc['after'],where+'/after')
        need(len(n['held_gradients'])==len(r['held_gradients'])==spec['expected_held_gradients'],'all actual retained gradient objects')
        for j,(ng,rg) in enumerate(zip(n['held_gradients'],r['held_gradients'],strict=True)):tensor(ng,rg,name+'/held_gradients/'+str(j))
        state(n['held_states_after_optimizer_release'],r['held_states_after_optimizer_release'],name+'/held_states_after_optimizer_release')
    need(counts['snapshots']==counts['replayed_snapshots']==3104 and counts['field_comparisons']==37248 and
         counts['replayed_frames']==N['frames'],'entire declared public-field and saved-traffic populations')
    total_keys=('frames','snapshots','literal_factories','group_inventories','state_inventories','state_publications',
                'gradient_queries','dtype_queries','dtype_updates','held_gradient_identities','held_state_identities')
    wire_totals={key:sum(row[key] for row in wire_case_reports) for key in total_keys}
    need(wire_totals['frames']==sum(plan_census(spec)['frames'] for spec in plan['cases']),
         'independent complete frozen-plan frame count')
    for path,want in list(inputs.items()):get(path,want)
    need(AUDIT==dict(process_attempts=0,Torch_import_attempts=0),'pure reader attempted neither backend execution nor Torch import')
    result=dict(schema='heptatorch.adam-true-f64-core3708.true-F64-public16-complete-join.v1',
        status='FAIL_TRUE_F64_PUBLIC_ADAM16_COMPARISON' if differences else 'PASS_TRUE_F64_ADAM16_EXACT_PUBLIC_FIELDS_AND_COMPLETE_TRAFFIC',
        cases=16,cycles=128,counters=counts,difference_count=len(differences),differences=differences,policy=policy,
        wire_totals=wire_totals,wire_cases=wire_case_reports,source=N['source'],native=N['native'],cases_file=pin(plan_raw),
        fixed_reference=pin(Rraw),fixed_reference_outer=pin(get(a.reference/'report.json')),native_observation=pin(Nraw),
        paired_build_report=N['paired_build_report'],paired_units=32,paired_products=103,compiler_link_processes=66,
        complete_new_production_admission=N['production_admission'],complete_original_source_gates_retained=True,
        complete_current_source_reproduction_verified=True,original_public_matrix_arithmetic_unchanged=True,
        complete_explicit_path_and_whole_child_pin_rebinding_verified=True,original_two_F32_parameter_tail_orders_unchanged=True,
        exactly_eight_integration_bodies_changed=True,eight_F64_helpers_added=True,
        original_F32_public16_regression_qualified=False,true_F64_public16_parameter_scope_qualified=(not differences),
        nonexact_bias_and_full_precision_hyperparameter_scope_qualified=False,true_F64_parameter_scope_qualified=False,
        inputs=inputs,audit=AUDIT,native_executed_here=False,Torch_executed_here=False,process_memory_accessed=False,
        reference_original_fields_archived=14,public_fields_compared=12,legacy_14_field_Owner_gate_completed=False,
        previous_RMSprop_or_Adam_matrices_replaced=False,whole_PyTorch_rewrite_complete=False)
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/'report.json').write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n')
    print(json.dumps({k:result[k] for k in ('status','cases','cycles','counters','difference_count')}),flush=True)
    return int(bool(differences))
if __name__=="__main__":raise SystemExit(main())
