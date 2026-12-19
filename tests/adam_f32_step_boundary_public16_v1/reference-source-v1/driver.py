#!/usr/bin/env python3
"""Independent fixed-PyTorch default-dtype Adam-family traces, called only after original provenance."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import struct
import traceback

os.environ['ATEN_CPU_CAPABILITY']='avx2'

OPTIONS=('lr','beta1','beta2','eps','weight_decay','amsgrad','maximize')
STATES=('step','exp_avg','exp_avg_sq','max_exp_avg_sq')
FIELDS=('dtype','element_size','shape','strides','numel','storage_bytes','storage_offset',
        'version','requires_grad','is_leaf','is_view','retains_grad','logical_hex','storage_hex')
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def option_words(options):
    options=dict(options)
    options['beta1'],options['beta2']=options.pop('betas')
    words=[struct.unpack('<Q',struct.pack('<d',options[k]))[0] for k in OPTIONS[:5]]
    words += [int(options[k]) for k in OPTIONS[5:]]+[0]
    return [f'{v:016x}' for v in words]
def tensor(torch,values,shape,requires=False,dtype=0):
    need(dtype in (0,4),'declared F32/F64 parameter or gradient dtype')
    return torch.tensor(values,dtype={0:torch.float32,4:torch.float64}[dtype]).reshape(shape).requires_grad_(requires)
def execute(torch,spec):
    torch.set_default_dtype(torch.float32)
    default_dtype_trace=[]
    def default_dtype():
        value={torch.float32:0,torch.float64:4}[torch.get_default_dtype()]
        default_dtype_trace.append(value);return value
    need(default_dtype()==0,'fresh reference default scalar dtype')
    target=spec.get('default_scalar_dtype',0)
    if target:torch.set_default_dtype({0:torch.float32,4:torch.float64}[target])
    need(default_dtype()==target,'actual reference initial scalar dtype setting')
    params=[tensor(torch,p['values'],p['shape'],p['requires'],p['dtype']) for p in spec['parameters']]
    groups=[];snapshots=0;held_gradients=[];held_states={};events=[]
    def torch_options(options):
        actual=dict(options)
        actual['betas']=(actual.pop('beta1'),actual.pop('beta2'))
        return actual
    def group(g):
        merged=dict(spec['defaults'],**g['overrides'])
        return dict(params=[params[i] for i in g['params']],**torch_options(merged))
    for g in spec['initial_groups']:groups.append(g)
    need(spec['optimizer'] in ('Adam','AdamW') and spec['algorithm']=={'Adam':1,'AdamW':2}[spec['optimizer']],'declared actual Adam family')
    optimizer=getattr(torch.optim,spec['optimizer'])
    opt=optimizer([group(g) for g in groups],**torch_options(spec['defaults']),foreach=False,fused=False,capturable=False,differentiable=False)
    def keep_grad(g):
        if g is not None and all(g is not x for x in held_gradients):held_gradients.append(g)
    def snapshot(t):
        nonlocal snapshots
        if t is None:return None
        need(t.dtype in (torch.float32,torch.float64) and t.device.type=='cpu' and bool(torch.isfinite(t).all()),'finite actual CPU F32/F64 parameter, gradient, or optimizer state')
        snapshots+=1
        raw=bytes(t.detach().reshape(-1).view(torch.uint8).tolist())
        value=dict(dtype={torch.float32:0,torch.float64:4}[t.dtype],element_size=t.element_size(),shape=list(t.shape),strides=list(t.stride()),numel=t.numel(),
            storage_bytes=t.untyped_storage().nbytes(),storage_offset=t.storage_offset(),version=t._version,
            requires_grad=t.requires_grad,is_leaf=t.is_leaf,is_view=t._is_view(),retains_grad=t.retains_grad,logical_hex=raw.hex(),
            storage_hex=bytes(t.untyped_storage()).hex())
        need(set(value)==set(FIELDS),'all declared reference snapshot fields')
        return value
    def inventory():
        rows=[]
        for actual,declared in zip(opt.param_groups,groups,strict=True):
            need(len(actual['params'])==len(declared['params']) and all(actual['params'][j] is params[i]
                 for j,i in enumerate(declared['params'])),'actual reference group membership')
            rows.append(dict(params=list(declared['params']),option_words=option_words(actual)))
        return rows
    def phase():
        rows=[]
        for index,p in enumerate(params):
            keep_grad(p.grad);state=opt.state.get(p,{})
            need(set(state).issubset(STATES),'only actual default-dtype Adam-family state entries')
            state_rows={};mask=0
            for field,name in enumerate(STATES,1):
                if name in state:
                    mask|=1<<field;t=state[name]
                    key=f'{index}:{name}'
                    if key in held_states:need(held_states[key] is t,'reference state object remains stable')
                    else:held_states[key]=t
                    state_rows[name]=snapshot(t)
                    if name=='step':
                        need(state_rows[name]['dtype']==spec['expected_state_creation_dtypes'][index] and state_rows[name]['shape']==[] and state_rows[name]['numel']==1,'actual lazy step dtype remains its creation dtype')
                    else:need(state_rows[name]['dtype']==spec['parameters'][index]['dtype'],'moment dtype follows its explicit parameter independently of the scalar step')
            rows.append(dict(parameter=snapshot(p),gradient=snapshot(p.grad),state_mask=mask,state=state_rows))
        return rows
    initial=dict(groups=inventory(),parameters=phase())
    need(all(row['state_mask']==0 and row['state']=={} for row in initial['parameters']),
         'construction and state queries do not initialize any lazy state')
    for index,cycle in enumerate(spec['cycles']):
        if 'default_scalar_dtype' in cycle:
            torch.set_default_dtype({0:torch.float32,4:torch.float64}[cycle['default_scalar_dtype']])
        default_dtype()
        for g in cycle.get('add_groups',[]):
            opt.add_param_group(group(g));groups.append(g)
        action=cycle['action']
        if action=='none':opt.zero_grad(set_to_none=True)
        elif action=='zero':opt.zero_grad(set_to_none=False)
        elif action=='set':
            for p,g,description in zip(params,cycle['gradients'],spec['parameters'],strict=True):
                p.grad=None if g is None else tensor(torch,g,description['shape'],dtype=description['dtype'])
        elif action!='reuse':raise ValueError('undeclared normal action')
        state_fills=[]
        for fill in cycle.get('public_step_fills',[]):
            need(set(fill)=={'parameter','value'} and type(fill['parameter']) is int and type(fill['value']) is int,
                 'declared public step fill uses an integer parameter and value')
            position=fill['parameter'];value=fill['value']
            need(0<=position<len(params) and 0<=value<=2**32 and struct.unpack('<f',struct.pack('<f',float(value)))[0]==value,
                 'exact representable public F32 step input')
            state=opt.state.get(params[position],{})
            need('step' in state,'public fill requires an already initialized step')
            step=state['step'];held_key=f'{position}:step'
            need(step.dtype==torch.float32 and step.device.type=='cpu' and list(step.shape)==[] and
                 held_key in held_states and held_states[held_key] is step,
                 'public fill preserves the held scalar F32 state object')
            fill_before=snapshot(step)
            with torch.no_grad():returned=step.fill_(value)
            fill_after=snapshot(step)
            need(returned is step and opt.state[params[position]]['step'] is step and held_states[held_key] is step,
                 'public fill retains every state identity')
            need(fill_after['version']==fill_before['version']+1 and
                 fill_after['logical_hex']==fill_after['storage_hex']==struct.pack('<f',float(value)).hex() and
                 {k:v for k,v in fill_after.items() if k not in ('version','logical_hex','storage_hex')}==
                 {k:v for k,v in fill_before.items() if k not in ('version','logical_hex','storage_hex')},
                 'one public fill version increment and all other metadata unchanged')
            state_fills.append(dict(parameter=position,value=value,before=fill_before,after=fill_after))
        before=phase();group_rows=inventory();opt.step();after=phase();default_dtype()
        if action=='none':need(before==after,'reference None skips every parameter and state field')
        events.append(dict(index=index,action=action,groups=group_rows,before=before,after=after,state_fills=state_fills))
    final_gradients=[snapshot(g) for g in held_gradients]
    opt.zero_grad(set_to_none=True)
    del opt
    default_dtype()
    released_states={name:snapshot(t) for name,t in held_states.items()}
    need(snapshots==spec['expected_snapshot_count'] and len(held_gradients)==spec['expected_held_gradients'] and
         len(held_states)==spec['expected_held_states'],'all declared ordinary observations retained')
    return dict(name=spec['name'],spec=spec,initial=initial,cycles=events,held_gradients=final_gradients,
        held_states_after_optimizer_release=released_states,snapshots=snapshots,snapshot_count=snapshots,
        status='PASS_COMPLETE_REFERENCE_OBSERVATION',default_dtype_trace=default_dtype_trace)
