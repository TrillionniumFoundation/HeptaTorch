#!/usr/bin/env python3
"""Preserve complete3271 binary96 consumers and append exact3368 protocol ancestry."""
import ast,hashlib,json,stat
from pathlib import Path
ROOT=Path('/tmp/HeptaTorch-training-joint3368-shared-source-v1/repository-v2')
HERE=ROOT/'tests/training_joint3368_binary96_v1'
OROOT=Path('/tmp/HeptaTorch-training-rankn3271-shared-source-v1/repository')
OLD=OROOT/'tests/training_rankn3271_binary96_v2'
SHARED=ROOT/'tests/training_joint3368_shared_v1'
GRAFT=Path('/tmp/heptatorch-root-empty48-primary-v1/repository/tools/current_runtime/f64_training_joint3368_v2')
CFG=Path('/tmp/HeptaTorch-training-joint3368-shared-source-v1/binary-inspection-config.json')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():need(p.read_bytes()==b,'create or entire bytes equal '+str(p))
 else:
  with p.open('xb') as f:f.write(b)
  p.chmod(0o600)
def apply(raw,edits,label):
 s=raw.decode()
 for a,b,n in edits:
  need(s.count(a)==n and b not in s,label+' forward cardinality '+a[:80]);s=s.replace(a,b)
 back=s
 for a,b,n in reversed(edits):need(back.count(b)==n,label+' inverse cardinality');back=back.replace(b,a)
 need(back.encode()==raw,label+' entire previous source inverse')
 return s.encode(),dict(original=pin(raw),effective=pin(s.encode()),whole_original_source_inverse=True,edits=[dict(before=a,after=b,count=n) for a,b,n in edits])
oldlockraw=(OLD/'source-lock.json').read_bytes();oldlock=json.loads(oldlockraw)
frozen=dict(oldlock['frozen_sources'])
for name,want in oldlock['own_pins'].items():frozen['tests/training_rankn3271_binary96_v2/'+name]=want
frozen['tests/training_rankn3271_binary96_v2/source-lock.json']=pin(oldlockraw)
for name,want in frozen.items():
 raw=(OROOT/name).read_bytes();need(pin(raw)==want,'every previous complete source '+name);put(ROOT/name,raw)
oldbind=(OLD/'binding.py').read_bytes()
bind,bindproof=apply(oldbind,[
 ('Delegate the whole actual3271 root admission','Delegate the whole actual3368 dense admission',1),
 ('ROOT/"tests/training_rankn3271_shared_v1"','ROOT/"tests/training_joint3368_shared_v1"',1),
 ('"binary96_unchanged_complete3271_binding"','"binary96_unchanged_complete3368_binding"',1),
 ('heptatorch.training-rankn3271.binary96.consumer-source-lock.v2','heptatorch.training-joint3368.binary96.consumer-source-lock.v1',1),
 ('dict(bytes=10787059,sha256=SOURCE)','dict(bytes=11037028,sha256=SOURCE)',1),
 ('same exact3271 combined source','same exact3368 complete combined source',1),
 ],'entire previous3271 consumer binding with actual3368 shared admission')
adapter,adapterproof=apply((OLD/'adapter.py').read_bytes(),[
 ('"binary96_complete_current3271_protocol_bridge"','"binary96_complete_current3368_protocol_bridge"',1)
 ],'entire previous3271 adapter with extended whole-parent protocol proof')
put(HERE/'binding.py',bind);put(HERE/'adapter.py',adapter)
derivations=json.loads((OLD/'derivations.json').read_bytes())
derivations['joint3368_complete_previous_binding_inverse']=bindproof
derivations['joint3368_complete_previous_adapter_inverse']=adapterproof
derivations['complete_previous_consumer_derivations']=pin((OLD/'derivations.json').read_bytes())
derivations['current_shared_admission_scope']='Full actual3368 dense pair; no numerical qualification transferred; original parent producers not rerun.'
for name in ('run.py','gate_stage.py','check.py'):
 raw,proof=apply((OLD/name).read_bytes(),[('explicit training/rank-n3271 admission','explicit training/joint3368 dense admission',1)],'whole previous '+name+' with explicit current label')
 put(HERE/name,raw);derivations['joint3368_'+name]=proof
original=(ROOT/'tests/f64_binary_ad_v1/check.py').read_bytes()
sc=derivations['source_check'];need(pin(original)==sc['original'],'entire original96 source checker')
before,beforeproof=apply(original,[(e['before'],e['after'],e['count']) for e in sc['edits']],'entire previous3271 source checker')
need(pin(before)==sc['effective'],'frozen previous effective checker')
for e in sc['edits']:
 if e['after']=='heptatorch.training-rankn3271.binary96.complete-source-check.v2':e['after']='heptatorch.training-joint3368.binary96.complete-source-check.v1'
after,afterproof=apply(original,[(e['before'],e['after'],e['count']) for e in sc['edits']],'entire original96 checker with exact3368 protocol extension')
sc['effective']=pin(after)
need(after.decode().replace('heptatorch.training-joint3368.binary96.complete-source-check.v1','heptatorch.training-rankn3271.binary96.complete-source-check.v2').encode()==before,'the previous effective checker differs only by explicit output schema')
put(HERE/'derivations.json',encode(derivations))
graftfiles={}
for name in ('graft.py','basis-graft3271.py','merge-plan.json'):
 raw=(GRAFT/name).read_bytes();put(HERE/'current-graft'/name,raw);graftfiles['current-graft/'+name]=pin(raw)
config=json.loads(CFG.read_bytes());inspection=json.loads((HERE/'source-inspection.json').read_bytes())
need(inspection['status']=='PASS_COMPLETE_SOURCE_ONLY_PROTOCOL_INSPECTION' and inspection['source']==dict(bytes=11037028,sha256='5652f9c16954f41c17ab67f0b2a9aad674cdfcb8208a502ba92c596c87a7169c'),'actual complete source inspection')
need(pin((HERE/'complete-closure-pins.json').read_bytes())==inspection['closure_file'] and pin((HERE/'complete-protocol-changes.json').read_bytes())==inspection['complete_bodies_file'],'whole actual full closure and changed-body readback')
for name,w in graftfiles.items():need(w==config['source_files']['/tmp/HeptaTorch-training-joint3368-source-v2/repository/tools/current_runtime/f64_training_joint3368_v2/'+name.split('/')[-1]],'actual source graft bytes unchanged')
oldbridge=json.loads((OLD/'protocol-bridge.json').read_bytes())
evidence={n:pin((HERE/n).read_bytes()) for n in ('complete-closure-pins.json','complete-protocol-changes.json','source-inspection.json')};evidence.update(graftfiles)
spec=dict(schema='heptatorch.training-joint3368.binary-protocol-bridge.v1',previous_module=dict(path='tests/training_rankn3271_binary96_v2/protocol_bridge.py',identity=pin((OLD/'protocol_bridge.py').read_bytes())),previous_sources=oldbridge['sources'],new_sources={k:config['sources'][k] for k in ('joint3324','current3368')},original_four_contract=oldbridge['original_four_contract'],complete_training_aliases=oldbridge['complete_training_aliases'],changed_inherited_closure=inspection['changed_inherited_closure'],added_inherited_closure=inspection['added_inherited_closure'],complete_evidence_files=evidence,actual_inspection_job='1a286eed8d6-774e-3f44',complete_old_protocol_checks_and_corruptions_retained=True,native_executed=False,numerical_qualification=False)
put(HERE/'protocol-bridge.json',encode(spec))
readme='''# Original binary96 on the complete3368 image

This independent consumer retains the entire original96 population:84 same-shape both-grad cases,8 previous single-gradient route controls,4 explicitly deferred broadcast observations. The original engine, full84-word/eight-table Owner model, physical Torch reference, Saved checks, lifetime, pressure, process and replay predicates are unchanged. It does not claim all96 are numeric successes: the original population includes85 numeric cases and11 explicit refusal controls.

The shared3368 reader binds the full actual observed profile and both complete dense cold builds every time. The six path arguments and explicit execution-profile hash are unchanged from3271. Earlier image results are retained as historical results and are not transferred.

The protocol bridge first executes the entire original3271 proof: all four3168 bodies, exact current public getter and complete previous alias, all419/448/452 dependency bodies, all original population/rank checks, all six real corruption controls, and the whole original3271 graft. It then reconstructs3368 from all actual whole parents, compares all four public bodies with3271, checks all468/472 complete new closure bodies and all27 complete changed/added functions, and runs six additional whole-source corruption controls. The actual current public getter is unchanged; seven transitive functions change and20 are added. These are validated source changes, not inferred numeric qualification.

All source/protocol assertions remain necessary before the actual3368 native and pure modes may execute. The prior3271 v1 public-body refusal, corrected3271 source proof, and completed3271 numerical results remain frozen.
'''
put(HERE/'README.md',readme.encode())
own=['README.md','binding.py','adapter.py','run.py','gate_stage.py','check.py','derivations.json','protocol_bridge.py','protocol-bridge.json','complete-closure-pins.json','complete-protocol-changes.json','source-inspection.json',*graftfiles]
for name in own:
 if name.endswith('.py'):compile((HERE/name).read_bytes(),str(HERE/name),'exec',dont_inherit=True,optimize=0)
lock=dict(schema='heptatorch.training-joint3368.binary96.consumer-source-lock.v1',candidate=inspection['source'],frozen_sources=frozen,own_pins={n:pin((HERE/n).read_bytes()) for n in own},complete_original_source_failure_retained=True,actual_source_protocol_bridge_required=True,complete_reference_unchanged=True,all_numeric_Owner_resource_and_replay_predicates_unchanged=True)
put(HERE/'source-lock.json',encode(lock))
report=dict(status='PASS_PREPARED_COMPLETE3368_BINARY96_SOURCE_ONLY',original_frozen_sources=len(frozen),new_files=len(own)+1,whole_binding_edits=len(bindproof['edits']),whole_adapter_edits=len(adapterproof['edits']),whole_original_source_checker_inverse=afterproof,old_effective_checker_only_label_change=True,complete_old_four_protocol_and_six_corruption_checks_retained=True,new_protocol_corruptions_to_execute=6,actual_source_inspection=dict(bytes=33539,sha256='c7cf6b7c4d877d0e884ba40a6e497706ffcf2e6afa0f24e8837a2d55d4ceb761'),current_native_executed=False,current_Torch_executed=False,current_reference_read_executed=False)
put(HERE/'evidence/source-v1/preparation.json',encode(report));print(json.dumps({k:report[k] for k in ('status','original_frozen_sources','new_files','whole_binding_edits','whole_adapter_edits','current_native_executed','current_Torch_executed','current_reference_read_executed')}))
