#!/usr/bin/env python3
import hashlib,json,pathlib
W=pathlib.Path(__file__).resolve().parent;R=W/'repository';OLD=pathlib.Path('/tmp/HeptaTorch-union3168-shared-binding-v1/repository')
BEFORE='tests/current_training_union_binary_v1';AFTER='tests/training_rankn3271_binary96_v1';H=R/AFTER
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def dump(v):return json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n'
def put(p,b):
 if isinstance(b,str):b=b.encode()
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.read_bytes()==b,str(p)
 else:
  with p.open('xb') as f:f.write(b)
  p.chmod(0o600)
 return pin(b)
def apply(raw,edits,label):
 s=raw.decode()
 for a,b,n in edits:
  assert s.count(a)==n and b not in s,(label,a[:80],s.count(a));s=s.replace(a,b)
 back=s
 for a,b,n in reversed(edits):
  assert back.count(b)==n;back=back.replace(b,a)
 assert back.encode()==raw,label
 return s,dict(original=pin(raw),effective=pin(s.encode()),whole_original_source_inverse=True,edits=[dict(before=a,after=b,count=n) for a,b,n in edits])
old_lock_raw=(OLD/BEFORE/'source-lock.json').read_bytes();assert pin(old_lock_raw)['sha256']=='a9d7c46b5c292beafeb25406a8ef8e364e50be57a450c12a4343fe28b127e308'
old_lock=json.loads(old_lock_raw);frozen=dict(old_lock['frozen_sources'])
for p,v in old_lock['own_pins'].items():frozen[BEFORE+'/'+p]=v
frozen[BEFORE+'/source-lock.json']=pin(old_lock_raw)
for rel,w in frozen.items():
 raw=(OLD/rel).read_bytes();assert pin(raw)==w,(rel,pin(raw),w);put(R/rel,raw)
shared=R/'tests/training_rankn3271_shared_v1';sl=json.loads((shared/'source-lock.json').read_bytes())
frozen.update(sl['original_sources']);frozen.update(sl['admission_sources'])
for name,w in sl['own_sources'].items():frozen['tests/training_rankn3271_shared_v1/'+name]=w
frozen['tests/training_rankn3271_shared_v1/source-lock.json']=pin((shared/'source-lock.json').read_bytes())
for rel,w in frozen.items():assert pin((R/rel).read_bytes())==w,rel
derivations={}
binding_edits=[
 ('Delegate all3168 actual paired-cold predicates; retain the complete original96 gate.','Delegate the whole actual3271 root admission; retain the complete original96 gate.',1),
 ('ROOT/"tests/current3168_native_v1"','ROOT/"tests/training_rankn3271_shared_v1"',1),
 ('"binary96_unchanged_complete3168_binding"','"binary96_unchanged_complete3271_binding"',1),
 ('_pair=_load("paired_readback",_SHARED_HERE/"paired_readback.py")','_root_cold_admission=_shared.native_admission()',1),
 ('heptatorch.current3168.binary96.consumer-source-lock.v1','heptatorch.training-rankn3271.binary96.consumer-source-lock.v1',1),
 ('dict(bytes=10356583,sha256=SOURCE)','dict(bytes=10787059,sha256=SOURCE)',1),
 ('same exact3168 combined source','same exact3271 combined source',1)]
binding,derivations['complete_previous_consumer_binding_inverse']=apply((OLD/BEFORE/'binding.py').read_bytes(),binding_edits,'entire previous binary96 binding')
put(H/'binding.py',binding)
adapter_edits=[
 ('_UNION_CHECK_INVERSE=inverse)',
  '_UNION_CHECK_INVERSE=inverse,_ROOT_ADMISSION_INVERSE=lambda:b.native_admission().validate_inverse(),_ROOT_OBSERVER_SOURCES=lambda:dict(complete_root_source_files=b._shared.source_spec()["admission_sources"],original_execution_lock=b.identity(b._shared.SUCCESSOR_HERE/"execution-lock.json"),original_execution_profile=json.loads(b.read(b._shared.SUCCESSOR_HERE/"execution-lock.json")),native_executed=False,Torch_executed=False))',1)]
adapter,derivations['complete_previous_consumer_adapter_inverse']=apply((OLD/BEFORE/'adapter.py').read_bytes(),adapter_edits,'entire previous binary96 adapter')
put(H/'adapter.py',adapter)
for name in ('run.py','gate_stage.py','check.py'):
 source,proof=apply((OLD/BEFORE/name).read_bytes(),[('explicit combined3168 admission','explicit training/rank-n3271 admission',1)],'only new wrapper description '+name)
 put(H/name,source);derivations[name]=proof
raw=(R/'tests/f64_binary_ad_v1/check.py').read_bytes()
edits=[
 ('heptatorch.f64-binary-ad3161.complete-source-check.v1','heptatorch.training-rankn3271.binary96.complete-source-check.v1',1),
 ('whole_binding_inverse=binding.BINDING_DERIVATION,','whole_binding_inverse=binding.BINDING_DERIVATION,whole_consumer_sources=_UNION_CONSUMER_SOURCE(),whole_consumer_resource_inverse=_UNION_RESOURCE_INVERSE(),whole_consumer_check_inverse=_UNION_CHECK_INVERSE,',1),
 ('import binding,cases,derive,engine,model,reader,paired_readback,run,gate_stage,observe_build','import binding,cases,derive,engine,model,reader,run,gate_stage',1),
 ('whole_pair_inverse=paired_readback.DERIVATION,','whole_root_pair_inverse=_ROOT_ADMISSION_INVERSE(),',1),
 ('whole_observation_inverse=observe_build.DERIVATION,','whole_root_observation_sources=_ROOT_OBSERVER_SOURCES(),',1)]
_,derivations['source_check']=apply(raw,edits,'entire original96 source/reference checker, only admission provenance changes')
derivations.update(numerical_and_Owner_modules_changed=False,original_resources_changed=False,shared_complete_reader_bytes_changed=False,complete_original_96_population_retained=True)
put(H/'derivations.json',dump(derivations))
put(H/'README.md','''# Complete original binary96 on the actual3271 image

This independent consumer keeps the complete original96 reference, cases, numerical engine, dual-Saved and shared-parent model, all84 descriptor words/eight Owner tables, Session/Replay, protocol checks, and original resource profile unchanged. The exact same domain remains84 new same-shape both-gradient cases, one old numerical control, and11 explicit unchanged/deferred refusal controls. It does not claim96-case PyTorch numerical equivalence.

Admission delegates to `tests/training_rankn3271_shared_v1`, which runs the complete unchanged root cold reader. The six explicit physical inputs are binary, native-first report, aggregate, paired report, build repository and actual execution lock, plus its SHA. Both full original producers, all their real inputs, every cold process and both complete product trees are still read.

The original source/reference checker is preserved by a complete-file inverse. Only its schema and admission provenance imports/fields are adapted: it reports the new whole root cold inverse and all frozen root observer sources, rather than labeling the old standalone3161 pair as current. The complete original physical reference and its12 corruption controls, all numeric/Owner/resource assertions, and raw replay comparisons remain in place.

No new native or replay qualification is claimed by these source files. The separate3168 successful run and its pending replay do not qualify3271.
''')
own={p.name:pin(p.read_bytes()) for p in sorted(H.iterdir()) if p.is_file() and p.name!='source-lock.json'}
lock=dict(schema='heptatorch.training-rankn3271.binary96.consumer-source-lock.v1',candidate=sl['source'],frozen_sources=frozen,own_pins=own,complete_reference_unchanged=True,all_numeric_Owner_resource_and_replay_predicates_unchanged=True)
put(H/'source-lock.json',dump(lock))
for p in H.glob('*.py'):compile(p.read_bytes(),str(p),'exec',dont_inherit=True,optimize=0)
result=dict(status='SOURCE_PREPARED_NOT_EXECUTED',frozen_sources=len(frozen),own_sources=len(own)+1,complete_effective_binding=pin(binding.encode()),whole_consumer_binding_inverse=derivations['complete_previous_consumer_binding_inverse'],all_numeric_Owner_resource_and_replay_files_unchanged=True,native_executed=False,Torch_executed=False)
put(W/'binary-preparation.json',dump(result));print(dump(result))
