#!/usr/bin/env python3
"""Declare lawful MultiStepLR sequences before either reference or native execution."""
import hashlib,json,struct
from pathlib import Path
R=Path(__file__).resolve().parent;O=R/'reference-controls-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def s(v):
 if type(v)is bool:return dict(type='bool',value=v)
 if type(v)is int:return dict(type='int',value=str(v))
 return dict(type='float',bits=struct.pack('<d',v).hex())
def ms(values,kind='list'):
 if kind=='mapping':return dict(kind=kind,items=[[s(k),s(v)]for k,v in values])
 return dict(kind=kind,items=[s(v)for v in values])
def a(name,**kw):return dict(action=name,**kw)
def main():
 assert not O.exists();O.mkdir()
 p=dict(schema='heptatorch.multisteplr.twenty-four.plan.v1',ordinary_public_API_only=True,original14_limits_unchanged=True,HIA_source_and_image_unchanged=True,numeric_power_multiply_and_counters_are_native_HIA=True,Counter_and_bisect_are_object_metadata=True,optimizer_dtype='float64',initial_parameter=[2.,-3.],gradient=[.5,-.25],cases=[],power_cases=[])
 def add(label,milestones,gamma,actions,lrs=(.25,),last_epoch=-1,initial=None):
  p['cases'].append(dict(case=len(p['cases']),label=label,optimizer='SGD',scheduler='MultiStepLR',milestones=milestones,gamma=s(gamma),lrs=[s(v)for v in lrs],initial_lrs=None if initial is None else[s(v)for v in initial],last_epoch=last_epoch,actions=actions))
 add('repeated-milestones-chain-powers-state',ms([1,3,3,5]),.1,[a('get_lr')]+[a('optimizer_then_scheduler')for _ in range(6)]+[a('save'),a('scheduler'),a('load'),a('milestones_alias')])
 add('unordered-zero-and-repeated-milestones',ms([3,0,3,1]),.5,[a('get_lr')]+[a('optimizer_then_scheduler')for _ in range(5)]+[a('scheduler',epoch=3),a('save'),a('load')])
 add('negative-milestones-and-gamma-explicit-floor-free-count',ms([-3,-1,0,2]),-.5,[a('optimizer')]+[a('scheduler',epoch=x)for x in(-4,-3,-2,-1,0,2)]+[a('optimizer'),a('save'),a('load')])
 add('integer-gamma-and-integer-rate-results',ms([1,1,2,3,3]),-2,[a('get_lr'),a('optimizer_then_scheduler'),a('optimizer_then_scheduler'),a('optimizer_then_scheduler'),a('scheduler',epoch=-1),a('optimizer'),a('save'),a('load')],lrs=(2,1))
 add('boolean-gamma-and-signed-zero-rates',ms([1,1,2]),False,[a('get_lr')]+[a('optimizer_then_scheduler')for _ in range(3)]+[a('scheduler',epoch=0),a('save'),a('load')],lrs=(-0.0,0.0))
 add('mapping-negative-and-zero-counter-counts',ms([(-1,-2),(0,0),(1,-2),(2,2)],'mapping'),2,[a('get_lr'),a('optimizer_then_scheduler'),a('optimizer_then_scheduler'),a('scheduler',epoch=-2),a('scheduler',epoch=1),a('scheduler',epoch=2),a('save'),a('load'),a('milestones_alias')],lrs=(.37,2))
 add('empty-milestones-preserve-types-until-explicit-power-zero',ms([]),0.0,[a('get_lr'),a('optimizer_then_scheduler'),a('scheduler',epoch=-4),a('get_lr'),a('optimizer'),a('save'),a('load')],lrs=(True,2,.5))
 add('nan-gamma-is-not-evaluated-at-unmatched-epochs',ms([3]),float('nan'),[a('get_lr'),a('optimizer_then_scheduler'),a('scheduler'),a('scheduler'),a('get_lr'),a('save'),a('scheduler',epoch=0),a('load')])
 add('zero-gamma-negative-count-exception-counter-order',ms([(1,-1),(2,1)],'mapping'),0,[a('optimizer'),a('scheduler'),a('get_lr'),a('save'),a('scheduler'),a('optimizer'),a('load')],lrs=(.25,2))
 add('positive-resume-initial-event-current-versus-base',ms([0,3,3,4]),.25,[a('get_lr'),a('optimizer_then_scheduler'),a('scheduler',epoch=0),a('optimizer'),a('save'),a('scheduler'),a('load')],lrs=(.125,),last_epoch=2,initial=(.5,))
 add('negative-resume-and-negative-event',ms([-1,0,2]),-2,[a('get_lr'),a('optimizer_then_scheduler'),a('optimizer_then_scheduler'),a('scheduler',epoch=-1),a('optimizer'),a('save'),a('load')],lrs=(.125,),last_epoch=-2,initial=(.5,))
 add('resume-without-initial-rate-is-original-error',ms([1,2]),.1,[],last_epoch=4)
 add('generator-milestone-input-consumed-once',ms([0,1,1,4],'generator'),.25,[a('milestones_alias'),a('get_lr')]+[a('optimizer_then_scheduler')for _ in range(4)]+[a('save'),a('load')])
 add('tuple-and-duplicate-milestones',ms([1,2,2],'tuple'),1.5,[a('get_lr')]+[a('optimizer_then_scheduler')for _ in range(3)]+[a('scheduler',epoch=2),a('optimizer'),a('save'),a('load')])
 add('bool-int-float-key-aliasing-keeps-first-counter-key',ms([True,1,1.0,False,0.0,2.0]),.5,[a('milestones_alias'),a('get_lr'),a('optimizer_then_scheduler'),a('optimizer_then_scheduler'),a('scheduler',epoch=0),a('save'),a('load')])
 add('zero-count-hit-still-multiplies-by-integer-power-one',ms([(0,0),(1,0),(2,2)],'mapping'),True,[a('get_lr'),a('optimizer_then_scheduler'),a('optimizer_then_scheduler'),a('scheduler',epoch=0),a('save'),a('load')],lrs=(True,2))
 add('counter-mutation-save-restore-preserves-counter-type',ms([1,3]),.5,[a('save'),a('update_milestones',milestones=ms([1,1,2])),a('milestones_alias'),a('optimizer_then_scheduler'),a('load'),a('milestones_alias'),a('optimizer_then_scheduler'),a('set_count',key=s(2),value=s(-1)),a('optimizer_then_scheduler')])
 add('large-exact-integer-epoch-comparison',ms([0,(1<<53),(1<<53)+1,(1<<63)-1]),.5,[a('optimizer'),a('scheduler',epoch=(1<<53)-1),a('scheduler',epoch=(1<<53)),a('scheduler',epoch=(1<<53)+1),a('scheduler',epoch=(1<<63)-1),a('optimizer'),a('save'),a('load')])
 add('three-groups-current-mutation-versus-base-and-key-order',ms([1,2,2,4]),.1,[a('optimizer'),a('scheduler'),a('set_lr',group=1,value=s(1.25)),a('get_lr'),a('scheduler'),a('scheduler',epoch=2),a('optimizer'),a('save'),a('load')],lrs=(.125,2,.75))
 add('warning-as-error-and-explicit-epoch-update-order',ms([1,3,3]),.5,[a('scheduler',warnings_error=True),a('optimizer'),a('scheduler',epoch=3,warnings_error=True),a('scheduler',epoch=3),a('replace_step'),a('scheduler'),a('get_lr')])
 add('two-milestone-schedulers-share-one-optimizer',ms([1,3]),.5,[a('optimizer'),a('second_scheduler',milestones=ms([0,2,2]),gamma=s(.25)),a('optimizer_then_both'),a('optimizer_then_both'),a('save'),a('optimizer_then_both'),a('load'),a('get_lr')])
 add('new-param-group-chain-and-state-group-order',ms([1,2,2,4]),.5,[a('optimizer'),a('add_group',lr=s(.75)),a('get_lr'),a('optimizer_then_scheduler'),a('save'),a('optimizer_then_scheduler'),a('load')])
 add('empty-param-groups-skip-zero-negative-power',ms([(1,-1),(2,-1)],'mapping'),0,[a('optimizer'),a('clear_groups'),a('get_lr'),a('scheduler'),a('save'),a('load')],lrs=(2,))
 add('exact-integer-power-to-float-and-int-rate',ms([1]*54+[3,3]),2,[a('get_lr'),a('optimizer_then_scheduler'),a('scheduler',epoch=0),a('scheduler',epoch=1),a('optimizer'),a('save'),a('load')],lrs=(.37,2))
 assert len(p['cases'])==24;p['expected_stages']=sum(1+len(x['actions'])for x in p['cases'])
 b=enc(p);path=O/'PLAN24.json'
 with path.open('xb')as f:assert f.write(b)==len(b)
 assert path.read_bytes()==b;print(json.dumps(dict(status='PASS_PREPARED_ONLY',cases=24,stages=p['expected_stages'],plan=pin(b)),sort_keys=True))
if __name__=='__main__':main()
