#!/usr/bin/env python3
import hashlib,json,sys,types
from pathlib import Path
R=Path('/tmp/HeptaTorch-current3151-shared-source-v1/repository');H=R/'tests/current3151_native_v1';OLD=R/'tests/current3150_native_v1'
sys.path.insert(0,str(H));import derive
SOURCE='3093c9717719a0eca3552d2f087e12e606030e7fad6613fd6b2140d2a3548b00';PARENT='c10a6fbb04ea49ed4ad0d7cb3357786ac6fd35b2bba4f55ae0d255d104d7e2b3'
PRODUCER='tools/current_runtime/current_f64_sgd_strided_v1'
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def write(name,raw):
 if isinstance(raw,str):raw=raw.encode()
 p=H/name
 if p.exists():assert p.read_bytes()==raw,name
 else:p.write_bytes(raw)
edits=json.loads((R.parent/'edits.json').read_bytes());proofs={}
for name in ('binding','paired_readback'):
 raw=(OLD/(name+'.py')).read_bytes();m=types.ModuleType('prior_'+name);m.__file__=str(H/(name+'.py'));sys.modules[m.__name__]=m
 exec(compile(raw,str(OLD/(name+'.py')),'exec',dont_inherit=True,optimize=0),m.__dict__)
 var='_effective' if name=='binding' else 'source';original=m.__dict__[var].encode()
 text,proof=derive.apply(original,edits[name],'whole3150-to3151 shared '+name);proofs[name]=proof
 body=f'''"""Whole original3150 admission and all seven paired-build layers."""
import json
from pathlib import Path
import derive
ROOT_BEFORE=Path(__file__).resolve().parents[2]
PRIOR=ROOT_BEFORE/"tests/current3150_native_v1/{name}.py"
raw=PRIOR.read_bytes()
derive.need(derive.pin(raw)=={pin(raw)!r},"entire frozen previous wrapper")
prior=dict(__name__="shared3151_complete_previous_{name}",__file__=str(Path(__file__).resolve()))
exec(compile(raw,str(PRIOR),"exec",dont_inherit=True,optimize=0),prior)
previous=prior["{var}"].encode()
derive.need(derive.pin(previous)=={pin(original)!r},"entire previous effective source")
edits=json.loads({json.dumps(edits[name],separators=(',',':'))!r})
{var},proof=derive.apply(previous,edits,"whole3150-to3151 shared {name}")
derive.need(derive.pin({var}.encode())=={pin(text.encode())!r} and PRIOR.read_bytes()==raw,"complete inverse and unchanged previous source")
'''
 if name=='binding':
  body+='BINDING_DERIVATION=dict(complete_previous_wrapper=derive.pin(raw),complete_previous_binding_inverse=prior["BINDING_DERIVATION"],complete_current_inverse=proof,reference_producer_physical_path_unchanged=True,all_original_numeric_Owner_and_resource_predicates_unchanged=True)\nexec(compile(_effective,str(PRIOR)+":complete3151-admission","exec",dont_inherit=True,optimize=0),globals())\n'
 else:
  body+='DERIVATION=dict(complete_previous_wrapper=derive.pin(raw),complete_previous_reader_inverse=prior["DERIVATION"],complete_current_reader_inverse=proof)\nscope=dict(__name__="shared3151_whole_paired_reader",__file__=str(Path(__file__).resolve()))\nexec(compile(source,str(Path(__file__).resolve())+":effective","exec",dont_inherit=True,optimize=0),scope)\nsource_paths=scope["source_paths"]\npaired_readback=scope["paired_readback"]\n'
 compile(body,str(H/(name+'.py')),'exec',dont_inherit=True,optimize=0);write(name+'.py',body)
write('adapter.py',(OLD/'adapter.py').read_bytes())
original=(R/'tests/unified3131_sgd_saved_v1/observe_build.py').read_bytes()
obs=[('heptatorch.unified3131.sgd-saved.observed-paired-cold.v1','heptatorch.current3151.complete-native.observed-paired-cold.v1',1)]
eff,p=derive.apply(original,obs,'whole original observed3151 profile entry');proofs['observe_build']=p
body=f'''#!/usr/bin/env python3
"""Observe both complete3151 cold builds; no native or Torch execution."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import adapter
binding=adapter.install()
ORIGINAL=adapter.BASE/"observe_build.py"
raw=binding.read(ORIGINAL,"329ce69a3c97c547c1fd9a152b3ed10400d423d87643be651cf1471a571ce622")
edits=json.loads({json.dumps(obs)!r})
source,DERIVATION=binding.derive.apply(raw,edits,"whole original observed3151 profile entry")
binding.need(binding.derive.pin(source.encode())=={pin(eff.encode())!r},"whole actual observe entry")
scope=dict(__name__="shared3151_complete_observe",__file__=str(HERE/"observe_build.py"))
exec(compile(source,str(ORIGINAL)+":complete3151","exec",dont_inherit=True,optimize=0),scope)
main=scope["main"]
if __name__=="__main__":raise SystemExit(main())
'''
write('observe_build.py',body)
write('derivations.json',json.dumps(dict(schema='heptatorch.shared3151.complete-inverses.v1',**proofs),indent=2,sort_keys=True)+'\n')
write('execution-lock.json',json.dumps(dict(schema='heptatorch.current3151.complete-native.observed-paired-cold.v1',status='PENDING_COMPLETE_READER',source=dict(bytes=10302617,sha256=SOURCE),observed_by_complete_reader=False,numerical_qualification=False,native_first=None,native_second=None),indent=2,sort_keys=True)+'\n')
oldlock=json.loads((OLD/'source-lock.json').read_bytes());originals=dict(oldlock['original_sources'])
for name in oldlock['own_sources']:originals[str((OLD/name).relative_to(R))]=pin((OLD/name).read_bytes())
for name,item in oldlock['complete_composition_producers'].items():originals[name]=item
production={r['path']:{k:r[k] for k in ('bytes','sha256')} for r in json.loads((R.parent/'production-manifest.json').read_bytes())}
lock=dict(schema='heptatorch.current3151.complete-native.source-lock.v1',source=dict(bytes=10302617,sha256=SOURCE),parent=dict(bytes=10302012,sha256=PARENT),original_sources=originals,complete_composition_producers=production,own_sources=['adapter.py','binding.py','paired_readback.py','derive.py','observe_build.py','check.py','source-lock.json','execution-lock.json','derivations.json'],reference_physical_source='tests/unified3131_sgd_saved_v2',full_build_observation_required=True,no_ELF_predicted=True,all_original_numeric_Owner_resource_and_failure_predicates_unchanged=True,previous_image_qualification_transferred=False,numerical_qualification=False)
write('source-lock.json',json.dumps(lock,indent=2,sort_keys=True)+'\n')
print(json.dumps(dict(status='GENERATED_COMPLETE_SEVEN_LAYER_BINDING_SOURCE_ONLY',helpers=len(originals),production=len(production),effective={k:v['effective'] for k,v in proofs.items()})))
