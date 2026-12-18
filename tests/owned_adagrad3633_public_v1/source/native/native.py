#!/usr/bin/env python3
"""Observe the complete native Adagrad API using public responses only."""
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
SOURCE={'bytes':11718419,'sha256':'de0f20d8118312b241c916ee3c9a6a91502ec57916398749217b8bdd6c413577'}
NATIVE={"bytes":13275136,"sha256":"07c9d2edc32331c14549c4ec4c5c02b44c71a826d46455b19319148bc50c6c3a"}
OPTIONS=('lr','lr_decay','weight_decay','initial_accumulator_value','eps','maximize')
STATES=('step','sum','reserved3','reserved4')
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
    spec=importlib.util.spec_from_file_location('adagrad_normal_public_wire',HERE/'public_wire.py')
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value);return value
def options_words(options):
    return [struct.unpack('<Q',struct.pack('<d',options[k]))[0] for k in OPTIONS[:5]]+[int(options[k]) for k in OPTIONS[5:]]+[0,0]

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
            expected=options_words(merged(g));need(list(words[2:10])==expected,'all eight original F64 option words and flags')
            for occurrence,pindex in enumerate(g['params']):
                generation,token=words[10+2*occurrence:12+2*occurrence]
                need(generation>0 and token==params[pindex],'actual public group membership and incarnation')
                published=n.one((75,opt,index,occurrence));need(published['value']==token and not published['payload'],'normal parameter publication')
            rows.append(dict(params=list(g['params']),option_words=[f'{v:016x}' for v in words[2:10]]))
        return rows
    def state(index,location):
        if location is None:return 0,{}
        gi,pi=location;g=merged(groups[gi]);expected=6
        record=n.one((76,opt,gi,pi));need(len(record['payload'])==80,'all four stable state slots')
        words=struct.unpack('<10Q',record['payload']);generation,mask=words[:2]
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
                    if key in held_states:need(held_states[key]==token,'stable native Adagrad state identity')
                    else:held_states[key]=token
                    states[name]=n.tensor(token)
                    if name=='step':
                        if index not in step_dtypes:step_dtypes[index]=current_default
                        need(states[name]['dtype']==step_dtypes[index] and states[name]['shape']==[] and states[name]['numel']==1,
                             'lazy step uses current default and existing state keeps actual dtype')
                    else:need(states[name]['dtype']==spec['parameters'][index]['dtype'],'Adagrad moments retain their actual parameter dtype independently of scalar step dtype')
        need(len(tokens)==len(set(tokens)) and params[index] not in tokens,'distinct normal parameter and state Tensors')
        # The second complete inventory must now expose exactly the published active slots.
        second=n.one((76,opt,gi,pi));again=struct.unpack('<10Q',second['payload'])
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
        record=n.one((71,5,W.Payload(W.Q(options_words(spec['defaults']))),W.Payload(W.Q(payload))))
        opt=record['value'];need(opt>0 and len(record['payload'])==32,'actual normal kind-5 optimizer creation')
        total=sum(len(g['params']) for g in groups)
        need(struct.unpack('<4Q',record['payload'])==(len(groups),total,total,0),'complete creation inventory')
        initial=dict(groups=inventory(),parameters=phase())
        initial_members={i for g in groups for i in g['params']}
        need(all(initial['parameters'][i]['state_mask']==(6 if i in initial_members else 0) and
                 set(initial['parameters'][i]['state'])==({'step','sum'} if i in initial_members else set())
                 for i in range(len(params))),'all original parameters have eager state; unregistered parameters have none')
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
            before=phase();group_rows=inventory();stepped=n.one((72,opt));need(stepped['value']!=0 and not stepped['payload'],'normal public optimizer step')
            after=phase();need(default_dtype()==current_default,'step preserves ambient scalar dtype')
            if action=='none':need(before==after,'None skips every observed parameter and state field')
            events.append(dict(index=index,action=action,groups=group_rows,before=before,after=after))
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
    resource_raw=admit(a.build_output/'report.json');resource=json.loads(resource_raw)
    pair_raw=admit(a.build_output/'build/report.json',resource['paired_report']);pair=json.loads(pair_raw)
    need(resource['status']=='PASS_RESOURCE_OBSERVED_PAIRED_PUBLIC_RUNTIME_BUILD_ONLY' and resource['source']==SOURCE and
         resource['native']==NATIVE and resource['whole_3633_runtime_built'] and resource['all_original_resource_limits_preserved'] and
         resource['all_inputs_unchanged'],'exact complete production resource build')
    need(pair['status']=='PASS_PAIRED_COMPLETE_PUBLIC_RUNTIME_BUILD_ONLY' and pair['functions']==3633 and pair['units']==32 and
         pair['source']==SOURCE and pair['native']==NATIVE and pair['complete_products_identical'] and pair['inputs_unchanged'] and
         pair['native_limits_unchanged'],'whole paired production evidence')
    proof=json.loads(admit(a.build_output/'build/source/source-admission.json'))
    need(proof['source']==SOURCE and proof['functions']==3633 and proof['whole_parent_byte_inverse'] and
         proof['unchanged_original_RMSprop_math_functions']==16 and proof['unchanged_parent_functions']==3593 and
         proof['complete_parent_byte_inverse'] and len(proof['added_functions'])==38 and
         len(proof['complete_original_clone_inverses'])==24 and proof['old_optimizers_math_unchanged'],'exact whole new production source proof')
    maps=[]
    for name in ('native-first','native-second'):
        directory=a.build_output/'build'/name
        build_raw=admit(directory/'build.json',pair['builds'][name]['report']);build=json.loads(build_raw)
        admit(directory/'runtime.hepta',SOURCE);admit(directory/'heptatorch',NATIVE)
        need(build['status']=='PASS_NATIVE_BUILD_ONLY' and build['source_sha256']==SOURCE['sha256'] and build['native_sha256']==NATIVE['sha256'] and
             build['functions']==3633 and build['units_planned']==32 and not build['objects_reused'] and build['all_inputs_unchanged'],
             'complete independently fresh native build')
        need(build['limits']['image_bytes']==16777216 and build['limits']['objects']==64 and build['limits']['instructions']==8192 and
             build['limits']['functions']==256 and build['limits']['stack_bytes']==8388608,'unchanged native source and image budgets')
        maps.append(json.loads(admit(a.build_output/'build'/(name+'-products.json'))))
    need(maps[0]==maps[1] and len(maps[0])==103 and maps[0]['heptatorch']['sha256']==NATIVE['sha256'],'all 103 paired product identities')
    for phase in pair['processes']:
        terminal=phase['terminal']
        need(terminal['started'] and terminal['exit_code']==0 and terminal['stdout_EOF'] and terminal['stderr_EOF'] and
             terminal['stderr_bytes']==0 and terminal['timeout_seconds']==1200 and not any(terminal.get(k) for k in BAD),
             'all unchanged build phase terminal predicates')
    cases_raw=admit(a.cases);need(pin(cases_raw)['sha256']==a.cases_sha256,'whole frozen public plan')
    plan=json.loads(cases_raw);need(plan['expected_case_count']==48 and len(plan['cases'])==48 and plan['expected_cycle_count']==384 and plan['expected_snapshot_count']==3450,'all finite normal public cases')
    admit(HERE/'public_wire.py');admit(Path(__file__))
    rows=[];binary=a.build_output/'build/native-first/heptatorch'
    for index,spec in enumerate(plan['cases']):
        row=observe(binary,a.output/f'{index:02d}',spec);rows.append(row)
        print(json.dumps(dict(index=index,name=spec['name'],status=row['status'],snapshots=row['snapshots'],frames=row['frames'])),flush=True)
    for path,want in inputs.items():need(pin(read(path))==want,'all complete production and observer inputs unchanged')
    failures=[r['name'] for r in rows if r['status']!='PASS_PUBLIC_NATIVE_OBSERVATION']
    report=dict(schema='heptatorch.owned-adagrad3633.public-native-observation.v1',
        status='PASS_ALL_PUBLIC_NATIVE_OBSERVATIONS' if not failures else 'FAIL_PUBLIC_NATIVE',cases=48,cycles=384,
        snapshots=sum(r['snapshots'] for r in rows),frames=sum(r['frames'] for r in rows),rows=rows,failed_cases=failures,
        inputs=inputs,cases_file=pin(cases_raw),source=SOURCE,native=NATIVE,paired_build_report=pin(pair_raw),resource_build_report=pin(resource_raw),
        only_public_protocol_used=True,process_memory_accessed=False,host_expected_numeric_values_computed=False,
        HIA_native_executed=True,Torch_executed=False,independent_reference_join=False,whole_PyTorch_rewrite_complete=False)
    save(a.output/'report.json',report)
    print(json.dumps({k:report[k] for k in ('status','cases','cycles','snapshots','frames','failed_cases')}),flush=True)
    return int(bool(failures))

if __name__=='__main__':raise SystemExit(main())
