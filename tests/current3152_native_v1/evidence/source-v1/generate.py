#!/usr/bin/env python3
"""Derive the complete ten-input cold admission without replacing any previous source."""
import hashlib,json,sys,types
from pathlib import Path
R=Path('/tmp/heptatorch-root-empty48-primary-v1/repository')
OLD=R/'tests/current3150_native_v1';H=R/'tests/current3152_native_v1'
H.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(OLD));import derive
SOURCE='281c6a06c73978cab0b4c4bd7c2aebb9495ba66ac76fdeb0337b6ead815152e3'
PARENT='c10a6fbb04ea49ed4ad0d7cb3357786ac6fd35b2bba4f55ae0d255d104d7e2b3'
OLDER='3fa8d7224fb9223b925b8fc4c35cac1fdf33bb5e93d69dfb169f5f6557b93ef0'
PRODUCER='tools/current_runtime/current_f64_sgd_empty_v1'
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def write(name,raw):
 if isinstance(raw,str):raw=raw.encode()
 p=H/name;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.read_bytes()==raw,name
 else:
  with p.open('xb') as f:f.write(raw)
be=[
 ('Explicit whole3150 nine-source composition','Explicit whole3152 ten-source composition',1),
 ('SOURCE="'+PARENT+'"','SOURCE="'+SOURCE+'"',1),
 ('PARENT="'+OLDER+'"','PARENT="'+PARENT+'"',1),
 ('tools/current_runtime/current_f64_retained_optimizer_v1/compose.py',PRODUCER+'/compose.py',1),
 ('"parent-source","parent3146"','"parent-source","parent3147","parent3146"',1),
 ('heptatorch.current3150.complete-native.source-lock.v1','heptatorch.current3152.complete-native.source-lock.v1',1),
 ('bytes=10302012','bytes=10305105',2),
 ('report["functions"]==3150','report["functions"]==3152',1),
 ('functions=3150','functions=3152',1),
 ('retained_current_whole3150_composition','empty_current_whole3152_composition',1),
 ('composer.compose(parent_source,PARENT3146,','composer.compose(parent_source,PARENT3147,PARENT3146,',1),
 ('ACTUAL_AGGREGATE=args.aggregate,PARENT3146=args.parent3146','ACTUAL_AGGREGATE=args.aggregate,PARENT3147=args.parent3147,PARENT3146=args.parent3146',1),
 ('explicit-nine-complete-sources','explicit-ten-complete-sources',1),
 ('heptatorch.current3150.complete-native.observed-paired-cold.v1','heptatorch.current3152.complete-native.observed-paired-cold.v1',1),
 ('first["functions"]==3150','first["functions"]==3152',1),
 ('complete_current3150_paired_cold_admission','complete_current3152_paired_cold_admission',1),
 ('Actual3150 full nine-input composition','Actual3152 full ten-input composition',1)]
pe=[
 ('"tools/current_runtime/current_f64_retained_optimizer_v1/','"'+PRODUCER+'/',3),
 (PARENT,SOURCE,2),(OLDER,PARENT,2),
 ('"parent3146", "parent3143"','"parent3147", "parent3146", "parent3143"',1),
 ('args.seed_parent, args.parent3146,','args.seed_parent, args.parent3147, args.parent3146,',1),
 ('    proof = json.loads(binding.read(folder / "paired-build-inverse.json"))','    retained = json.loads(binding.read(folder / "basis3150-inverse.json"))\n    proof = json.loads(binding.read(folder / "paired-build-inverse.json"))',1),
 ('        (proof, "basis-paired3147.py", "paired-build-derived.py")):','        (retained, "basis-paired3147.py", "basis-paired3150.py"),\n        (proof, "basis-paired3150.py", "paired-build-derived.py")):',1),
 ('entire2806-to3125-to3131-to3143-to3146-to3147-to3150 paired builder bytes','entire2806-to3125-to3131-to3143-to3146-to3147-to3150-to3152 paired builder bytes',1),
 ('complete3147_to3150=proof)','complete3147_to3150=retained, complete3150_to3152=proof)',1),
 ('heptatorch.current-f64-retained-optimizer3150.paired-build.v1','heptatorch.current-f64-sgd-empty3152.paired-build.v1',1),
 ('PASS_CURRENT_F64_RETAINED_OPTIMIZER3150_PAIRED_COLD_BUILD_ONLY','PASS_CURRENT_F64_SGD_EMPTY3152_PAIRED_COLD_BUILD_ONLY',1),
 ('report["functions"] == 3150','report["functions"] == 3152',1),
 ('heptatorch.current3150.complete-native.complete-paired-cold-readback.v1','heptatorch.current3152.complete-native.complete-paired-cold-readback.v1',1)]
edits={'binding':be,'paired_readback':pe};proofs={}
for name,var in [('binding','_effective'),('paired_readback','source')]:
 raw=(OLD/(name+'.py')).read_bytes();prior={'__name__':'complete3152_previous_'+name,'__file__':str(H/(name+'.py'))}
 exec(compile(raw,str(OLD/(name+'.py')),'exec',dont_inherit=True,optimize=0),prior)
 original=prior[var].encode();effective,proof=derive.apply(original,edits[name],'whole3150-to3152 complete '+name);proofs[name]=proof
 body=f'''"""Whole3150 admission extended to3152 with all seven paired layers."""
import json
from pathlib import Path
import derive
ROOT_BEFORE=Path(__file__).resolve().parents[2]
PRIOR=ROOT_BEFORE/"tests/current3150_native_v1/{name}.py"
raw=PRIOR.read_bytes()
derive.need(derive.pin(raw)=={pin(raw)!r},"entire original3150 wrapper")
prior=dict(__name__="complete3152_previous_{name}",__file__=str(Path(__file__).resolve()))
exec(compile(raw,str(PRIOR),"exec",dont_inherit=True,optimize=0),prior)
previous=prior["{var}"].encode()
derive.need(derive.pin(previous)=={pin(original)!r},"whole original3150 effective source")
edits=json.loads({json.dumps(edits[name],separators=(',',':'))!r})
{var},proof=derive.apply(previous,edits,"whole3150-to3152 complete {name}")
derive.need(derive.pin({var}.encode())=={pin(effective.encode())!r} and PRIOR.read_bytes()==raw,"entire previous inverse and unchanged source")
'''
 if name=='binding':body+='BINDING_DERIVATION=dict(complete_previous_wrapper=derive.pin(raw),complete_previous_binding_inverse=prior["BINDING_DERIVATION"],complete_current_inverse=proof,reference_producer_physical_path_unchanged=True,all_original_numeric_Owner_and_resource_predicates_unchanged=True)\nexec(compile(_effective,str(PRIOR)+":complete3152-admission","exec",dont_inherit=True,optimize=0),globals())\n'
 else:body+='DERIVATION=dict(complete_previous_wrapper=derive.pin(raw),complete_previous_reader_inverse=prior["DERIVATION"],complete_current_reader_inverse=proof)\nscope=dict(__name__="complete3152_whole_paired_reader",__file__=str(Path(__file__).resolve()))\nexec(compile(source,str(Path(__file__).resolve())+":effective","exec",dont_inherit=True,optimize=0),scope)\nsource_paths=scope["source_paths"]\npaired_readback=scope["paired_readback"]\n'
 compile(body,str(H/(name+'.py')),'exec',dont_inherit=True,optimize=0);write(name+'.py',body)
for name in ['adapter.py','derive.py']:write(name,(OLD/name).read_bytes())
original=(R/'tests/unified3131_sgd_saved_v2/observe_build.py').read_bytes()
oe=[('heptatorch.unified3131.sgd-saved.observed-paired-cold.v1','heptatorch.current3152.complete-native.observed-paired-cold.v1',1)]
eff,proof=derive.apply(original,oe,'whole original observed3152 profile entry');proofs['observe_build']=proof
body=f'''#!/usr/bin/env python3
"""Observe complete3152 paired cold products without executing the application."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import adapter
binding=adapter.install()
ORIGINAL=adapter.BASE/"observe_build.py"
raw=binding.read(ORIGINAL,{pin(original)['sha256']!r})
source,DERIVATION=binding.derive.apply(raw,{oe!r},"whole original observed3152 profile entry")
binding.need(binding.derive.pin(source.encode())=={pin(eff.encode())!r},"whole actual observe entry")
scope=dict(__name__="complete3152_observe",__file__=str(HERE/"observe_build.py"))
exec(compile(source,str(ORIGINAL)+":complete3152","exec",dont_inherit=True,optimize=0),scope)
main=scope["main"]
if __name__=="__main__":raise SystemExit(main())
''';write('observe_build.py',body)
oldcheck=(OLD/'check.py').read_bytes()
ce=[('shared3150','shared3152',1),(PARENT,SOURCE,1),(OLDER,PARENT,1),('"parent-source","parent3146"','"parent-source","parent3147","parent3146"',1),('complete nine source arguments','complete ten source arguments',1),('whole exact3150 and3147 source identities','whole exact3152 and3150 source identities',1),('("paired-build-inverse.json","basis-paired3147.py","paired-build-derived.py"),("build-wrapper-inverse.json","basis-wrapper3147.py","build.py")','("basis3150-inverse.json","basis-paired3147.py","basis-paired3150.py"),("paired-build-inverse.json","basis-paired3150.py","paired-build-derived.py"),("launcher-origin.json","basis-launcher3150.py","build.py")',1),('heptatorch.current3150.shared-native.source.v1','heptatorch.current3152.shared-native.source.v1',1),('complete_six_builder_and_launcher_inverses','complete_seven_builder_and_launcher_inverses',1)]
check,p=derive.apply(oldcheck,ce,'whole original3150 source check plus seventh builder');proofs['check']=p
write('check.py',check)
write('derivations.json',json.dumps(dict(schema='heptatorch.current3152.complete-inverses.v1',**proofs),indent=2,sort_keys=True)+'\n')
write('execution-lock.json',json.dumps(dict(schema='heptatorch.current3152.complete-native.observed-paired-cold.v1',status='PENDING_COMPLETE_READER',source=dict(bytes=10305105,sha256=SOURCE),observed_by_complete_reader=False,numerical_qualification=False,native_first=None,native_second=None),indent=2,sort_keys=True)+'\n')
oldlock=json.loads((OLD/'source-lock.json').read_bytes());originals=dict(oldlock['original_sources'])
for name in oldlock['own_sources']:originals[str((OLD/name).relative_to(R))]=pin((OLD/name).read_bytes())
production={str(p.relative_to(R)):pin(p.read_bytes()) for p in sorted((R/PRODUCER).iterdir()) if p.is_file()}
lock=dict(schema='heptatorch.current3152.complete-native.source-lock.v1',source=dict(bytes=10305105,sha256=SOURCE),parent=dict(bytes=10302012,sha256=PARENT),original_sources=originals,complete_composition_producers=production,own_sources=['adapter.py','binding.py','paired_readback.py','derive.py','observe_build.py','check.py','source-lock.json','execution-lock.json','derivations.json'],reference_physical_source='tests/unified3131_sgd_saved_v2',full_build_observation_required=True,no_ELF_predicted=True,all_original_numeric_Owner_resource_and_failure_predicates_unchanged=True,previous_image_qualification_transferred=False,numerical_qualification=False)
write('source-lock.json',json.dumps(lock,indent=2,sort_keys=True)+'\n')
write('evidence/source-v1/generate.py',Path(__file__).read_bytes())
write('evidence/source-v1/edits.json',json.dumps(dict(**edits,observe_build=oe,check=ce),indent=2)+'\n')
print(json.dumps(dict(status='GENERATED_SEVEN_LAYER_ADMISSION_SOURCE',original_sources=len(originals),production=len(production),effective={k:v['effective'] for k,v in proofs.items()})))
