"""Create the explicit retained96 consumer of the already observed3271 image."""
import hashlib,json
from pathlib import Path

OLD=Path('/tmp/HeptaTorch-retained96-union3168-source-v1/repository')
SHARED=Path('/tmp/HeptaTorch-training-rankn3271-shared-source-v1/repository')
WORK=Path('/tmp/HeptaTorch-retained96-rankn3271-source-v1')
ROOT=WORK/'repository'
NAME='tests/training_rankn3271_retained96_v1'
OUT=ROOT/NAME
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(path,value):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('x') as stream:stream.write(json.dumps(value,sort_keys=True,indent=2)+'\n')
def write(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 if path.exists():assert path.read_bytes()==raw,str(path)
 else:
  with path.open('xb') as stream:stream.write(raw)
def exact(root,name,want):
 path=root/name;raw=path.read_bytes();assert pin(raw)==want,name;write(ROOT/name,raw);assert path.read_bytes()==raw
def apply(raw,edits,label):
 text=raw.decode()
 for a,b,n in edits:
  assert text.count(a)==n and b not in text,(label,a)
  text=text.replace(a,b)
 back=text
 for a,b,n in reversed(edits):assert back.count(b)==n,(label,b);back=back.replace(b,a)
 assert back.encode()==raw
 return text,dict(label=label,original=pin(raw),effective=pin(text.encode()),whole_original_source_inverse=True,edits=[dict(before=a,after=b,count=n) for a,b,n in edits])

ROOT.mkdir(parents=True,exist_ok=False)
old_dir='tests/f64_retained_optimizer_union3168_v2'
old=json.loads((OLD/old_dir/'native-source-lock.json').read_bytes())
old_pins={}
for k in ('reference_static_sources','shared_static_sources','original_consumer_sources'):
 for name,want in old[k].items():
  assert name not in old_pins or old_pins[name]==want
  old_pins[name]=want
old_pins.update({old_dir+'/'+name:want for name,want in old['own_sources'].items()})
old_pins[old_dir+'/native-source-lock.json']=pin((OLD/old_dir/'native-source-lock.json').read_bytes())
for name,want in sorted(old_pins.items()):exact(OLD,name,want)
shared_dir='tests/training_rankn3271_shared_v1'
shared=json.loads((SHARED/shared_dir/'source-lock.json').read_bytes())
shared_pins={**shared['original_sources'],**shared['admission_sources'],**{shared_dir+'/'+name:want for name,want in shared['own_sources'].items()}}
shared_pins[shared_dir+'/source-lock.json']=pin((SHARED/shared_dir/'source-lock.json').read_bytes())
for name,want in sorted(shared_pins.items()):exact(SHARED,name,want)
OUT.mkdir(parents=True)
for name in ('adapter.py','run.py','engine.py','gate_stage.py','dependency_admission.py','scope-derivation.json'):
 write(OUT/name,(OLD/old_dir/name).read_bytes())

basis=(OLD/'tests/f64_retained_optimizer_v2/binding.py').read_bytes()
assert pin(basis)==dict(bytes=4470,sha256='01e2c38428296710b36db17a7debecfdeea242d2cb4661266795415c58014451')
edits=[
 ('Complete shared3150 cold admission','Complete observed3271 cold admission',1),
 ('HERE=Path(__file__).resolve().parent\nROOT=HERE.parents[1]\nSHARED=ROOT/"tests/current3150_native_v1"','SUCCESSOR_HERE=Path(__file__).resolve().parent\nROOT=SUCCESSOR_HERE.parents[1]\nHERE=ROOT/"tests/f64_retained_optimizer_v2"\nSHARED=ROOT/"tests/training_rankn3271_shared_v1"',1),
 ('_LOCK_RAW=(HERE/"native-source-lock.json").read_bytes()','_LOCK_RAW=(SUCCESSOR_HERE/"native-source-lock.json").read_bytes()',1),
 ('heptatorch.retained96.complete-native-source-lock.v1','heptatorch.retained96.training-rankn3271.complete-native-source-lock.v1',1),
 ('retained96_complete_shared3150_binding','retained96_complete_shared3271_binding',1),
 ('paired_readback=_load_fixed("paired_readback",SHARED/"paired_readback.py")','paired_readback=_load_fixed("paired_readback",ROOT/"tests/training_rankn3271_native_v1/admission.py")',1),
 ('_need(_pin(_shared._effective.encode())==_SPEC["shared_effective_binding"] and _pin(paired_readback.source.encode())==_SPEC["shared_effective_pair"],"whole six-layer shared bodies, without edits")','_need(_pin(_shared._effective.encode())==_SPEC["shared_effective_binding"] and _pin((ROOT/"tests/training_rankn3271_native_v1/admission.py").read_bytes())==_SPEC["shared_root_admission"],"entire new shared binding and complete original root cold reader unchanged")',1),
 ('original_binding=_shared.original_binding','complete_root_admission_inverse=paired_readback.validate_inverse()',1),
 ('read(HERE/"native-source-lock.json")==_LOCK_RAW','read(SUCCESSOR_HERE/"native-source-lock.json")==_LOCK_RAW',1),
 ('dict(bytes=10302012,sha256=SOURCE),"one entire actual3150 candidate"','dict(bytes=10787059,sha256=SOURCE),"one entire actually observed3271 candidate"',1),
 ('("shared_static_sources","reference_static_sources")','("shared_static_sources","reference_static_sources","original_consumer_sources")',1),
 ('identity(HERE/name)==pin,"every complete retained96 native producer "','identity(SUCCESSOR_HERE/name)==pin,"every complete retained96 new consumer producer "',1),
 ('paths.update(HERE/p for p in spec["own_sources"]);paths.add(HERE/"native-source-lock.json")','paths.update(ROOT/p for p in spec["original_consumer_sources"])\n paths.update(SUCCESSOR_HERE/p for p in spec["own_sources"]);paths.add(SUCCESSOR_HERE/"native-source-lock.json")',1),
 ('same actual3150 image in complete shared admission','same actually observed3271 image in complete shared admission',1),
 ('heptatorch.retained96.complete-admission.v1','heptatorch.retained96.training-rankn3271.complete-admission.v1',1),
 ('actual_retained_reference_path=str(HERE),whole_shared_binding_unmodified=True,','actual_retained_reference_path=str(HERE),actual_successor_source_path=str(SUCCESSOR_HERE),whole_shared_binding_unmodified=True,',1),
 ('all_six_paired_build_inverses_preserved=True','complete_original_root_cold_inverse=complete_root_admission_inverse',1),
 ('whole_shared_pair_file_unchanged=True','whole_root_admission_file_unchanged=True',1),
 ('complete_original_pair_derivation=paired_readback.DERIVATION','complete_original_root_admission_derivation=complete_root_admission_inverse',1),
]
effective,derivation=apply(basis,edits,'entire original4470-byte retained96 binding with complete observed3271 admission')
save(OUT/'binding-derivation.json',derivation)
wrapper='''"""Retain the entire original consumer while delegating to actual3271 cold admission."""
import hashlib,json
from pathlib import Path
_HERE=Path(__file__).resolve().parent
_ROOT=_HERE.parents[1]
_RAW=(_ROOT/"tests/f64_retained_optimizer_v2/binding.py").read_bytes()
_DERIVE_RAW=(_ROOT/"tests/training_rankn3271_shared_v1/derive.py").read_bytes()
if dict(bytes=len(_DERIVE_RAW),sha256=hashlib.sha256(_DERIVE_RAW).hexdigest())!={'bytes':774,'sha256':'3301631596ba63ee6bf156fc26345a685abde8db361bbe404f16ef60908554a6'}:raise ValueError("entire immutable inverse helper")
_D={};exec(compile(_DERIVE_RAW,"retained96_fixed_derive","exec",dont_inherit=True,optimize=0),_D)
_CONTRACT=json.loads((_HERE/"binding-derivation.json").read_bytes())
_D["need"](_D["pin"](_RAW)==_CONTRACT["original"],"whole original consumer binding")
_TEXT,_INVERSE=_D["apply"](_RAW,[(e["before"],e["after"],e["count"]) for e in _CONTRACT["edits"]],_CONTRACT["label"])
_D["need"](_D["pin"](_TEXT.encode())==_CONTRACT["effective"],"whole complete new consumer binding")
exec(compile(_TEXT,str(_HERE/"binding.py")+":complete-3271-admission","exec",dont_inherit=True,optimize=0),globals())
BINDING_DERIVATION["whole_original_consumer_inverse"]=_INVERSE
'''
write(OUT/'binding.py',wrapper.encode())

source_basis=(OLD/'tests/f64_retained_optimizer_v2/native_preflight.py').read_bytes()
source_edits=[('modules[name]=binding.load(HERE/(name+".py"),"retained96_complete_source_"+name)','modules[name]=binding.load((SUCCESSOR_HERE if name in ("run","gate_stage") else HERE)/(name+".py"),"retained96_complete_source_"+name)',1),('heptatorch.retained96.complete-source-check.v1','heptatorch.retained96.training-rankn3271.complete-source-check.v1',1)]
source_effective,source_inverse=apply(source_basis,source_edits,'entire original retained96 source gate with explicit3271 paths')
save(OUT/'source-gate-derivation.json',source_inverse)
preflight='''"""All original source/Model/numeric gates plus original lifetime-scope checks."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import adapter
binding=adapter.numeric()
ORIGINAL=adapter.BASE/"native_preflight.py"
raw=binding.read(ORIGINAL)
contract=json.loads(binding.read(HERE/"source-gate-derivation.json"))
binding.need(binding.derive.pin(raw)==contract["original"],"whole original retained96 source gate")
source,inverse=binding.derive.apply(raw,[(x["before"],x["after"],x["count"]) for x in contract["edits"]],contract["label"])
binding.need(binding.derive.pin(source.encode())==contract["effective"],"whole original source gate with explicit new paths")
scope=dict(__name__="retained96_entire_original_source_gate",__file__=str(ORIGINAL),SUCCESSOR_HERE=HERE)
exec(compile(source,str(ORIGINAL)+":explicit3271-consumer","exec",dont_inherit=True,optimize=0),scope)
dependency=binding.load(HERE/"dependency_admission.py","retained96_actual_execution_dependency_admission")
DERIVATION=dict(whole_original_source_gate_inverse=inverse,original96_and_Model_numeric_predicates_unchanged=True)
def main():
 proof=dependency.check(binding,sys.modules["engine"])
 result=scope["main"]()
 output=Path(sys.argv[sys.argv.index("--output")+1])
 binding.save(output/"execution-dependencies.json",proof)
 return result
if __name__=="__main__":main()
'''
write(OUT/'native_preflight.py',preflight.encode())
write(OUT/'README.md',b'''# Original retained96 on the observed training and rank-n3271 image

This consumer runs all96 original retained-target optimizer cases on the actually observed3271 ELF. The full13141-byte numeric engine, original coordinator, Model84 words/eight tables, every raw Owner/frame/mapping predicate and original3600-second resource gate remain unchanged. Native and pure phases are independent actual executions.

The entire4470-byte original consumer binding is explicitly invertible. Its only candidate admission is the unchanged shared3271 binding, which calls the unchanged original root admission reader and validates both complete producer trees, all source phases, products and modes. No paired-reader facade is supplied. The complete original root inverse replaces the old candidate-specific pair inverse. The physical original Torch reference directory remains unchanged.

The original three lifetime callable objects are restored in the effective engine scope. The same full execution-global check and three deletion controls remain mandatory before source admission. Previous3150 numeric failures and v3 packaging failures remain in the repository.

The candidate source is10787059 bytes/88fe1ff0c9802552246e77efceb946c99c66486b39b829450f8b9ba097500a55. The actual ELF is12210176 bytes/6acae82ef12e0151621cf2bd1f37bfbbe4a999eab2e51323441900f173cbf571. The complete1203-byte observed profile is6d6eb7610c005743b1a25466f0d91c4a7d7c207338ab145e592c7f13b6c5bd09. None of the earlier3151/3168 outcomes qualifies this new population.
''')
save(OUT/'derivations.json',dict(schema='heptatorch.retained96.training-rankn3271.consumer.v1',whole_original_binding_inverse=derivation,whole_original_source_gate_inverse=source_inverse,complete_numeric_engine=dict(bytes=13141,sha256='f66c58c674d4a7a356984f995423c3628a346f860f9fed6330438951bc5c368c'),unchanged_original_consumers={name:pin((OUT/name).read_bytes()) for name in ('adapter.py','run.py','engine.py','gate_stage.py','dependency_admission.py','scope-derivation.json')},shared_source_commit='f9a618844d7d18ad715d2a762a47c34dd155e62d',all_original_numeric_reference_Owner_lifetime_and_resources_unchanged=True,previous_numerical_qualification_transferred=False))
shared_derivation=json.loads((SHARED/shared_dir/'binding-derivation.json').read_bytes())
spec=dict(schema='heptatorch.retained96.training-rankn3271.complete-native-source-lock.v1',candidate_source=shared['source'],candidate_ELF=dict(bytes=12210176,sha256='6acae82ef12e0151621cf2bd1f37bfbbe4a999eab2e51323441900f173cbf571'),candidate_ELF_observed=True,shared_immutable_commit='f9a618844d7d18ad715d2a762a47c34dd155e62d',shared_effective_binding=shared_derivation['effective'],shared_root_admission=shared['admission_sources']['tests/training_rankn3271_native_v1/admission.py'],shared_static_sources=shared_pins,reference_static_sources=old['reference_static_sources'],original_consumer_sources=old_pins,own_sources={p.name:pin(p.read_bytes()) for p in sorted(OUT.iterdir())},actual_profile_still_required=True,actual_observed_profile=shared['observed_profile'],native_qualification=False,previous_numerical_qualification_transferred=False)
save(OUT/'native-source-lock.json',spec)
save(WORK/'generation-report.json',dict(status='PASS_WHOLE_ORIGINAL_CONSUMER_AND_SOURCE_GATE_INVERSES',new_source_files=len(list(OUT.iterdir())),frozen_shared_sources=len(shared_pins),retained_original_sources=len(old_pins),binding=derivation,source_gate=source_inverse,numeric_engine_unchanged=True,original_actual_native_or_Torch_run=False))
print(json.dumps(dict(status='CREATED_COMPLETE_RETAINED96_CONSUMER',path=str(OUT),files=len(list(OUT.iterdir())),shared_sources=len(shared_pins),retained_original_sources=len(old_pins))))
