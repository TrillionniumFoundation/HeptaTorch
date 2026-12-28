#!/usr/bin/env python3
"""Bounded exact-body dispatch preservation and legacy rejection attribution."""
import argparse,hashlib,itertools,json,re,sys,types,zlib
from pathlib import Path
P=Path(__file__).resolve().parent
VM_PATH=P/'FROZEN_VM.py'
VM_HASH='a3362c0bb668660a48f025b690178cc7066b24b3aa9476e01a0ac0a2842958aa'
BEFORE='e35fae10c2a93750f876a6b2a16cff4f090a3ade39cb24f48b1531fc9ad80e88'
AFTER='a2d2255eb00e495d55ff5142648854f14126990773d7d303100e8ea2367f0bac'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
def load_vm():
 b=VM_PATH.read_bytes();assert len(b)==13996 and pin(b)['sha256']==VM_HASH
 m=types.ModuleType('_complex_source_frozen_vm');m.__file__=str(VM_PATH);exec(compile(b,str(VM_PATH),'exec'),m.__dict__);return m
def verify(spec):
 assert set(spec['functions'])=={'cast_public_to_copy_r48_v1'}and spec['new_functions']==spec['import_additions']=={}
 r=spec['functions']['cast_public_to_copy_r48_v1'];before=r['before']['text'];after=r['after']['text']
 for key,expected in (('before',BEFORE),('after',AFTER)):assert pin(r[key]['text'].encode())=={k:r[key][k]for k in('bytes','sha256')}and r[key]['sha256']==expected
 text=before
 for e in r['exact_edits']:assert text.count(e['before'])==1;text=text.replace(e['before'],e['after'],1)
 assert text==after
 for e in reversed(r['exact_edits']):assert text.count(e['after'])==1;text=text.replace(e['after'],e['before'],1)
 assert text==before
 V=load_vm();states=set()
 for s,t,rank,mode in itertools.product((*range(19),V.MASK),(*range(19),V.MASK),(0,1,2,4,5,64,V.MASK),(0,1,2,3,4,V.MASK)):states.add((s,t,rank,mode,1,0,True))
 for s,t,rank,mode,(req,grad),valid in itertools.product((6,7,8,9,13),(0,4,6,7,8,9,13,V.MASK),(0,1,4,5,V.MASK),(0,1,2,3,V.MASK),((0,0),(1,0),(2,0),(V.MASK,0),(1,1),(1,2),(1,V.MASK)),(False,True)):states.add((s,t,rank,mode,req,grad,valid))
 rows=[];added=0
 def oracle(state):
  source,target,rank,mode,req,grad,valid=state
  if valid and source in(7,8)and target in(7,8)and rank<=4 and mode<=1 and req==1 and grad==0:return dict(reached='refresh',arguments=['s',11,target,mode])
  return V.expected_route(*state,True)
 for state in sorted(states):
  old,new=V.dispatch(before,*state),V.dispatch(after,*state)
  assert V.route(old)==V.expected_route(*state,True),('exact parent route',state)
  assert V.route(new)==oracle(state),('new route',state,new,oracle(state))
  assert old['calls']==new['calls'],('read-only preallocation trace',state)
  changed=V.route(old)!=V.route(new)
  if changed:added+=1;assert V.route(old)['reached']=='previous'and V.route(new)['reached']=='refresh'
  else:assert old==new
  rows.append(dict(state=list(state),before=V.route(old),after=V.route(new),complete_readonly_trace_preserved=True))
 mutations=[]
 def reject(name,old,new,state):
  assert after.count(old)==1;body=after.replace(old,new,1)
  assert V.route(V.dispatch(body,*state))!=oracle(state),name
  mutations.append(dict(name=name,detected=True))
 reject('source_lower_bound','complex49_source_low:bool = compare.ge(sd,complex49_first)','complex49_source_low:bool = const() {"value":true}',(1,7,1,0,1,0,True))
 reject('source_upper_bound','complex49_source_high:bool = compare.le(sd,complex49_last)','complex49_source_high:bool = const() {"value":true}',(13,7,1,0,1,0,True))
 reject('target_complex_type','complex49_target:bool = bool.and(complex_target_type,complex49_target_high)','complex49_target:bool = const() {"value":true}',(7,2,1,0,1,0,True))
 reject('target_upper_bound','complex49_target_high:bool = compare.le(st,complex49_last)','complex49_target_high:bool = const() {"value":true}',(7,13,1,0,1,0,True))
 reject('requires_grad','real224_tracked:bool = compare.eq(real224_requires,so)','real224_tracked:bool = const() {"value":true}',(7,8,1,0,0,0,True))
 reject('grad_mode','real224_enabled:bool = compare.eq(real224_mode,sz)','real224_enabled:bool = const() {"value":true}',(7,8,1,0,1,1,True))
 reject('rank_limit','lowrank:bool = compare.le(sr,s4)','lowrank:bool = const() {"value":true}',(7,8,5,0,1,0,True))
 reject('mode_limit','mode_original:bool = compare.le(sm,so)','mode_original:bool = const() {"value":true}',(7,8,4,2,1,0,True))
 reject('invalid_descriptor','accepted:bool = compare.eq(valid_result,one)','accepted:bool = const() {"value":true}',(7,8,1,0,1,0,False))
 reject('missing_new_route','pair:bool = bool.or(complex49_previous_pair,complex49_tracked)','pair:bool = bool.or(complex49_previous_pair,complex49_previous_pair)',(7,8,1,0,1,0,True))
 return dict(schema='r49.complex-source-cast.bounded-routing.v1',status='PASS_COMPLEX_SOURCE_CAST_BOUNDED_ROUTING_ONLY',before=pin(before.encode()),after=pin(after.encode()),vm=pin(VM_PATH.read_bytes()),states=len(rows),new_dispatch_states=added,complete_prior_traces_preserved=len(rows)-added,all_preallocation_call_traces_preserved=True,mutations=mutations,rows=rows,native_Owner_validation_executed=False,numeric_conversion_executed=False,compiler_executed=False,native_executed=False)
def main():
 assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('--output',type=Path,required=True);args=a.parse_args();assert not args.output.exists();args.output.mkdir(parents=True)
 spec=json.loads((P/'PATCH_SPEC.json').read_bytes());r=verify(spec);raw=enc(r);packed=zlib.compress(raw,9);assert zlib.decompress(packed)==raw
 (args.output/'MODEL.json.zlib').write_bytes(packed);summary={k:v for k,v in r.items()if k!='rows'};summary['full_model']=dict(file='MODEL.json.zlib',**pin(packed),decoded=pin(raw));(args.output/'REPORT.json').write_bytes(enc(summary));print(json.dumps(summary,sort_keys=True))
if __name__=='__main__':main()
