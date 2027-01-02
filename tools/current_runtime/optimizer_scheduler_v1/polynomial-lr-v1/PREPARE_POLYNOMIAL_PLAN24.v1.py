#!/usr/bin/env python3
"""Declare ordinary PolynomialLR cases before either actual reference or HIA."""
import hashlib,json,struct
from pathlib import Path
R=Path(__file__).resolve().parent;O=R/'reference-controls-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def s(v):
    if type(v)is bool:return dict(type='bool',value=v)
    if type(v)is int:return dict(type='int',value=str(v))
    return dict(type='float',bits=struct.pack('<d',v).hex())
def a(name,**kw):return dict(action=name,**kw)
def main():
    assert not O.exists();O.mkdir()
    p=dict(schema='heptatorch.polynomiallr.twenty-four.plan.v1',ordinary_public_API_only=True,original14_limits_unchanged=True,numeric_multiply_divide_power_and_counters_are_native_HIA=True,optimizer_dtype='float64',initial_parameter=[2.,-3.],gradient=[.5,-.25],cases=[],power_cases=[],scope=dict(rates='binary64/signed64 integer/bool',epochs='signed64',complex_learning_rates=False,Tensor_learning_rates=False,unbounded_integer_learning_rates=False))
    def add(label,power,iters,actions,lrs=(.25,),last_epoch=-1,initial=None):
        p['cases'].append(dict(case=len(p['cases']),label=label,optimizer='SGD',scheduler='PolynomialLR',power=s(power),total_iters=s(iters),lrs=[s(v)for v in lrs],initial_lrs=None if initial is None else[s(v)for v in initial],last_epoch=last_epoch,actions=actions))
    add('default-chain-boundary-and-complete-state',1.0,5,[a('get_lr')]+[a('optimizer_then_scheduler')for _ in range(6)]+[a('save'),a('get_lr'),a('load')],lrs=(.37,))
    add('fractional-power-closed-epochs-and-two-groups',.9,7,[a('optimizer')]+[a('scheduler',epoch=e)for e in(-2,0,1,6,7,9)]+[a('optimizer'),a('save'),a('load')],lrs=(.37,.125))
    add('integer-power-and-integer-bool-rate-types',2,3,[a('get_lr')]+[a('optimizer_then_scheduler')for _ in range(4)]+[a('scheduler',epoch=0),a('save'),a('load')],lrs=(2,True))
    add('square-root-power-chain-and-closed-form',.5,5,[a('get_lr'),a('optimizer_then_scheduler'),a('optimizer_then_scheduler'),a('scheduler',epoch=3),a('optimizer'),a('scheduler',epoch=5),a('scheduler',epoch=6),a('save'),a('load')],lrs=(.37,))
    add('negative-power-zero-endpoint-error-and-atomic-state',-1,3,[a('optimizer_then_scheduler'),a('optimizer_then_scheduler'),a('scheduler'),a('get_lr'),a('save'),a('scheduler',epoch=0),a('optimizer'),a('load'),a('get_lr')],lrs=(.125,2))
    add('zero-power-zero-base-and-float-result-types',0,3,[a('get_lr')]+[a('optimizer_then_scheduler')for _ in range(4)]+[a('scheduler',epoch=3),a('save'),a('load')],lrs=(True,2,.125))
    add('boolean-false-power-zero-base',False,1,[a('get_lr'),a('optimizer_then_scheduler'),a('scheduler',epoch=1),a('optimizer'),a('save'),a('load')],lrs=(2,))
    add('boolean-true-power-negative-zero-rate',True,2,[a('get_lr'),a('optimizer_then_scheduler'),a('optimizer_then_scheduler'),a('scheduler',epoch=0),a('optimizer'),a('save'),a('load')],lrs=(True,-0.0))
    add('zero-total-initial-chain-short-circuit-versus-closed-error',1,0,[a('get_lr'),a('optimizer_then_scheduler'),a('scheduler',epoch=0),a('save'),a('set_total_iters',value=s(2)),a('scheduler',epoch=1),a('optimizer'),a('load')],lrs=(2,.25))
    add('negative-total-resume-and-negative-rate-consumption',1,-2,[a('get_lr'),a('optimizer_then_scheduler'),a('scheduler',epoch=-3),a('optimizer'),a('scheduler',epoch=-2),a('save'),a('load')],lrs=(.125,),last_epoch=-2,initial=(.5,))
    add('fractional-total-crossing-and-closed-minimum',1.5,2.5,[a('get_lr')]+[a('optimizer_then_scheduler')for _ in range(4)]+[a('scheduler',epoch=2),a('scheduler',epoch=3),a('optimizer'),a('save'),a('load')],lrs=(.37,))
    add('empty-groups-factor-before-chain-loop-and-empty-closed-list',1,0,[a('optimizer'),a('clear_groups'),a('get_lr'),a('scheduler',epoch=0),a('get_lr'),a('scheduler'),a('save'),a('load')],lrs=(2,))
    add('boolean-total-exact-ratio-and-endpoint',1,True,[a('get_lr'),a('optimizer_then_scheduler'),a('get_lr'),a('optimizer_then_scheduler'),a('scheduler',epoch=0),a('save'),a('load')],lrs=(True,2))
    add('nan-total-ordered-minimum-and-nan-rate-bits',1,float('nan'),[a('get_lr'),a('scheduler'),a('scheduler',epoch=3),a('save'),a('load')])
    add('infinite-total-finite-epochs-and-integer-rate-transition',1,float('inf'),[a('get_lr'),a('optimizer_then_scheduler'),a('scheduler',epoch=5),a('optimizer'),a('save'),a('load')],lrs=(2,.37))
    add('nan-power-unit-base-and-other-base',float('nan'),3,[a('get_lr'),a('scheduler'),a('scheduler',epoch=0),a('get_lr'),a('save'),a('load')])
    add('positive-infinite-power-unit-zero-and-above-one-base',float('inf'),3,[a('get_lr'),a('scheduler'),a('scheduler',epoch=-1),a('scheduler',epoch=3),a('save'),a('load')])
    add('negative-infinite-power-zero-base-order',float('-inf'),3,[a('get_lr'),a('scheduler'),a('scheduler',epoch=3),a('scheduler',epoch=-1),a('save'),a('load')])
    add('resume-current-versus-base-with-positive-last-epoch',2,5,[a('get_lr'),a('optimizer_then_scheduler'),a('scheduler',epoch=0),a('optimizer'),a('save'),a('scheduler'),a('load')],lrs=(.13,2),last_epoch=2,initial=(.5,.125))
    add('resume-without-initial-rate-original-error',1,5,[],last_epoch=4)
    add('warning-as-error-counter-and-epoch-order',1,5,[a('scheduler',warnings_error=True),a('optimizer'),a('scheduler',epoch=3,warnings_error=True),a('scheduler',epoch=3),a('replace_step'),a('scheduler'),a('get_lr')])
    add('multiple-groups-external-current-rate-and-added-group-order',1.5,4,[a('optimizer'),a('set_lr',group=1,value=s(.7)),a('get_lr'),a('scheduler'),a('add_group',lr=s(.75)),a('optimizer_then_scheduler'),a('save'),a('optimizer_then_scheduler'),a('load')],lrs=(.125,2,.75))
    add('two-polynomial-schedulers-one-optimizer',2,4,[a('optimizer'),a('second_scheduler',power=s(.5),total_iters=s(3)),a('optimizer_then_both'),a('optimizer_then_both'),a('save'),a('optimizer_then_both'),a('load'),a('get_lr')])
    add('save-load-power-total-and-dictionary-key-order',.9,5,[a('save'),a('set_power',value=s(2)),a('set_total_iters',value=s(2)),a('optimizer_then_scheduler'),a('optimizer_then_scheduler'),a('load'),a('get_lr'),a('optimizer_then_scheduler')],lrs=(.37,2,True))
    assert len(p['cases'])==24;p['expected_stages']=sum(1+len(x['actions'])for x in p['cases'])
    raw=enc(p)
    with(O/'PLAN24.json').open('xb')as f:assert f.write(raw)==len(raw)
    assert(O/'PLAN24.json').read_bytes()==raw
    print(json.dumps(dict(status='PASS_PREPARED_ONLY',cases=24,stages=p['expected_stages'],plan=pin(raw)),sort_keys=True))
if __name__=='__main__':main()
