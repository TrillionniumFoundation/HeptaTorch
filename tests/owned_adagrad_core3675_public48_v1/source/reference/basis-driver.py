#!/usr/bin/env python3
"""Independent fixed-PyTorch normal public RMSprop observer; no HIA import."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import struct
import traceback

os.environ['ATEN_CPU_CAPABILITY']='avx2'
import torch

OPTIONS=('lr','alpha','eps','weight_decay','momentum','centered','maximize')
STATES=('step','square_avg','grad_avg','momentum_buffer')
FIELDS=('dtype','element_size','shape','strides','numel','storage_bytes','storage_offset',
        'version','requires_grad','is_leaf','retains_grad','logical_hex')
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def option_words(options):
    words=[struct.unpack('<Q',struct.pack('<d',options[k]))[0] for k in OPTIONS[:5]]
    words += [int(options[k]) for k in OPTIONS[5:]]+[0]
    return [f'{v:016x}' for v in words]
def tensor(values,shape,requires=False,dtype=0):
    need(dtype in (0,4),'declared F32/F64 parameter or gradient dtype')
    return torch.tensor(values,dtype={0:torch.float32,4:torch.float64}[dtype]).reshape(shape).requires_grad_(requires)
def observe(spec):
    torch.set_default_dtype(torch.float32)
    default_dtype_trace=[]
    def default_dtype():
        value={torch.float32:0,torch.float64:4}[torch.get_default_dtype()]
        default_dtype_trace.append(value);return value
    need(default_dtype()==0,'fresh reference default scalar dtype')
    target=spec.get('default_scalar_dtype',0)
    if target:torch.set_default_dtype({0:torch.float32,4:torch.float64}[target])
    need(default_dtype()==target,'actual reference initial scalar dtype setting')
    params=[tensor(p['values'],p['shape'],p['requires'],p['dtype']) for p in spec['parameters']]
    groups=[];snapshots=0;held_gradients=[];held_states={};events=[]
    def group(g):return dict(params=[params[i] for i in g['params']],**g['overrides'])
    for g in spec['initial_groups']:groups.append(g)
    opt=torch.optim.RMSprop([group(g) for g in groups],**spec['defaults'],foreach=False,capturable=False,differentiable=False)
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
            requires_grad=t.requires_grad,is_leaf=t.is_leaf,retains_grad=t.retains_grad,logical_hex=raw.hex())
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
            need(set(state).issubset(STATES),'only actual RMSprop state entries')
            state_rows={};mask=0
            for field,name in enumerate(STATES,1):
                if name in state:
                    mask|=1<<field;t=state[name]
                    key=f'{index}:{name}'
                    if key in held_states:need(held_states[key] is t,'reference state object remains stable')
                    else:held_states[key]=t
                    state_rows[name]=snapshot(t)
            rows.append(dict(parameter=snapshot(p),gradient=snapshot(p.grad),state_mask=mask,state=state_rows))
        return rows
    initial=dict(groups=inventory(),parameters=phase())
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
                p.grad=None if g is None else tensor(g,description['shape'],dtype=description['dtype'])
        elif action!='reuse':raise ValueError('undeclared normal action')
        before=phase();group_rows=inventory();opt.step();after=phase();default_dtype()
        if action=='none':need(before==after,'reference None skips every parameter and state field')
        events.append(dict(index=index,action=action,groups=group_rows,before=before,after=after))
    final_gradients=[snapshot(g) for g in held_gradients]
    opt.zero_grad(set_to_none=True)
    del opt
    default_dtype()
    released_states={name:snapshot(t) for name,t in held_states.items()}
    return dict(name=spec['name'],initial=initial,cycles=events,held_gradients=final_gradients,
        held_states_after_optimizer_release=released_states,snapshots=snapshots,status='PASS_FIXED_PUBLIC_REFERENCE_OBSERVATION',default_dtype_trace=default_dtype_trace)

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--cases',type=Path,required=True);p.add_argument('--cases-sha256',required=True)
    p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.set_default_dtype(torch.float32)
    need(torch.__version__=='2.15.0+cpu' and torch.version.git_version=='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e',
         'exact fixed reference wheel, separately identified from the inventory commit')
    raw=a.cases.read_bytes();need(pin(raw)['sha256']==a.cases_sha256,'whole frozen public input plan')
    plan=json.loads(raw);need(plan['case_count']==63 and len(plan['cases'])==63 and plan['cycles']==314,'all public cases retained')
    rows=[];failures=[]
    for spec in plan['cases']:
        try:row=observe(spec)
        except BaseException:row=dict(name=spec['name'],status='FAIL',error=traceback.format_exc(),snapshots=0);failures.append(spec['name'])
        rows.append(row);print(json.dumps(dict(name=row['name'],status=row['status'],snapshots=row['snapshots'])),flush=True)
    report=dict(schema='heptatorch.owned-rmsprop-parameter-f64.fixed-public-reference.v1',
        status='PASS_ALL_FIXED_PUBLIC_REFERENCE_OBSERVATIONS' if not failures else 'FAIL_PUBLIC_REFERENCE',
        cases=63,cycles=plan['cycles'],snapshots=sum(x['snapshots'] for x in rows),rows=rows,failed_cases=failures,
        cases_file=pin(raw),producer=pin(Path(__file__).read_bytes()),
        torch_version=torch.__version__,torch_build=torch.version.git_version,inventory_commit='31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457',
        cpu_capability=os.environ['ATEN_CPU_CAPABILITY'],threads=torch.get_num_threads(),fields=list(FIELDS),
        HIA_native_executed=False,host_expected_values_computed=False,whole_PyTorch_rewrite_complete=False)
    with a.output.open('x') as f:f.write(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n')
    need(not failures,'all actual reference cases succeeded')

if __name__=='__main__':main()
