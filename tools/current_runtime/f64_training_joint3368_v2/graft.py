"""Join fixed training3271 and joint3324 through their complete common3227 source."""
import hashlib,importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
_path=HERE/'basis-graft3271.py';_raw=_path.read_bytes()
if len(_raw)!=7914 or hashlib.sha256(_raw).hexdigest()!='5939fa392bf6d7b468a3c1529595746b7182b68ef42f05efaf9781930977b76c':raise ValueError('entire original3271 graft helpers')
_spec=importlib.util.spec_from_file_location('joint3368_complete_original_graft_helpers',_path)
_basis=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(_basis)
need,pin,bodies=_basis.need,_basis.pin,_basis.bodies
READONLY=_basis.READONLY
def generate(base_raw,training_raw,rankn_raw):
 plan=json.loads((HERE/'merge-plan.json').read_bytes())
 raw=dict(common=base_raw,training=training_raw,joint=rankn_raw)
 for name,value in raw.items():need(pin(value)==plan['parents'][name],'complete fixed parent '+name)
 base,low,high=(bodies(raw[name],count) for name,count in (('common',3227),('training',3271),('joint',3324)))
 need(set(base)<=set(low) and set(base)<=set(high),'both complete parents preserve every common function')
 low_changed={n for n in base if low[n]!=base[n]};high_changed={n for n in base if high[n]!=base[n]}
 low_added=set(low)-set(base);high_added=set(high)-set(base)
 need(low_changed==set(plan['training_changed']) and high_changed==set(plan['joint_changed']),'all complete parent changes are fixed')
 need(low_added==set(plan['training_added']) and high_added==set(plan['joint_added']),'all complete additions are fixed')
 need(not low_changed&high_changed and not low_added&high_added,'no competing original body or added declaration')
 need(len(low_changed)==11 and len(high_changed)==21 and len(low_added)==44 and len(high_added)==97,'entire parent delta populations')
 current=dict(high)
 for name in low_changed:
  need(high[name]==base[name],'joint side preserves entire training target');current[name]=low[name]
 added=[n for n in low if n in low_added]
 for name in added:need(name not in current,'fresh complete declaration');current[name]=low[name]
 changed=[n for n in high if current[n]!=high[n]]
 need(set(changed)==low_changed and len(current)==3368,'complete joint function population')
 candidate=rankn_raw
 for name in changed:
  need(candidate.count(high[name])==1,'unique complete source body replacement');candidate=candidate.replace(high[name],current[name],1)
 suffix=b''.join(current[n] for n in added);candidate+=suffix
 need(bodies(candidate,3368)==current,'every emitted byte and function accounted for')
 inverse=candidate[:-len(suffix)]
 for name in reversed(changed):
  need(inverse.count(current[name])==1,'unique complete inverse body');inverse=inverse.replace(current[name],high[name],1)
 need(inverse==rankn_raw,'every joint3324 parent byte restored')
 projection=_basis.HEADER+b''.join(low[n] if n in high_changed else current[n] for n in low)
 need(projection==training_raw,'every training3271 byte restored in original order')
 need(all(current[n]==high[n] for n in high if n not in changed),'every other joint function remains exact')
 need(all(current[n]==low[n] for n in low if n not in high_changed),'every other training function remains exact')
 return candidate,dict(schema='heptatorch.f64-training-joint3368.graft.v1',parents=plan['parents'],source=pin(candidate),functions=3368,conflicts=[],added_name_collisions=[],changed_joint=changed,added_training=added,joint_parent_complete_inverse=True,training_parent_complete_ordered_projection=True,all97_joint_additions_unchanged=True,all44_training_additions_unchanged=True,all21_joint_changes_unchanged=True,all11_training_changes_unchanged=True,changed_joint_bodies={n:dict(original=pin(high[n]),current=pin(current[n])) for n in changed},native_executed=False,numerically_qualified=False)
