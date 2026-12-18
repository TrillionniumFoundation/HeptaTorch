#!/usr/bin/env python3
"""Freeze finite, normal public RMSprop trajectories and group transitions."""
from pathlib import Path
import copy
import hashlib
import json
import math

HERE=Path(__file__).resolve().parent
def parameter(values,shape=None):
    return dict(dtype=0,shape=[len(values)] if shape is None else shape,values=values,requires=True)
def one(name,options,values,cycles,shape=None):
    return dict(name=name,defaults=copy.deepcopy(options),parameters=[parameter(values,shape)],
                initial_groups=[dict(params=[0],overrides={})],cycles=cycles)
def main():
    raw=(HERE/'parent-math-cases.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='0921907c416db77e70e2ecb23f974db9160cc0b0fbc8646cb1789854e289b18f'
    parent=json.loads(raw);cases=[];excluded=[]
    for spec in parent['cases']:
        if spec['step_f64']:
            excluded.append(dict(name=spec['name'],reason='Public profile uses the existing default F32 scalar step; the separate 26-case math qualification retains this F64 scalar case unchanged.'))
            continue
        cycles=[dict(action='none') if g is None else dict(action='set',gradients=[g]) for g in spec['gradients']]
        row=one(spec['name'],spec['options'],spec['initial'],cycles)
        row['unchanged_math_case']=spec['name'];cases.append(row)
    base=copy.deepcopy(parent['cases'][0]['options'])
    opt=dict(base,centered=True,momentum=0.75,weight_decay=0.125,maximize=True)
    cases.append(one('public_zero_grad_and_reuse',opt,[1.0,-2.0,0.125,0.75],[
        dict(action='none'),dict(action='zero'),
        dict(action='set',gradients=[[0.25,-0.5,0.0,2.0]]),
        dict(action='reuse'),dict(action='zero'),dict(action='none'),
        dict(action='set',gradients=[[-0.3,0.7,0.125,-0.0]]),dict(action='zero')]))
    cases.append(one('public_scalar_parameter',dict(base,centered=True,momentum=0.5,alpha=0.99),[0.7],[
        dict(action='none'),dict(action='set',gradients=[[0.3]]),dict(action='zero'),
        dict(action='set',gradients=[[-0.1]]),dict(action='none')],shape=[]))
    cases.append(one('public_contiguous_matrix',dict(base,centered=True,momentum=0.8,weight_decay=0.01),
        [0.1,-0.7,1.3,0.9],[dict(action='set',gradients=[[0.2,-0.3,1.1,-0.5]]),
        dict(action='zero'),dict(action='none'),dict(action='set',gradients=[[-0.8,0.17,0.4,0.2]])],shape=[2,2]))
    grouped=dict(name='public_four_independent_masks_and_add_group',defaults=base,
        parameters=[parameter([0.7,-0.3]),parameter([1.0,-0.5]),parameter([0.2,-0.8]),parameter([0.4],[])],
        initial_groups=[dict(params=[0],overrides={}),
                        dict(params=[1],overrides=dict(centered=True,lr=0.01)),
                        dict(params=[2],overrides=dict(momentum=0.6,weight_decay=0.125,maximize=True))],
        cycles=[dict(action='none'),
            dict(action='set',gradients=[[0.25,-0.5],[0.2,-0.3],[-0.4,0.125],None]),
            dict(action='set',add_groups=[dict(params=[3],overrides=dict(centered=True,momentum=1e-50,alpha=0.99,lr=0.003,eps=0.125))],
                 gradients=[[-0.1,0.2],[0.4,-0.2],[0.0,0.0],[0.3]]),
            dict(action='zero'),dict(action='none'),
            dict(action='set',gradients=[[0.1,0.0],None,[0.0,-0.2],[-0.1]]),dict(action='reuse')])
    cases.append(grouped)
    assert len(cases)==29 and len(excluded)==1
    for case in cases:
        for p in case['parameters']:
            assert len(p['shape'])<=4 and math.prod(p['shape'])==len(p['values'])
            assert all(math.isfinite(x) for x in p['values'])
        for cycle in case['cycles']:
            if cycle['action']=='set':
                assert len(cycle['gradients'])==len(case['parameters'])
                for p,g in zip(case['parameters'],cycle['gradients'],strict=True):
                    if g is not None:assert len(g)==len(p['values']) and all(math.isfinite(x) for x in g)
    result=dict(schema='heptatorch.owned-rmsprop-f32.public-finite-cases.v1',device='CPU',dtype='F32',
        scalar_step_dtype='F32',foreach=False,capturable=False,differentiable=False,cpu_capability='avx2',
        original_math_plan=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),cases=26,unchanged=True),
        inherited_public_compatible_cases=25,math_cases_outside_public_profile=excluded,
        cases=cases,case_count=len(cases),cycles=sum(len(c['cycles']) for c in cases),
        comparison='Every declared public snapshot field and every tensor byte, with zero tolerance')
    (HERE/'cases.json').write_text(json.dumps(result,indent=2,sort_keys=True,allow_nan=False)+'\n')
    print(json.dumps(dict(cases=result['case_count'],cycles=result['cycles'],bytes=(HERE/'cases.json').stat().st_size)))

if __name__=='__main__':main()
