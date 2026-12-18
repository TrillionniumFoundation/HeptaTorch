#!/usr/bin/env python3
"""Preserve all 29 public cases and add the F64 step and dtype-transition cases."""
import copy
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def main():
    prior_raw=(HERE/'parent-public-cases.json').read_bytes();math_raw=(HERE/'parent-math-cases.json').read_bytes()
    assert pin(prior_raw)==dict(bytes=43474,sha256='dbb035c6b4ea01abd78adfd2e7d5bb1c1eb1f10a9cb6145e41c04ab8865268a2')
    assert pin(math_raw)==dict(bytes=18594,sha256='0921907c416db77e70e2ecb23f974db9160cc0b0fbc8646cb1789854e289b18f')
    prior=json.loads(prior_raw);math=json.loads(math_raw);cases=copy.deepcopy(prior['cases'])
    wide=[c for c in math['cases'] if c['step_f64']];assert len(wide)==1;wide=wide[0]
    cases.append(dict(name=wide['name'],defaults=copy.deepcopy(wide['options']),
        parameters=[dict(dtype=0,shape=[len(wide['initial'])],values=copy.deepcopy(wide['initial']),requires=True)],
        initial_groups=[dict(params=[0],overrides={})],
        cycles=[dict(action='none') if g is None else dict(action='set',gradients=[copy.deepcopy(g)]) for g in wide['gradients']],
        default_scalar_dtype=4,unchanged_math_case=wide['name']))
    options=dict(wide['options'],alpha=0.99,weight_decay=0.125,maximize=True)
    cases.append(dict(name='public_default_scalar_switch_keeps_initialized_state_dtype',defaults=options,
        parameters=[dict(dtype=0,shape=[2],values=[0.7,-0.3],requires=True),
                    dict(dtype=0,shape=[2],values=[1.0,-0.5],requires=True),
                    dict(dtype=0,shape=[],values=[0.2],requires=True)],
        initial_groups=[dict(params=[0,1,2],overrides={})],
        cycles=[dict(action='set',gradients=[[0.25,-0.5],None,None]),
                dict(action='set',default_scalar_dtype=4,gradients=[[-0.1,0.2],[0.4,-0.2],None]),
                dict(action='set',default_scalar_dtype=0,gradients=[None,[0.0,0.0],[0.3]]),
                dict(action='none',default_scalar_dtype=4),
                dict(action='zero'),
                dict(action='set',default_scalar_dtype=0,gradients=[[0.1,-0.3],[0.0,0.0],None])]))
    assert cases[:29]==prior['cases'] and len(cases)==31
    result=dict(schema='heptatorch.owned-rmsprop-default-scalar.public-finite-cases.v1',device='CPU',dtype='F32',
        scalar_step_dtypes=['F32','F64'],default_dtype_codes=dict(F32=0,F64=4),
        setting_scope='RMSprop lazy scalar state only; other factories and optimizers are not extended.',
        complete_torch_set_default_dtype_coverage=False,foreach=False,capturable=False,differentiable=False,
        cpu_capability='avx2',original_public_plan=dict(**pin(prior_raw),cases=29,unchanged=True),
        original_math_plan=dict(**pin(math_raw),cases=26,unchanged=True),
        inherited_public_cases=29,restored_public_F64_math_case=wide['name'],
        cases=cases,case_count=31,cycles=sum(len(c['cycles']) for c in cases),
        comparison='All twelve public tensor fields and every F32/F64 logical byte, with zero tolerance; all prior 29 observations unchanged.')
    assert result['cycles']==154
    raw=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n').encode();(HERE/'cases.json').write_bytes(raw)
    print(json.dumps(dict(cases=31,cycles=154,cases_file=pin(raw))))
if __name__=='__main__':main()
