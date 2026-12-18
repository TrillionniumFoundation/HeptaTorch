#!/usr/bin/env python3
"""Freeze a distinct training binding from the complete original3271 implementation."""
import ast, hashlib, json, os, stat, sys
from pathlib import Path

BASE=Path('/tmp/HeptaTorch-training-rankn3271-shared-source-v1/repository')
OLD=BASE/'tests/training_rankn3271_shared_v1'
ROOT=Path('/tmp/HeptaTorch-training-joint3368-shared-source-v1/repository-v2')
HERE=ROOT/'tests/training_joint3368_shared_v1'
PROFILE=Path('/tmp/heptatorch-root-empty48-primary-v1/recovery/joint3368-actual-execution-lock.json')
PHASH='c51f6c010f72e7afcd0370551ffce088d98b114f3af1536f0a15a1aaa0a87c35'
OLDHASH='6d6eb7610c005743b1a25466f0d91c4a7d7c207338ab145e592c7f13b6c5bd09'
SOURCE='5652f9c16954f41c17ab67f0b2a9aad674cdfcb8208a502ba92c596c87a7169c'
PARENT='bc040a9fe493c4e3ac94d959a82414c1f0df10f0efb9df39954e16465eae7548'

def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b,mode=0o600):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():need(p.read_bytes()==b and stat.S_IMODE(p.stat().st_mode)==mode,'create or exact whole bytes+mode '+str(p))
 else:
  with p.open('xb') as f:f.write(b)
  p.chmod(mode)
def apply(raw,edits,label):
 s=raw.decode()
 for a,b,n in edits:
  need(s.count(a)==n and b not in s,label+' forward cardinality: '+a[:90]);s=s.replace(a,b)
 reverse=s
 for a,b,n in reversed(edits):
  need(reverse.count(b)==n,label+' inverse cardinality: '+b[:90]);reverse=reverse.replace(b,a)
 need(reverse.encode()==raw,label+' complete original bytes')
 return s.encode(),dict(basis=pin(raw),effective=pin(s.encode()),whole_original_source_inverse=True,label=label,edits=[dict(before=a,after=b,count=n) for a,b,n in edits])
def functions(raw):
 s=raw.decode();return {n.name:ast.get_source_segment(s,n) for n in ast.parse(s).body if isinstance(n,ast.FunctionDef)}

profile_raw=PROFILE.read_bytes();profile=json.loads(profile_raw)
need(pin(profile_raw)==dict(bytes=1202,sha256=PHASH),'whole actually observed3368 profile')
need(profile['status']=='PASS_OBSERVED_COMPLETE_PAIR' and profile['source']==dict(bytes=11037028,sha256=SOURCE) and profile['native_application_executed'] is False and profile['numerical_qualification_transferred'] is False,'cold observation only')
observer_before={p.name:pin(p.read_bytes()) for p in HERE.iterdir() if p.is_file()}
oldlockraw=(OLD/'source-lock.json').read_bytes();oldlock=json.loads(oldlockraw)
oldproofraw=(OLD/'binding-derivation.json').read_bytes();oldproof=json.loads(oldproofraw)
raw3168=(OLD/'basis-binding3168.py').read_bytes()
raw3271,previous_inverse=apply(raw3168,[(e['before'],e['after'],e['count']) for e in oldproof['edits']],'entire original3168 to actual3271 shared binding')
need(pin(raw3168)==oldproof['basis'] and pin(raw3271)==oldproof['effective'],'original complete3271 effective binding')
need(pin(raw3271)==dict(bytes=9851,sha256='45572605bce58039e1974157b275d530da05ef23d156df03c0e70fc197680e81'),'actual original3271 implementation')
oldfn=functions(raw3271)
edits=[]
def edit(a,b,n=1):edits.append((a,b,n))
edit('"""Explicit3271 admission through the complete original paired-product reader.', '"""Explicit3368 admission through the complete original dense paired-product reader.')
edit('SOURCE="88fe1ff0c9802552246e77efceb946c99c66486b39b829450f8b9ba097500a55"\nPARENT="629078674e236094125daee352f51151400bcf5bfafa52deb987951295a48a39"\nCOMPOSER="tools/current_runtime/f64_training_rankn_union_v1/produce.py"',f'SOURCE="{SOURCE}"\nPARENT="{PARENT}"\nCOMPOSER="tools/current_runtime/f64_training_joint3368_v2/compose.py"')
new_source='''def source_spec():
 value=json.loads(read(SUCCESSOR_HERE/"source-lock.json"))
 need(value["schema"]=="heptatorch.training-joint3368.shared-native.source-lock.v1" and value["source"]==dict(bytes=11037028,sha256=SOURCE),"one explicitly fixed new candidate source")
 previous=json.loads(read(SUCCESSOR_HERE/"basis-source-lock3271.json","@@OLDLOCK@@"))
 need(value["original_sources"]==previous["original_sources"],"the entire original training helper census is retained without omissions")
 for path,want in value["original_sources"].items():need(identity(ROOT/path)==want,"every complete frozen original helper "+path)
 observer_raw=read(SUCCESSOR_HERE/"observer-source-lock.json","d3b391ae4b33e661c572399b781bafac45ab0781e23f816f68327e522eeb37aa")
 observer=json.loads(observer_raw);prefix=SUCCESSOR_HERE.relative_to(ROOT).as_posix()+"/"
 expected={prefix+name:want for name,want in observer["files"].items()}
 expected[prefix+"observer-source-lock.json"]=dict(bytes=len(observer_raw),sha256=sha(observer_raw))
 need(value["admission_sources"]==expected,"the complete unchanged ten-file actual observer and both reader inverses")
 for path,want in value["admission_sources"].items():need(identity(ROOT/path)==want,"every complete unmodified admission source "+path)
 for path,want in value["own_sources"].items():need(identity(SUCCESSOR_HERE/path)==want,"every complete shared binding source "+path)
 need(value["observed_profile"]==dict(bytes=1202,sha256="@@PROFILE@@"),"actual root observation is frozen without predicting an ELF")
 return value'''.replace('@@OLDLOCK@@',pin(oldlockraw)['sha256']).replace('@@PROFILE@@',PHASH)
edit(oldfn['source_spec'],new_source)
edit(oldfn['native_admission'],'''def native_admission():
 spec=source_spec()
 module=load(SUCCESSOR_HERE/"admission.py","training_joint3368_unchanged_complete_admission")
 need(module.SOURCE==dict(bytes=11037028,sha256=SOURCE),"entire actual admission has the same candidate")
 module.validate_inverse()
 return module''')
checkprofile=oldfn['_check_profile'].replace(OLDHASH,PHASH).replace('actually observed3271','actually observed3368').replace('training-rankn3271','training-joint3368').replace('==3271','==3368').replace('bytes=10787059','bytes=11037028')
edit(oldfn['_check_profile'],checkprofile)
edit('proof["schema"]=="heptatorch.training-rankn3271.complete-paired-readback.v1"','proof["schema"]=="heptatorch.training-joint3368.complete-paired-readback.v1"')
edit(oldfn['profile'],oldfn['profile'].replace(OLDHASH,PHASH))
bind=oldfn['bind_with_profile'].replace('dict(functions=3271','dict(functions=3368').replace('complete_current3271_paired_cold_admission=admitted','complete_current3368_paired_cold_admission=admitted')
bind=bind.replace('Actual3271 complete training and rank-n producers, all original source phases and both complete fresh cold trees. Every numerical population remains independent.','Actual3368 complete source admission with three whole parent identities and inverses, original ScalarType routing, dense28 partition, and both complete fresh cold trees. The original parent producers were not regenerated here. Every numerical population remains independent.')
edit(oldfn['bind_with_profile'],bind)
effective,proof=apply(raw3271,edits,'entire3271 binding to actual3368 dense-pair admission and exact physical capture')
retained=('need','sha','identity','read','save','load','arguments','configure','source_paths','capture_map','native_modules','bind')
newfn=functions(effective);need(all(oldfn[n]==newfn[n] for n in retained),'all complete original numeric/Owner helper and capture implementations unchanged')
compile(effective,'current3368-effective','exec',dont_inherit=True,optimize=0)
wrapper=b'''"""Two complete binding inverses, unchanged numerical primitives, actual3368 admission."""
import json
from pathlib import Path
import derive
_SHARED=Path(__file__).resolve().parent
_old=(_SHARED/"basis-binding3168.py").read_bytes()
_previous=json.loads((_SHARED/"original-binding3271-derivation.json").read_bytes())
derive.need(derive.pin(_old)==_previous["basis"],"complete original3168 source")
_basis,_prior_inverse=derive.apply(_old,[(e["before"],e["after"],e["count"]) for e in _previous["edits"]],"complete original3168 to original3271 binding")
derive.need(derive.pin(_basis.encode())==_previous["effective"] and _basis.encode()==(_SHARED/"basis-binding3271.py").read_bytes(),"whole original3271 source and prior inverse")
_proof=json.loads((_SHARED/"binding-derivation.json").read_bytes())
derive.need(derive.pin(_basis.encode())==_proof["basis"],"complete original3271 binding")
_effective,BINDING_DERIVATION=derive.apply(_basis.encode(),[(e["before"],e["after"],e["count"]) for e in _proof["edits"]],"complete3271 binding with explicit actual3368 dense admission")
derive.need(derive.pin(_effective.encode())==_proof["effective"],"complete effective shared binding and whole inverse")
BINDING_DERIVATION["complete_previous_binding_inverse"]=_prior_inverse
exec(compile(_effective,str(_SHARED/"binding.py")+":full-current3368-admission","exec",dont_inherit=True,optimize=0),globals())
'''
oldcheck=(OLD/'check.py').read_bytes();newcheck=oldcheck.decode().replace('basis-binding3168.py','basis-binding3271.py').replace(OLDHASH,PHASH).replace('heptatorch.training-rankn3271.shared-source-check.v1','heptatorch.training-joint3368.shared-source-check.v1')
check_edits=[('basis-binding3168.py','basis-binding3271.py',1),(OLDHASH,PHASH,1),('heptatorch.training-rankn3271.shared-source-check.v1','heptatorch.training-joint3368.shared-source-check.v1',1)]
newcheck,checkproof=apply(oldcheck,check_edits,'entire original3271 source check with new whole actual profile')
files={
 'basis-binding3168.py':raw3168,'basis-binding3271.py':raw3271,'original-binding3271-derivation.json':oldproofraw,
 'basis-source-lock3271.json':oldlockraw,'binding.py':wrapper,'binding-derivation.json':encode(proof),
 'derive.py':(OLD/'derive.py').read_bytes(),'execution-lock.json':profile_raw,
 'basis-check3271.py':oldcheck,'check.py':newcheck,'check-derivation.json':encode(checkproof),
 'README.md':('''# Complete3368 training binding

This binding preserves the complete original3271 shared implementation through an explicit whole-file inverse. Its original3168 inverse and all174 original helper files are also retained. The original numeric, Owner, protocol, reference and resource implementations are unchanged.

The new admission is the frozen complete3368 dense paired-product reader. It reads the full source admission, three whole parent identities and inverses, all63 cold inputs, all91 actual products and modes in both fresh28-unit builds, every original process receipt, and every input again. The original parent producers were not rerun by this source composition; no earlier numerical qualification is inherited.

`arguments`, `configure`, `source_paths`, `capture_map`, `profile`, `bind_with_profile`, `bind`, and the complete original primitive helpers keep their existing interfaces. The six required path flags are `--binary`, `--build-report`, `--aggregate`, `--paired-report`, `--build-repository`, and `--execution-lock`, plus `--execution-lock-sha256`.

The observer-source-lock.json and its nine source files remain byte-identical to the completed observer. The separate source-lock.json freezes this training binding. The included execution-lock.json is the full actual root observer result, not a projected or predicted identity. All cold-only flags remain false for native application execution, Torch, and transferred numerical qualification.

Each native or pure consumer rereads the original physical observer inputs, then independently invokes the full admission on the same actual pair. Equal bytes at different composition paths are not accepted. Each numerical population must subsequently execute and pass separately on this image.
''').encode()}
for name,raw in files.items():put(HERE/name,raw)
for name,want in oldlock['original_sources'].items():
 source=BASE/name;raw=source.read_bytes();need(pin(raw)==want,'whole original source before copy '+name)
 put(ROOT/name,raw,stat.S_IMODE(source.stat().st_mode))
observer=json.loads((HERE/'observer-source-lock.json').read_bytes());prefix=HERE.relative_to(ROOT).as_posix()+'/'
admission={prefix+n:p for n,p in observer['files'].items()};admission[prefix+'observer-source-lock.json']=pin((HERE/'observer-source-lock.json').read_bytes())
lock=dict(schema='heptatorch.training-joint3368.shared-native.source-lock.v1',source=profile['source'],observed_profile=pin(profile_raw),original_sources=oldlock['original_sources'],admission_sources=admission,own_sources={n:pin(b) for n,b in sorted(files.items())},all_original_numeric_Owner_reference_and_resource_files_unchanged=True)
put(HERE/'source-lock.json',encode(lock))
need(all(pin((HERE/n).read_bytes())==w for n,w in observer_before.items()),'all frozen observer and admission files unchanged')
summary=dict(status='PASS_PREPARED_COMPLETE3368_SHARED_SOURCE_ONLY',previous_binding=pin(raw3271),effective_binding=pin(effective),whole_binding_edits=len(edits),whole_check_edits=len(check_edits),original_helpers=len(lock['original_sources']),original_helper_bytes=sum(w['bytes'] for w in lock['original_sources'].values()),new_shared_files=len(files)+1,admission_files=len(admission),actual_observed_profile=pin(profile_raw),retained_full_helpers=list(retained),frozen_observer_unchanged=True,physical_H_cold_admission_executed=False,native_executed=False,Torch_executed=False)
put(HERE/'evidence/binding-source-v1/preparation.json',encode(summary));print(json.dumps(summary,sort_keys=True))
