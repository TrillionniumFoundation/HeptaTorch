#!/usr/bin/env python3
"""Observe the complete native RMSprop API using public responses only."""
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
SOURCE={'bytes':11613021,'sha256':'53a5c18f4e024ca4d3c215fc528577a7b275bff4a7d51ba6bfc1dc4bcca8c13c'}
NATIVE={'bytes':13119488,'sha256':'57fbf0c5b8e430ffcb5ba614bc5fb0bd8a14a198f0844c240acb73526b63068f'}
OPTIONS=('lr','alpha','eps','weight_decay','momentum','centered','maximize')
STATES=('step','square_avg','grad_avg','momentum_buffer')
BAD=('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
    path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode) and not path.is_symlink() and a.st_nlink==1,'ordinary complete public input')
    raw=path.read_bytes();z=path.lstat()
    need(all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')),'stable complete public input')
    return raw
def save(path,value):
    with path.open('x') as stream:stream.write(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n')
def wire():
    spec=importlib.util.spec_from_file_location('rmsprop_normal_public_wire',HERE/'public_wire.py')
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value);return value
def options_words(options):
    return [struct.unpack('<Q',struct.pack('<d',options[k]))[0] for k in OPTIONS[:5]]+[int(options[k]) for k in OPTIONS[5:]]+[0]

def observe(binary,out,spec):
    W=wire();n=W.Session(binary,out);owned=[];held=[];held_state={};previous=None;opt=None
    row=dict(name=spec['name'],spec=spec,status='FAIL',inputs={},cycles=[],held_gradients=[],
             held_states_after_optimizer_release={},snapshot_count=0,error=None,default_dtype_trace=[])
    names=STATES;options=spec['options'];expected_mask=6|(8 if options['centered'] else 0)|(16 if options['momentum']>0 else 0)
    def keep(token):
        need(type(token) is int and token>0,'real public Tensor handle')
        if token not in owned:owned.append(token)
        return token
    def drop(token):
        need(token in owned,'one public release for each retained handle')
        n.one((41,token));owned.remove(token)
    def make(description):return keep(n.create(description))
    def snap(token):return None if not token else n.tensor(token)
    def default_dtype():
        r=n.one((60081,));need(r['value'] in (0,4) and not r['payload'],'actual scalar dtype query')
        row['default_dtype_trace'].append(r['value']);return r['value']
    def set_default(dtype):
        r=n.one((60080,dtype));need(r['value']==1 and not r['payload'],'actual scalar dtype update')
    def grad():
        r=n.one((91,p));need(not r['payload'],'whole public gradient query');g=r['value']
        if g:
            keep(g)
            if g not in held:held.append(g)
        return g
    def inventory():
        r=n.one((74,opt,0));need(r['value']==1 and len(r['payload'])==96,'one complete parameter-group record')
        words=struct.unpack('<12Q',r['payload'])
        need(words[:2]==(0,1) and list(words[2:10])==options_words(options) and words[10]>0 and words[11]==p,'exact F64 options and actual membership')
        published=n.one((75,opt,0,0));need(published['value']==p and not published['payload'],'stable public parameter handle')
        return [f'{v:016x}' for v in words[2:10]]
    def phase():
        g=grad();r=n.one((76,opt,0,0));need(len(r['payload'])==80,'all four RMSprop state slots')
        words=struct.unpack('<10Q',r['payload']);generation,mask=words[:2]
        need(generation>0 and mask in (0,expected_mask) and r['value']==int(bool(mask)),'exact lazy state mask')
        state={};tokens=[]
        for field,name in enumerate(names,1):
            inc,pub=words[2*field:2*field+2];active=bool(mask&(1<<field))
            if not active:need(inc==pub==0,'absent state has zero generation and publication')
            else:need(inc>0,'actual active state incarnation')
            if expected_mask&(1<<field):
                response=n.one((77,opt,0,0,field));token=response['value']
                need(not response['payload'] and bool(token)==active,'normal optional state publication')
                if active:
                    keep(token);tokens.append(token);need(pub in (0,token),'stable inventory publication')
                    if name in held_state:need(held_state[name]==token,'stable state Tensor across training updates')
                    else:held_state[name]=token
                    state[name]=snap(token)
                    need(state[name]['dtype']==(spec['default_scalar_dtype'] if name=='step' else 0),'parameter and scalar-state dtype roles')
        again=n.one((76,opt,0,0));need(len(again['payload'])==80,'complete post-publication inventory')
        aw=struct.unpack('<10Q',again['payload']);need(aw[:2]==words[:2],'reads preserve state mask and incarnation')
        for field,name in enumerate(names,1):
            need(aw[2*field:2*field+2]==((words[2*field],held_state[name]) if mask&(1<<field) else (0,0)),'all state publication pairs')
        parameter=snap(p);gradient=snap(g)
        storage=[n.identities[p]['storage']]+[n.identities[t]['storage'] for t in tokens]
        need(len(storage)==len(set(storage)) and len(tokens)==len(set(tokens)),'independent parameter and moment Storage')
        return dict(parameter=parameter,gradient=gradient,state_mask=mask,state=state),g
    try:
        need(n.one((53,))['value']==1,'ordinary audit before training')
        need(default_dtype()==0,'fresh public scalar dtype')
        set_default(spec['default_scalar_dtype']);need(default_dtype()==spec['default_scalar_dtype'],'declared ambient scalar dtype')
        p=make(spec['parameter']);target=make(spec['target']);weight=make(spec['weight'])
        cfg=options_words(options);group=[1,0]+[0]*8+[p]
        r=n.one((71,4,W.Payload(W.Q(cfg)),W.Payload(W.Q([1]+group))));opt=r['value']
        need(opt>0 and r['payload']==W.Q([1,1,1,0]) and spec['scalar_mode']=='wire_f64','actual RMSprop creation and F64 scalar contract')
        row['wire_config_words']=[f'{x:016x}' for x in cfg]
        row['inputs']=dict(parameter=snap(p),target=snap(target),weight=snap(weight));updates=0
        for cycle in spec['cycles']:
            need(default_dtype()==spec['default_scalar_dtype'],'stable ambient scalar setting')
            action=cycle['action'];forward=None
            if action=='none':n.one((73,opt,1))
            elif action=='zero_grad':
                need(grad()!=0,'defined gradient before zero_grad')
                n.one((73,opt,0))
            elif action=='ce':
                n.one((73,opt,1))
                loss=keep(n.one((63271,2,p,target,spec['reduction'],spec['ignore_index']&((1<<64)-1),weight,0))['value'])
                seed=make(cycle['seed']);forward=dict(loss=snap(loss),seed=snap(seed))
                opcode=cycle['backward_opcode'];r=n.one((opcode,loss,seed,0))
                if opcode==57:need(r['value']==1 and not r['payload'],'ordinary backward success')
                else:need(opcode==58 and r['value']==0 and r['payload']==W.Q([0,3,1,0]),'partial backward visits the loss, logsoftmax and required leaf')
                drop(loss);drop(seed)
            else:raise ValueError('undeclared training action')
            before,g=phase();option_inventory=inventory()
            if action=='zero_grad':need(before['gradient']['logical_hex']=='00'*24,'complete positive-zero gradient')
            r=n.one((72,opt));need(r['value']!=0 and not r['payload'],'normal public RMSprop update')
            after,g=phase();need(default_dtype()==spec['default_scalar_dtype'],'step preserves scalar setting')
            if action=='none':need(before==after and after['gradient'] is None,'None skips all parameter and state fields')
            else:
                updates+=1;step=after['state']['step'];fmt='<f' if step['dtype']==0 else '<d'
                need(step['shape']==[] and struct.unpack(fmt,bytes.fromhex(step['logical_hex']))[0]==updates,'one scalar increment per defined gradient')
            same=None if not g or previous is None else g==previous
            if g:previous=g
            row['cycles'].append(dict(index=cycle['index'],action=action,forward=forward,before_step=before,after_step=after,
                                      gradient_same_as_previous=same,option_words=option_inventory))
        row['target_after']=snap(target);row['weight_after']=snap(weight);row['held_gradients']=[snap(g) for g in held]
        n.one((73,opt,1));n.one((78,opt));opt=None
        need(default_dtype()==spec['default_scalar_dtype'],'release preserves actual scalar setting')
        row['held_states_after_optimizer_release']={name:snap(held_state[name]) for field,name in enumerate(names,1) if expected_mask&(1<<field)}
        need(len(held)==3 and updates==spec['expected_updates']==5,'three real backward gradients and five updates')
        need(n.snapshots==spec['expected_snapshot_count'],'all declared snapshots')
        for token in list(reversed(owned)):drop(token)
        set_default(0);need(n.one((53,))['value']==1,'ordinary audit after all public and optimizer releases')
        row.update(status='PASS_PUBLIC_NATIVE_OBSERVATION',updates=updates,normal_public_releases_complete=True)
    except BaseException:row['error']=traceback.format_exc()
    finally:
        if opt is not None:
            try:n.one((73,opt,1));n.one((78,opt));opt=None
            except BaseException:row.setdefault('cleanup_errors',[]).append(traceback.format_exc())
        for token in list(reversed(owned)):
            try:drop(token)
            except BaseException:row.setdefault('cleanup_errors',[]).append(traceback.format_exc());break
        try:terminal=n.finish();row['transport']=terminal
        except BaseException:row['finish_error']=traceback.format_exc();row['status']='FAIL'
        if row.get('cleanup_errors'):row['status']='FAIL'
        row.update(snapshots=n.snapshots,snapshot_count=n.snapshots,frames=len(n.rows),only_public_protocol_used=True,process_memory_accessed=False)
        save(Path(out)/'report.json',row)
    return row

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--build-output',type=Path,required=True);p.add_argument('--cases',type=Path,required=True)
    p.add_argument('--cases-sha256',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated checked native observer')
    a.output.mkdir(parents=True,exist_ok=False);inputs={}
    def admit(path,want=None):
        raw=read(path);actual=pin(raw)
        if want is not None:need(actual==want,'complete exact native admission '+str(path))
        inputs[str(Path(path).resolve())]=actual;return raw
    resource_raw=admit(a.build_output/'report.json');resource=json.loads(resource_raw)
    pair_raw=admit(a.build_output/'build/report.json',resource['paired_report']);pair=json.loads(pair_raw)
    need(resource['status']=='PASS_RESOURCE_OBSERVED_PAIRED_PUBLIC_RUNTIME_BUILD_ONLY' and resource['source']==SOURCE and
         resource['native']==NATIVE and resource['whole_3595_runtime_built'] and resource['all_original_resource_limits_preserved'] and
         resource['all_inputs_unchanged'],'exact complete production resource build')
    need(pair['status']=='PASS_PAIRED_COMPLETE_PUBLIC_RUNTIME_BUILD_ONLY' and pair['functions']==3595 and pair['units']==31 and
         pair['source']==SOURCE and pair['native']==NATIVE and pair['complete_products_identical'] and pair['inputs_unchanged'] and
         pair['native_limits_unchanged'],'whole paired production evidence')
    proof=json.loads(admit(a.build_output/'build/source/source-admission.json'))
    need(proof['source']==SOURCE and proof['functions']==3595 and proof['all_inputs_unchanged'] and
         proof['proof']['complete_parent_byte_inverses']==dict(joint3471=True,weighted3483=True,rmsprop3583=True) and
         proof['proof']['complete_weighted_3483_implementation_preserved'] and
         proof['proof']['complete_RMSprop_3583_implementation_preserved'] and
         proof['proof']['unchanged_shared_functions']==3464 and proof['proof']['all_original_SSA_checks'] and
         proof['proof']['original_call_ABI_and_DAG'],'exact whole combined production source proof')
    maps=[]
    for name in ('native-first','native-second'):
        directory=a.build_output/'build'/name
        build_raw=admit(directory/'build.json',pair['builds'][name]['report']);build=json.loads(build_raw)
        admit(directory/'runtime.hepta',SOURCE);admit(directory/'heptatorch',NATIVE)
        need(build['status']=='PASS_NATIVE_BUILD_ONLY' and build['source_sha256']==SOURCE['sha256'] and build['native_sha256']==NATIVE['sha256'] and
             build['functions']==3595 and build['units_planned']==31 and not build['objects_reused'] and build['all_inputs_unchanged'],
             'complete independently fresh native build')
        need(build['limits']['image_bytes']==16777216 and build['limits']['objects']==64 and build['limits']['instructions']==8192 and
             build['limits']['functions']==256 and build['limits']['stack_bytes']==8388608,'unchanged native source and image budgets')
        maps.append(json.loads(admit(a.build_output/'build'/(name+'-products.json'))))
    need(maps[0]==maps[1] and len(maps[0])==100 and maps[0]['heptatorch']['sha256']==NATIVE['sha256'],'all 100 paired product identities')
    for phase in pair['processes']:
        terminal=phase['terminal']
        need(terminal['started'] and terminal['exit_code']==0 and terminal['stdout_EOF'] and terminal['stderr_EOF'] and
             terminal['stderr_bytes']==0 and terminal['timeout_seconds']==1200 and not any(terminal.get(k) for k in BAD),
             'all unchanged build phase terminal predicates')
    cases_raw=admit(a.cases);need(pin(cases_raw)['sha256']==a.cases_sha256,'whole frozen public plan')
    plan=json.loads(cases_raw);need(plan['case_count']==48 and len(plan['cases'])==48 and plan['cycles']==384 and plan['expected_snapshot_count']==3936,'all finite normal public cases')
    admit(HERE/'public_wire.py');admit(Path(__file__))
    rows=[];binary=a.build_output/'build/native-first/heptatorch'
    for index,spec in enumerate(plan['cases']):
        row=observe(binary,a.output/f'{index:02d}',spec);rows.append(row)
        print(json.dumps(dict(index=index,name=spec['name'],status=row['status'],snapshots=row['snapshots'],frames=row['frames'])),flush=True)
    for path,want in inputs.items():need(pin(read(path))==want,'all complete production and observer inputs unchanged')
    failures=[r['name'] for r in rows if r['status']!='PASS_PUBLIC_NATIVE_OBSERVATION']
    report=dict(schema='heptatorch.weighted-ce-rmsprop3595.public-native-observation.v1',
        status='PASS_ALL_PUBLIC_NATIVE_OBSERVATIONS' if not failures else 'FAIL_PUBLIC_NATIVE',cases=48,cycles=384,
        snapshots=sum(r['snapshots'] for r in rows),frames=sum(r['frames'] for r in rows),rows=rows,failed_cases=failures,
        inputs=inputs,cases_file=pin(cases_raw),source=SOURCE,native=NATIVE,paired_build_report=pin(pair_raw),resource_build_report=pin(resource_raw),
        only_public_protocol_used=True,process_memory_accessed=False,host_expected_numeric_values_computed=False,
        HIA_native_executed=True,Torch_executed=False,independent_reference_join=False,whole_PyTorch_rewrite_complete=False)
    save(a.output/'report.json',report)
    print(json.dumps({k:report[k] for k in ('status','cases','cycles','snapshots','frames','failed_cases')}),flush=True)
    return int(bool(failures))

if __name__=='__main__':raise SystemExit(main())
