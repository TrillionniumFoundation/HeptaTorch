#!/usr/bin/env python3
"""Freeze a new lawful LinearLR public cohort before Torch/native observation."""
import hashlib,json,struct
from pathlib import Path
R=Path(__file__).resolve().parent
OUT=R/'reference-controls-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def scalar(v):
 if type(v)is bool:return dict(type='bool',value=v)
 if type(v)is int:return dict(type='int',value=str(v))
 return dict(type='float',bits=struct.pack('<d',v).hex())
def a(name,**kw):return dict(action=name,**kw)
def main():
 assert not OUT.exists();OUT.mkdir(parents=True)
 plan=dict(schema='heptatorch.linearlr.twenty-four.plan.v1',ordinary_public_API_only=True,numeric_work_is_native_HIA=True,prior_scheduler_cohorts_not_replayed=True,optimizer_dtype='float64',initial_parameter=[2.,-3.],gradient=[.5,-.25],cases=[],power_cases=[])
 def add(label,start,end,iters,actions,lrs=(.25,),last_epoch=-1,initial=None):
  plan['cases'].append(dict(case=len(plan['cases']),label=label,optimizer='SGD',scheduler='LinearLR',start_factor=scalar(start),end_factor=scalar(end),total_iters=scalar(iters),lrs=[scalar(v)for v in lrs],initial_lrs=None if initial is None else[scalar(v)for v in initial],last_epoch=last_epoch,actions=actions))
 add('default-linear-chain-direct-get-save-load',1.0/3,1.,5,[a('get_lr')]+[a('optimizer_then_scheduler')for _ in range(6)]+[a('save'),a('scheduler'),a('load')])
 add('decreasing-to-zero-and-after-total',1.,0.,3,[a('optimizer_then_scheduler')for _ in range(5)]+[a('get_lr'),a('save'),a('scheduler',epoch=-1),a('optimizer'),a('load')])
 add('integer-factors-preserve-initial-int-then-float',1,0,3,[a('get_lr'),a('optimizer_then_scheduler'),a('optimizer_then_scheduler'),a('scheduler',epoch=0),a('scheduler',epoch=-1),a('optimizer'),a('save'),a('load')],lrs=(2,1))
 add('boolean-factors-and-boolean-total',True,False,True,[a('get_lr'),a('optimizer_then_scheduler'),a('optimizer_then_scheduler'),a('scheduler',epoch=-2),a('optimizer'),a('save'),a('load')],lrs=(1,))
 add('fractional-total-iters-chain-and-explicit',.25,.75,3.5,[a('optimizer_then_scheduler')for _ in range(5)]+[a('scheduler',epoch=-2),a('scheduler',epoch=2),a('scheduler',epoch=4),a('get_lr')])
 add('zero-iters-float-error-order-and-group-atomicity',.5,1.,0,[a('optimizer'),a('scheduler'),a('scheduler',epoch=0),a('get_lr'),a('save'),a('load')],lrs=(.25,2))
 add('false-iters-integer-zero-division',True,False,False,[a('optimizer'),a('scheduler',epoch=0),a('scheduler',epoch=-1),a('get_lr'),a('save'),a('load')],lrs=(2,))
 add('negative-iters-negative-epoch-signed-SGD',.3,0.,-2,[a('optimizer_then_scheduler'),a('scheduler',epoch=-3),a('optimizer'),a('get_lr'),a('scheduler',epoch=-1),a('optimizer'),a('save'),a('load')],lrs=(.37,))
 add('positive-resume-preserves-current-construction',.25,1.,5,[a('get_lr'),a('optimizer_then_scheduler'),a('scheduler',epoch=2),a('save'),a('scheduler'),a('load')],lrs=(.125,),last_epoch=2,initial=(.25,))
 add('negative-resume-preserve-then-epoch-zero-scale',.25,1.,5,[a('get_lr'),a('optimizer_then_scheduler'),a('optimizer_then_scheduler'),a('scheduler',epoch=0),a('optimizer'),a('save'),a('load')],lrs=(.125,),last_epoch=-2,initial=(.25,))
 add('missing-initial-lr-resume-error',.5,1.,5,[],last_epoch=4)
 add('reject-zero-start',0.,1.,5,[])
 add('reject-start-above-one',1.1,1.,5,[])
 add('reject-negative-end',.5,-.1,5,[])
 add('reject-end-above-one',.5,1.1,5,[])
 add('three-groups-current-mutation-versus-base',.25,.9,4,[a('optimizer'),a('scheduler'),a('set_lr',group=1,value=scalar(1.25)),a('get_lr'),a('scheduler'),a('scheduler',epoch=2),a('optimizer'),a('save'),a('load')],lrs=(.125,2,.75))
 add('warning-error-counter-and-explicit-epoch-order',.5,1.,5,[a('scheduler',warnings_error=True),a('optimizer'),a('scheduler',epoch=3,warnings_error=True),a('scheduler',epoch=3),a('replace_step'),a('scheduler'),a('get_lr')])
 add('two-linear-objects-share-one-optimizer',.5,1.,5,[a('optimizer'),a('second_scheduler',start_factor=scalar(.25),end_factor=scalar(.75),total_iters=scalar(3)),a('optimizer_then_both'),a('optimizer_then_both'),a('save'),a('optimizer_then_both'),a('load'),a('get_lr')])
 add('new-group-chain-uses-every-current-rate',.5,1.,5,[a('optimizer'),a('add_group',lr=scalar(.75)),a('get_lr'),a('optimizer_then_scheduler'),a('save'),a('optimizer_then_scheduler'),a('load')])
 add('empty-param-groups-chain-has-no-ratio-evaluation',1,0,0,[a('optimizer'),a('clear_groups'),a('get_lr'),a('scheduler'),a('save'),a('load')],lrs=(2,))
 add('nan-factor-scheduler-state-without-optimizer-update',float('nan'),1.,5,[a('get_lr'),a('scheduler'),a('scheduler',epoch=-1),a('save'),a('scheduler',epoch=3),a('load')])
 add('infinite-total-iters-preserves-ordered-float-arithmetic',.5,1.,float('inf'),[a('get_lr'),a('optimizer_then_scheduler'),a('scheduler',epoch=3),a('optimizer'),a('save'),a('load')])
 add('large-integer-total-and-explicit-epoch-no-float-coercion',1,0,(1<<63)-1,[a('optimizer'),a('scheduler',epoch=(1<<53)+1),a('get_lr'),a('scheduler',epoch=(1<<63)-1),a('optimizer'),a('save'),a('load')],lrs=(.37,))
 add('signed-zero-group-rates-through-final-zero-factor',.5,0.,5,[a('optimizer_then_scheduler')for _ in range(6)]+[a('get_lr'),a('save'),a('load')],lrs=(-0.0,0.0))
 assert len(plan['cases'])==24
 plan['expected_stages']=sum(1+len(x['actions'])for x in plan['cases']);b=enc(plan);p=OUT/'PLAN24.json'
 with p.open('xb')as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b;print(json.dumps(dict(status='PASS_PREPARED_ONLY',cases=24,stages=plan['expected_stages'],plan=pin(b)),sort_keys=True))
if __name__=='__main__':main()
