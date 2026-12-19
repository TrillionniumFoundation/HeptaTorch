#!/usr/bin/env python3
"""Observe the complete native Adam-family API using public responses only."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import struct
import sys
import traceback

HERE=Path(__file__).resolve().parent
SOURCE={'bytes': 12532492, 'sha256': 'bd87beab1f2916bdd0335d06a451a36e07f33560ed5f1f0c434a605349a21406'}
NATIVE={'bytes': 13320192, 'sha256': '0999296c7173ca5fe216fa0a871fd975c0b8219a44b81a449292ba1b4975a9fd'}
OPTIONS=('lr','beta1','beta2','eps','weight_decay','amsgrad','maximize')
STATES=('step','exp_avg','exp_avg_sq','max_exp_avg_sq')
BAD=('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
    path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode) and not path.is_symlink(),'ordinary complete public input')
    raw=path.read_bytes();z=path.lstat()
    need(all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')),'stable complete public input')
    return raw
def save(path,value):
    with path.open('x') as stream:stream.write(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n')
def wire():
    spec=importlib.util.spec_from_file_location('adam_default_step_public_wire',HERE/'public_wire.py')
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value);return value
def options_words(options):
    return [struct.unpack('<Q',struct.pack('<d',options[k]))[0] for k in OPTIONS[:5]]+[int(options[k]) for k in OPTIONS[5:]]+[0]

def observe(binary,out,spec):
    W=wire();n=W.Session(binary,out);owned=[];params=[];groups=[];held_gradients=[];held_states={};opt=None;events=[];default_dtype_trace=[];step_dtypes={};current_default=0
    output=dict(name=spec['name'],spec=spec,status='FAIL',error=None)
    def default_dtype():
        row=n.one((60081,));need(row['value'] in (0,4) and not row['payload'],'actual public scalar dtype getter')
        default_dtype_trace.append(row['value']);return row['value']
    def set_default_dtype(dtype):
        row=n.one((60080,dtype));need(row['value']==1 and not row['payload'],'actual public scalar dtype setter')
    def keep(token):
        need(type(token) is int and token>0,'actual public Tensor handle')
        if token not in owned:owned.append(token)
        return token
    def drop(token):
        need(token in owned,'one ordinary public release per published handle')
        n.one((41,token));owned.remove(token)
    def merged(g):return dict(spec['defaults'],**g['overrides'])
    def group_words(g):
        mask=0;words=[0]*8
        for key,value in g['overrides'].items():
            i=OPTIONS.index(key);mask|=1<<i
            words[i]=struct.unpack('<Q',struct.pack('<d',value))[0] if i<5 else int(value)
        return [len(g['params']),mask,*words,*[params[i] for i in g['params']]]
    def membership():
        return {p:(gi,pi) for gi,g in enumerate(groups) for pi,p in enumerate(g['params'])}
    def gradient(token):
        record=n.one((91,token));need(not record['payload'],'complete public gradient response')
        value=record['value']
        if value:
            keep(value)
            if value not in held_gradients:held_gradients.append(value)
        return value
    def inventory():
        rows=[]
        for index,g in enumerate(groups):
            record=n.one((74,opt,index));raw=record['payload']
            need(len(raw)==80+16*len(g['params']),'complete normal parameter-group inventory')
            words=struct.unpack('<'+'Q'*(len(raw)//8),raw)
            need(words[:2]==(index,len(g['params'])) and record['value']==len(g['params']),'group position and count')
            expected=options_words(merged(g));need(list(words[2:10])==expected,'five complete F64 option words, two flags and reserved zero')
            for occurrence,pindex in enumerate(g['params']):
                generation,token=words[10+2*occurrence:12+2*occurrence]
                need(generation>0 and token==params[pindex],'actual public group membership and incarnation')
                published=n.one((75,opt,index,occurrence));need(published['value']==token and not published['payload'],'normal parameter publication')
            rows.append(dict(params=list(g['params']),option_words=[f'{v:016x}' for v in words[2:10]]))
        return rows
    def state(index,location):
        if location is None:return 0,{}
        gi,pi=location;g=merged(groups[gi]);expected=30 if g['amsgrad'] else 14
        record=n.one((76,opt,gi,pi));raw=record['payload']
        need(len(raw) in (64,80),'complete actual ordinary or AMSGrad state inventory')
        words=struct.unpack('<'+'Q'*(len(raw)//8),raw);generation,mask=words[:2]
        need(len(raw)==(80 if mask==30 else 64),'actual state mask determines the published inventory width')
        if len(words)==8:words=words+(0,0)
        need(generation>0 and mask in (0,expected) and record['value']==int(mask!=0),'public lazy state presence and independent mask')
        states={};tokens=[]
        for field,name in enumerate(STATES,1):
            incarnation,public=words[2*field:2*field+2]
            active=bool(mask&(1<<field));possible=bool(expected&(1<<field))
            if not active:need(incarnation==public==0,'independent absent state-slot pair')
            else:need(incarnation>0,'active state has a real incarnation')
            if possible:
                published=n.one((77,opt,gi,pi,field));token=published['value']
                need(not published['payload'] and bool(token)==active,'normal optional state publication')
                if active:
                    need(public in (0,token),'inventory publication identity')
                    keep(token);tokens.append(token);key=f'{index}:{name}'
                    if key in held_states:need(held_states[key]==token,'stable native Adam-family state identity')
                    else:held_states[key]=token
                    states[name]=n.tensor(token)
                    if name=='step':
                        if index not in step_dtypes:step_dtypes[index]=current_default
                        need(states[name]['dtype']==step_dtypes[index] and states[name]['shape']==[] and states[name]['numel']==1,
                             'lazy step uses current default and existing state keeps actual dtype')
                    else:need(states[name]['dtype']==spec['parameters'][index]['dtype'],'Adam-family moments retain their actual parameter dtype independently of scalar step dtype')
        need(len(tokens)==len(set(tokens)) and params[index] not in tokens,'distinct normal parameter and state Tensors')
        # The second complete inventory must now expose exactly the published active slots.
        second=n.one((76,opt,gi,pi));need(len(second['payload'])==len(raw),'second complete inventory has identical width')
        again=struct.unpack('<'+'Q'*(len(raw)//8),second['payload'])
        if len(again)==8:again=again+(0,0)
        need(again[:2]==words[:2],'state mask and parameter generation stable across reads')
        for field,name in enumerate(STATES,1):
            pair=again[2*field:2*field+2]
            if mask&(1<<field):need(pair==(words[2*field],held_states[f'{index}:{name}']),'every active generation/public pair')
            else:need(pair==(0,0),'every inactive pair remains zero')
        return mask,states
    def phase():
        places=membership();rows=[]
        for index,token in enumerate(params):
            grad=gradient(token);mask,states=state(index,places.get(index))
            p=n.tensor(token);g=n.tensor(grad) if grad else None
            need(p['dtype']==spec['parameters'][index]['dtype'] and (g is None or g['dtype']==p['dtype']),'every parameter and gradient has its declared F32/F64 dtype')
            storage=[n.identities[token]['storage']]+[n.identities[held_states[f'{index}:{name}']]['storage'] for name in states]
            need(len(storage)==len(set(storage)),'public Storage identities show independent parameter/state storage')
            rows.append(dict(parameter=p,gradient=g,state_mask=mask,state=states))
        return rows
    try:
        need(n.one((53,))['value']==1,'ordinary full runtime audit before construction')
        need(default_dtype()==0,'fresh public scalar dtype setting')
        target=spec.get('default_scalar_dtype',0)
        if target:set_default_dtype(target)
        current_default=default_dtype();need(current_default==target,'actual initial scalar dtype setting')
        for p in spec['parameters']:params.append(keep(n.create(p)))
        groups.extend(spec['initial_groups']);payload=[len(groups)]
        for g in groups:payload.extend(group_words(g))
        need(spec['algorithm'] in (1,2) and spec['optimizer']=={1:'Adam',2:'AdamW'}[spec['algorithm']],'declared actual Adam family')
        record=n.one((71,spec['algorithm'],W.Payload(W.Q(options_words(spec['defaults']))),W.Payload(W.Q(payload))))
        opt=record['value'];need(opt>0 and len(record['payload'])==32,'actual normal Adam or AdamW optimizer creation')
        total=sum(len(g['params']) for g in groups)
        need(struct.unpack('<4Q',record['payload'])==(len(groups),total,total,0),'complete creation inventory')
        initial=dict(groups=inventory(),parameters=phase())
        need(all(row['state_mask']==0 and row['state']=={} for row in initial['parameters']),
             'construction and public state queries do not initialize lazy optimizer state')
        for index,cycle in enumerate(spec['cycles']):
            if 'default_scalar_dtype' in cycle:set_default_dtype(cycle['default_scalar_dtype'])
            current_default=default_dtype()
            for g in cycle.get('add_groups',[]):
                added=n.one((79,opt,W.Payload(W.Q(group_words(g)))))
                groups.append(g);total=sum(len(x['params']) for x in groups)
                need(added['value']>0 and struct.unpack('<4Q',added['payload'])==(len(groups),total,total,0),'complete add_group inventory')
            action=cycle['action']
            if action=='none':n.one((73,opt,1))
            elif action=='zero':n.one((73,opt,0))
            elif action=='set':
                for p,g,description in zip(params,cycle['gradients'],spec['parameters'],strict=True):
                    token=0 if g is None else keep(n.create(dict(dtype=description['dtype'],shape=description['shape'],values=g,requires=False)))
                    assigned=n.one((92,p,token));need(assigned['value']!=0 and not assigned['payload'],'actual public gradient assignment')
            elif action!='reuse':raise ValueError('undeclared normal action')
            state_fills=[]
            for fill in cycle.get('public_step_fills',[]):
                need(set(fill)=={'parameter','value'} and type(fill['parameter']) is int and type(fill['value']) is int,
                     'declared public step fill uses an integer parameter and value')
                position=fill['parameter'];value=fill['value'];places=membership();held_key=f'{position}:step'
                need(0<=position<len(params) and 0<=value<=2**32 and struct.unpack('<f',struct.pack('<f',float(value)))[0]==value,
                     'exact representable public F32 step input')
                need(position in places and held_key in held_states and step_dtypes[position]==0,
                     'public fill uses an already published held scalar F32 state')
                token=held_states[held_key];gi,pi=places[position]
                published=n.one((77,opt,gi,pi,1))
                need(published['value']==token and not published['payload'],'public step identity before fill')
                fill_before=n.tensor(token)
                need(fill_before['dtype']==0 and fill_before['shape']==[] and fill_before['numel']==1,
                     'actual existing scalar F32 step before fill')
                scalar=struct.pack('<f',float(value));word=struct.unpack('<Q',struct.pack('<d',float(value)))[0]
                filled=n.one((204,1,2,token,4,word,1,0))
                need(filled['value']>0 and not filled['payload'],'ordinary successful public in-place fill')
                fill_after=n.tensor(token)
                published=n.one((77,opt,gi,pi,1))
                need(published['value']==token and not published['payload'] and held_states[held_key]==token,
                     'public fill retains every held state identity')
                need(fill_after['version']==fill_before['version']+1 and fill_after['logical_hex']==scalar.hex() and
                     {k:v for k,v in fill_after.items() if k not in ('version','logical_hex')}==
                     {k:v for k,v in fill_before.items() if k not in ('version','logical_hex')},
                     'one public fill version increment and all other metadata unchanged')
                state_fills.append(dict(parameter=position,value=value,before=fill_before,after=fill_after))
            before=phase();group_rows=inventory();stepped=n.one((72,opt));need(stepped['value']!=0 and not stepped['payload'],'normal public optimizer step')
            after=phase();need(default_dtype()==current_default,'step preserves ambient scalar dtype')
            if action=='none':need(before==after,'None skips every observed parameter and state field')
            events.append(dict(index=index,action=action,groups=group_rows,before=before,after=after,state_fills=state_fills))
        final_gradients=[n.tensor(g) for g in held_gradients]
        n.one((73,opt,1));released=n.one((78,opt));need(released['value']!=0 and not released['payload'],'normal optimizer release')
        opt=None
        need(default_dtype()==current_default,'normal optimizer release preserves ambient scalar dtype')
        released_states={name:n.tensor(token) for name,token in held_states.items()}
        for token in list(reversed(owned)):drop(token)
        need(n.one((53,))['value']==1,'ordinary full runtime audit after normal public releases')
        need(n.snapshots==spec['expected_snapshot_count'] and len(held_gradients)==spec['expected_held_gradients'] and
             len(held_states)==spec['expected_held_states'],'all declared normal public observations retained')
        output.update(status='PASS_PUBLIC_NATIVE_OBSERVATION',initial=initial,cycles=events,held_gradients=final_gradients,
            held_states_after_optimizer_release=released_states,snapshots=n.snapshots,
            normal_public_releases_complete=True,default_dtype_trace=default_dtype_trace)
    except BaseException:output['error']=traceback.format_exc()
    finally:
        if opt is not None:
            try:n.one((73,opt,1));n.one((78,opt));opt=None
            except BaseException:output.setdefault('cleanup_errors',[]).append(traceback.format_exc())
        for token in list(reversed(owned)):
            try:drop(token)
            except BaseException:output.setdefault('cleanup_errors',[]).append(traceback.format_exc());break
        try:output['transport']=n.finish()
        except BaseException:output['finish_error']=traceback.format_exc();output['status']='FAIL'
        output.update(actual_pid=n.p.pid,frames=len(n.rows),snapshots=n.snapshots,
            only_public_protocol_used=True,process_memory_accessed=False,Torch_executed=False)
        save(out/'report.json',output)
    return output

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--build-output',type=Path,required=True);p.add_argument('--cases',type=Path,required=True)
    p.add_argument('--cases-sha256',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated checked native observer')
    need(isinstance(NATIVE,dict) and NATIVE.get('bytes',0)>0 and len(NATIVE.get('sha256',''))==64,'actual complete paired image binding required')
    a.output.mkdir(parents=True,exist_ok=False);inputs={}
    def admit(path,want=None):
        raw=read(path);actual=pin(raw)
        if want is not None:need(actual==want,'complete exact native admission '+str(path))
        inputs[str(Path(path).resolve())]=actual;return raw
    config_raw=admit(HERE/'production-binding.json');config=json.loads(config_raw)
    need(config['source']==SOURCE and config['native']==NATIVE and config['native_binding_pending'] is False,
         'same actual complete common production binding')
    spec=importlib.util.spec_from_file_location('adam3695_complete_production_admission',HERE/'build_admission.py')
    A=importlib.util.module_from_spec(spec);spec.loader.exec_module(A)
    production,production_pin=A.admit(a.build_output,Path(config['production_root']),a.output,config)
    for path,want in production['inputs'].items():admit(path,want)
    admit(a.output/'production-admission.json',production_pin)
    resource_raw=admit(a.build_output/'report.json',config['production']['resource_report'])
    pair_raw=admit(a.build_output/'build/report.json',config['production']['paired_report'])
    cases_raw=admit(a.cases);need(pin(cases_raw)['sha256']==a.cases_sha256,'whole frozen public plan')
    plan=json.loads(cases_raw);need(plan['expected_case_count']==16 and len(plan['cases'])==16 and plan['expected_cycle_count']==128 and plan['expected_snapshot_count']==3104,'all finite normal public cases')
    admit(HERE/'public_wire.py');admit(Path(__file__))
    rows=[];binary=a.build_output/'build/native-first/heptatorch'
    for index,spec in enumerate(plan['cases']):
        row=observe(binary,a.output/f'{index:02d}',spec);rows.append(row)
        print(json.dumps(dict(index=index,name=spec['name'],status=row['status'],snapshots=row['snapshots'],frames=row['frames'])),flush=True)
    for path,want in inputs.items():need(pin(read(path))==want,'all complete production and observer inputs unchanged')
    failures=[r['name'] for r in rows if r['status']!='PASS_PUBLIC_NATIVE_OBSERVATION']
    report=dict(schema='heptatorch.adam-default-step3695.public16-native-observation.v1',
        status='PASS_ALL_PUBLIC_NATIVE_OBSERVATIONS' if not failures else 'FAIL_PUBLIC_NATIVE',cases=16,cycles=128,
        snapshots=sum(r['snapshots'] for r in rows),frames=sum(r['frames'] for r in rows),rows=rows,failed_cases=failures,
        inputs=inputs,cases_file=pin(cases_raw),source=SOURCE,native=NATIVE,paired_build_report=pin(pair_raw),resource_build_report=pin(resource_raw),
        production_admission=production_pin,complete_new_production_admission=True,
        only_public_protocol_used=True,process_memory_accessed=False,host_expected_numeric_values_computed=False,
        HIA_native_executed=True,Torch_executed=False,independent_reference_join=False,whole_PyTorch_rewrite_complete=False)
    save(a.output/'report.json',report)
    print(json.dumps({k:report[k] for k in ('status','cases','cycles','snapshots','frames','failed_cases')}),flush=True)
    return int(bool(failures))

if __name__=='__main__':raise SystemExit(main())
