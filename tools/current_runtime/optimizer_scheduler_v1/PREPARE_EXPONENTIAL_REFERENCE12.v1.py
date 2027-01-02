#!/usr/bin/env python3
"""Freeze the new lawful ExponentialLR population before any observation."""
import hashlib,json,struct
from pathlib import Path
W=Path(__file__).resolve().parent
OUT=W/'exponential-lr-v1/reference-controls-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def scalar(v):return dict(type='int',value=str(v))if type(v)is int else dict(type='float',bits=struct.pack('<d',v).hex())
def a(name,**kw):return dict(action=name,**kw)
def main():
 assert not OUT.exists();OUT.mkdir(parents=True)
 plan=dict(schema='heptatorch.exponential-lr.twelve.plan.v1',ordinary_public_API_only=True,numeric_work_is_native_HIA=True,prior_StepLR_cohorts_not_replayed=True,optimizer_dtype='float64',initial_parameter=[2.,-3.],gradient=[.5,-.25],cases=[],power_cases=[])
 def add(label,gamma,actions,lrs=(.25,),last_epoch=-1,initial=None):
  plan['cases'].append(dict(case=len(plan['cases']),label=label,optimizer='SGD',scheduler='ExponentialLR',gamma=scalar(gamma),lrs=[scalar(v)for v in lrs],initial_lrs=None if initial is None else[scalar(v)for v in initial],last_epoch=last_epoch,actions=actions))
 add('ordinary-chain-direct-get-lr-save-restore',.9,[a('get_lr'),a('optimizer_then_scheduler'),a('optimizer_then_scheduler'),a('optimizer_then_scheduler'),a('get_lr'),a('save'),a('optimizer_then_scheduler'),a('load'),a('optimizer')])
 add('negative-gamma-signed-SGD-consumption',-.5,[a('optimizer'),a('scheduler'),a('optimizer'),a('scheduler'),a('optimizer'),a('save'),a('scheduler'),a('load'),a('get_lr')])
 add('integer-rate-and-gamma-negative-epoch',2,[a('optimizer'),a('scheduler'),a('optimizer'),a('scheduler'),a('get_lr'),a('save'),a('scheduler',epoch=-1),a('optimizer'),a('load')],lrs=(1,))
 add('mixed-groups-negative-integer-gamma',-2,[a('optimizer'),a('scheduler'),a('optimizer')]+[a('scheduler',epoch=e)for e in(0,1,2,-1,-2)]+[a('get_lr')],lrs=(.25,1))
 add('zero-gamma-error-counter-order',0,[a('optimizer'),a('scheduler'),a('get_lr'),a('scheduler',epoch=-1),a('optimizer'),a('scheduler',epoch=0),a('save'),a('scheduler',epoch=2),a('load')],lrs=(2,.25))
 add('resume-positive-epoch-preserves-current-rate',.5,[a('get_lr'),a('optimizer_then_scheduler'),a('scheduler',epoch=4),a('save'),a('scheduler'),a('load'),a('get_lr')],lrs=(.125,),last_epoch=4,initial=(.25,))
 add('resume-negative-epoch-step-to-zero-multiplies',.5,[a('optimizer_then_scheduler'),a('get_lr'),a('scheduler'),a('scheduler',epoch=0),a('optimizer_then_scheduler'),a('save'),a('load')],lrs=(.125,),last_epoch=-2,initial=(.25,))
 add('missing-initial-lr-resume-error',.5,[],last_epoch=3)
 add('three-groups-current-rate-mutation-closed-base',.1,[a('optimizer'),a('scheduler'),a('set_lr',group=1,value=scalar(1.25)),a('get_lr'),a('scheduler'),a('scheduler',epoch=2),a('optimizer'),a('save'),a('load')],lrs=(.125,2,.75))
 add('negative-epochs-and-warning-error',-.1,[a('optimizer')]+[a('scheduler',epoch=e)for e in(-3,0,1,31)]+[a('scheduler',epoch=2,warnings_error=True),a('optimizer'),a('scheduler',epoch=2)],lrs=(.37,))
 add('finite-overflow-atomic-group-values',1e308,[a('optimizer')]+[a('scheduler',epoch=e)for e in(0,1,2)]+[a('get_lr'),a('scheduler',epoch=-2),a('optimizer'),a('save'),a('load')],lrs=(.5,2.))
 add('two-exponential-objects-share-optimizer',.5,[a('optimizer'),a('second_scheduler',gamma=scalar(-.25)),a('optimizer_then_both'),a('optimizer_then_both'),a('save'),a('optimizer_then_both'),a('load'),a('get_lr')])
 assert len(plan['cases'])==12 and sum(1+len(x['actions'])for x in plan['cases'])==105
 b=enc(plan);p=OUT/'PLAN12.json'
 with p.open('xb')as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
 print(json.dumps(dict(status='PASS_PREPARED_ONLY',cases=12,stages=105,plan=pin(b)),sort_keys=True))
if __name__=='__main__':main()
