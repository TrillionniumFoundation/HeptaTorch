#!/usr/bin/env python3
"""Freeze ordinary ConstantLR API cases before either reference or HIA execution."""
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
    p=dict(schema='heptatorch.constantlr.twenty-four.plan.v1',ordinary_public_API_only=True,
        original14_limits_unchanged=True,numeric_multiply_divide_add_and_counters_are_native_HIA=True,
        optimizer_dtype='float64',initial_parameter=[2.,-3.],gradient=[.5,-.25],cases=[],power_cases=[])
    def add(label,factor,iters,actions,lrs=(.25,),last_epoch=-1,initial=None):
        p['cases'].append(dict(case=len(p['cases']),label=label,optimizer='SGD',scheduler='ConstantLR',
            factor=s(factor),total_iters=s(iters),lrs=[s(v)for v in lrs],
            initial_lrs=None if initial is None else[s(v)for v in initial],last_epoch=last_epoch,actions=actions))
    add('default-direct-reciprocal-chain-and-state',1.0/3,5,[a('get_lr')]+[a('optimizer_then_scheduler')for _ in range(6)]+[a('save'),a('get_lr'),a('load')],lrs=(.37,))
    add('explicit-epochs-use-base-and-ordered-closed-form',.25,3,[a('optimizer')]+[a('scheduler',epoch=e)for e in(-2,0,1,2,3,8)]+[a('optimizer'),a('save'),a('load')],lrs=(.37,.125))
    add('integer-factor-one-and-rate-type-transition-at-boundary',1,2,[a('get_lr')]+[a('optimizer_then_scheduler')for _ in range(3)]+[a('get_lr'),a('scheduler',epoch=0),a('save'),a('load')],lrs=(2,True))
    add('boolean-factor-one-is-integer-multiplication',True,1,[a('get_lr'),a('optimizer_then_scheduler'),a('optimizer_then_scheduler'),a('scheduler',epoch=0),a('optimizer'),a('save'),a('load')],lrs=(True,2))
    add('boolean-zero-boundary-error-and-closed-form-recovery',False,2,[a('optimizer_then_scheduler'),a('optimizer_then_scheduler'),a('get_lr'),a('save'),a('scheduler',epoch=2),a('optimizer'),a('load'),a('get_lr')],lrs=(2,.25))
    add('negative-zero-factor-retains-float-signs-and-exception',-0.0,2,[a('get_lr'),a('optimizer_then_scheduler'),a('optimizer_then_scheduler'),a('scheduler',epoch=-1),a('scheduler',epoch=2),a('save'),a('load')],lrs=(.25,-0.0))
    add('zero-total-initial-chain-precedes-milestone',0.0,0,[a('get_lr'),a('optimizer_then_scheduler'),a('optimizer_then_scheduler'),a('scheduler',epoch=0),a('optimizer'),a('save'),a('load')])
    add('negative-resume-at-negative-milestone',.25,-1,[a('get_lr'),a('optimizer_then_scheduler'),a('scheduler',epoch=-2),a('scheduler',epoch=-1),a('scheduler',epoch=0),a('optimizer'),a('save'),a('load')],lrs=(.125,),last_epoch=-2,initial=(.5,))
    add('fractional-total-chain-equality-versus-closed-comparison',.3,2.5,[a('get_lr')]+[a('optimizer_then_scheduler')for _ in range(4)]+[a('scheduler',epoch=2),a('scheduler',epoch=3),a('optimizer'),a('save'),a('load')],lrs=(.37,))
    add('nan-factor-preserves-ordered-scalar-evaluation',float('nan'),3,[a('get_lr'),a('scheduler'),a('scheduler'),a('scheduler'),a('save'),a('scheduler',epoch=0),a('load')])
    add('nan-total-comparison-never-reaches-milestone',.5,float('nan'),[a('get_lr'),a('optimizer_then_scheduler'),a('optimizer_then_scheduler'),a('scheduler',epoch=5),a('save'),a('load')])
    add('infinite-total-and-explicit-finite-epochs',.1,float('inf'),[a('get_lr'),a('optimizer_then_scheduler'),a('optimizer_then_scheduler'),a('scheduler',epoch=5),a('save'),a('load')],lrs=(.37,))
    add('boolean-zero-total-and-exact-integer-state',1,False,[a('get_lr'),a('optimizer_then_scheduler'),a('scheduler',epoch=0),a('optimizer'),a('save'),a('load')],lrs=(True,2))
    add('boolean-one-total-uses-direct-inverse',1.0/3,True,[a('get_lr'),a('optimizer_then_scheduler'),a('get_lr'),a('optimizer_then_scheduler'),a('save'),a('load')],lrs=(.37,))
    add('positive-resume-restores-current-not-base',.3,3,[a('get_lr'),a('optimizer_then_scheduler'),a('scheduler',epoch=0),a('optimizer'),a('save'),a('scheduler'),a('load')],lrs=(.13,2),last_epoch=2,initial=(.5,.125))
    add('resume-without-initial-rate-is-original-error',.5,3,[],last_epoch=4)
    add('negative-factor-constructor-error',-.1,3,[])
    add('above-one-factor-constructor-error',1.01,3,[])
    add('multigroup-current-mutation-and-added-group-order',.25,2,[a('optimizer'),a('set_lr',group=1,value=s(.7)),a('get_lr'),a('scheduler'),a('add_group',lr=s(.75)),a('optimizer_then_scheduler'),a('save'),a('optimizer_then_scheduler'),a('load')],lrs=(.125,2,.75))
    add('warning-as-error-preserves-original-counter-order',.5,3,[a('scheduler',warnings_error=True),a('optimizer'),a('scheduler',epoch=3,warnings_error=True),a('scheduler',epoch=3),a('replace_step'),a('scheduler'),a('get_lr')])
    add('two-constant-schedulers-share-one-optimizer',.5,3,[a('optimizer'),a('second_scheduler',factor=s(.25),total_iters=s(2)),a('optimizer_then_both'),a('optimizer_then_both'),a('save'),a('optimizer_then_both'),a('load'),a('get_lr')])
    add('empty-param-groups-skip-zero-reciprocal',0,1,[a('optimizer'),a('clear_groups'),a('get_lr'),a('scheduler'),a('save'),a('load')],lrs=(2,))
    add('large-exact-integer-epoch-versus-float-total',.5,float(1<<53),[a('optimizer'),a('scheduler',epoch=(1<<53)-1),a('scheduler',epoch=1<<53),a('get_lr'),a('scheduler',epoch=(1<<53)+1),a('get_lr'),a('save'),a('load')])
    add('save-restore-factor-total-and-key-order',.3,3,[a('save'),a('set_factor',value=s(.2)),a('set_total_iters',value=s(2)),a('optimizer_then_scheduler'),a('optimizer_then_scheduler'),a('load'),a('get_lr'),a('optimizer_then_scheduler')],lrs=(.37,2,True))
    assert len(p['cases'])==24;p['expected_stages']=sum(1+len(x['actions'])for x in p['cases'])
    raw=enc(p)
    with(O/'PLAN24.json').open('xb')as f:assert f.write(raw)==len(raw)
    assert(O/'PLAN24.json').read_bytes()==raw
    print(json.dumps(dict(status='PASS_PREPARED_ONLY',cases=24,stages=p['expected_stages'],plan=pin(raw)),sort_keys=True))
if __name__=='__main__':main()
