#!/usr/bin/env python3
import ast,hashlib,importlib.util,json,pathlib,sys

W=pathlib.Path(__file__).resolve().parent
OLD=pathlib.Path('/tmp/HeptaTorch-union3168-shared-binding-v1/repository')
R=W/'repository';H=R/'tests/training_rankn3271_shared_v1'
DATA=json.loads((W/'admission-inputs-v1.json').read_bytes())
PRIOR_OWN=json.loads((W/'draft-source-v1/manifest.json').read_bytes())
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def put(path,raw,mode=0o600):
 if isinstance(raw,str):raw=raw.encode()
 path.parent.mkdir(parents=True,exist_ok=True)
 if path.exists():
  old=path.read_bytes()
  if old!=raw:
   assert path.parent==H and pin(old)==PRIOR_OWN[path.name],('exact owned unpublished source revision',str(path))
   path.write_bytes(raw)
 else:
  with path.open('xb') as f:f.write(raw)
  path.chmod(mode)
 return pin(raw)
def dump(value):return json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n'
old_lock=json.loads((OLD/'tests/current3168_native_v1/source-lock.json').read_bytes())
original=dict(old_lock['original_sources'])
consumer_lock_raw=(OLD/'tests/current_training_union_binary_v1/source-lock.json').read_bytes()
assert pin(consumer_lock_raw)['sha256']=='a9d7c46b5c292beafeb25406a8ef8e364e50be57a450c12a4343fe28b127e308'
consumer_frozen=json.loads(consumer_lock_raw)['frozen_sources']
original.update({'tests/current3168_native_v1/'+p:consumer_frozen['tests/current3168_native_v1/'+p] for p in old_lock['own_sources']})
original['tests/current3168_native_v1/source-lock.json']=pin((OLD/'tests/current3168_native_v1/source-lock.json').read_bytes())
for rel,want in original.items():
 raw=(OLD/rel).read_bytes();assert pin(raw)==want,(rel,pin(raw),want);put(R/rel,raw)
admission_sources={}
for rel,content in DATA['files'].items():admission_sources[rel]=put(R/rel,content)
sys.path.insert(0,str(OLD/'tests/current3168_native_v1'))
spec=importlib.util.spec_from_file_location('whole_original3168_effective_binding',OLD/'tests/current3168_native_v1/binding.py')
m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
basis=m._effective
assert pin(basis.encode())==dict(bytes=8219,sha256='4f9f0fcc9d27e22afb7ad58b6abfd1d627c29c7f829e2e7b712ead60bc31c498')
put(H/'basis-binding3168.py',basis)
put(H/'derive.py',(OLD/'tests/current3168_native_v1/derive.py').read_bytes())
put(H/'execution-lock.json',DATA['original_profile'])
profile=json.loads(DATA['original_profile'])
assert pin(DATA['original_profile'].encode())==dict(bytes=1203,sha256='6d6eb7610c005743b1a25466f0d91c4a7d7c207338ab145e592c7f13b6c5bd09')
edits=[]
text=basis
def edit(before,after,count=1):
 global text
 assert text.count(before)==count,(before[:80],text.count(before),count)
 assert after not in text,after[:80]
 text=text.replace(before,after)
 edits.append(dict(before=before,after=after,count=count))
def replace_function(name,after):
 node=next(n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef) and n.name==name)
 edit(ast.get_source_segment(text,node),after.rstrip())

edit('Explicit whole3168 fifteen-source composition and both complete original cold builds.','Explicit3271 admission through the complete original paired-product reader.')
edit('SOURCE="d3d3815178172ee96f92abf9bfb8eac4462a744469c4b09ba7c9c385dc2d4a09"','SOURCE="88fe1ff0c9802552246e77efceb946c99c66486b39b829450f8b9ba097500a55"')
edit('PARENT="78da6325064c97f3626aafeb6baf564feae41c0ddfccdd348bf5bf4fd07d1e88"','PARENT="629078674e236094125daee352f51151400bcf5bfafa52deb987951295a48a39"')
edit('COMPOSER="tools/current_runtime/f64_training_union_v2/compose.py"','COMPOSER="tools/current_runtime/f64_training_rankn_union_v1/produce.py"')
old_fields=next(line for line in text.splitlines() if line.startswith('FIELDS='))
edit(old_fields,'FIELDS=("binary","build-report","aggregate","paired-report","build-repository","execution-lock")')
replace_function('source_spec',r'''
def source_spec():
 value=json.loads(read(SUCCESSOR_HERE/"source-lock.json"))
 need(value["schema"]=="heptatorch.training-rankn3271.shared-native.source-lock.v1" and value["source"]==dict(bytes=10787059,sha256=SOURCE),"one explicitly fixed new candidate source")
 for path,want in value["original_sources"].items():need(identity(ROOT/path)==want,"every complete frozen original helper "+path)
 for path,want in value["admission_sources"].items():need(identity(ROOT/path)==want,"every complete unmodified root admission source "+path)
 for path,want in value["own_sources"].items():need(identity(SUCCESSOR_HERE/path)==want,"every complete shared binding source "+path)
 need(value["observed_profile"]==dict(bytes=1203,sha256="6d6eb7610c005743b1a25466f0d91c4a7d7c207338ab145e592c7f13b6c5bd09"),"actual root observation is frozen without predicting an ELF")
 return value
''')
replace_function('source_paths',r'''
def source_paths():
 spec=source_spec()
 paths={ROOT/p for p in spec["original_sources"]}|{ROOT/p for p in spec["admission_sources"]}|{SUCCESSOR_HERE/p for p in spec["own_sources"]}
 paths.add(SUCCESSOR_HERE/"source-lock.json")
 if _ARGS is not None:
  observed=profile(_ARGS);proof=_observed_capture(observed)
  paths.update(Path(p) for p in proof["actual"]["inputs"])
  paths.update(Path(p) for p in proof["all_observer_sources"])
  paths.update((Path(observed["complete_readback"]["path"]),_ARGS.execution_lock))
 return sorted(paths)
''')
replace_function('original_binding',r'''
def native_admission():
 spec=source_spec()
 module=load(ROOT/"tests/training_rankn3271_native_v1/admission.py","training_rankn3271_unchanged_root_complete_admission")
 need(module.SOURCE==dict(bytes=10787059,sha256=SOURCE),"entire root admission has the same candidate")
 module.validate_inverse()
 return module

def _check_profile(value):
 frozen=json.loads(read(SUCCESSOR_HERE/"execution-lock.json","6d6eb7610c005743b1a25466f0d91c4a7d7c207338ab145e592c7f13b6c5bd09"))
 need(value==frozen,"the complete actually observed3271 execution profile, without projections")
 need(value["schema"]=="heptatorch.training-rankn3271.observed-pair.v1" and value["status"]=="PASS_OBSERVED_COMPLETE_PAIR" and value["functions"]==3271 and value["math_profile"]=="avx2_ha" and value["source"]==dict(bytes=10787059,sha256=SOURCE),"explicit actual new source and math profile")
 need(value["native_application_executed"] is False and value["Torch_executed"] is False and value["numerical_qualification_transferred"] is False,"cold qualification remains separate from every numerical population")
 return value

def _observed_capture(observed):
 expected=observed["complete_readback"];path=Path(expected["path"])
 raw=read(path,expected["sha256"]);need(len(raw)==expected["bytes"],"entire original root admission proof")
 proof=json.loads(raw);actual=proof["actual"]
 need(proof["schema"]=="heptatorch.training-rankn3271.complete-paired-readback.v1" and proof["status"]=="PASS_COMPLETE_ACTUAL_PAIR_READBACK" and proof["all_original_source_products_modes_and_processes_read"] is True,"complete original observed product and source census")
 need(proof["native_application_executed"] is False and proof["Torch_executed"] is False and proof["numerical_qualification_transferred"] is False,"no parent numerical qualification transferred")
 need(actual["source"]==observed["source"] and actual["native"]==observed["native"] and actual["report"]==observed["paired_report"] and actual["units_per_build"]==observed["units"] and actual["products_per_build"]==observed["products"] and actual["cold_builds_repeated"] is False,"actual complete root proof matches the frozen image")
 for mapping in (actual["inputs"],proof["all_observer_sources"]):
  for name,want in mapping.items():
   path=Path(name);need(path.is_absolute(),"every captured original path is explicitly absolute")
   need(identity(path)==want,"every complete physical original admission input "+name)
 return proof
''')
replace_function('profile',r'''
def profile(args):
 source_spec()
 need(args.execution_lock_sha256=="6d6eb7610c005743b1a25466f0d91c4a7d7c207338ab145e592c7f13b6c5bd09","explicit whole actual execution-profile pin")
 original=_check_profile(json.loads(read(args.execution_lock,args.execution_lock_sha256)))
 value=dict(original)
 value["native_first"]=dict(ELF=original["native"],report=original["builds"]["native-first"])
 value["native_second"]=dict(ELF=original["native"],report=original["builds"]["native-second"])
 value["native_units"]=original["units"];value["native_processes"]=original["units"]+1
 value["complete_original_observed_profile"]=original
 return value
''')
replace_function('bind_with_profile',r'''
def bind_with_profile(args,observed):
 configure(args);source_spec();need(observed==profile(args),"the complete actual profile supplied to the shared reader")
 original=native_admission();paired=args.paired_report.parent
 need(args.binary==paired/"native-first/heptatorch" and args.build_report==paired/"native-first/build.json" and args.aggregate==paired/"composed/aggregate.hepta" and args.paired_report==paired/"report.json" and args.build_repository==original.REPO,"all explicit original actual cold paths; equal bytes at alternate paths are not substituted")
 need(identity(args.binary)==observed["native"] and identity(args.build_report)==observed["builds"]["native-first"] and identity(args.aggregate)==observed["source"] and identity(args.paired_report)==observed["paired_report"],"all actual complete first image and report identities")
 historical=_observed_capture(observed)
 admitted=original.admit(paired,args.execution_lock,args.execution_lock_sha256)
 need(admitted["source"]==observed["source"] and admitted["native"]==observed["native"] and admitted["report"]==observed["paired_report"] and admitted["units_per_build"]==observed["units"] and admitted["products_per_build"]==observed["products"],"fresh complete original root admission agrees with the original observation")
 captured={str(p) for p in source_paths()}
 need(set(admitted["inputs"])<=captured,"every actual current root-admission input is covered by the full producer capture")
 return dict(functions=3271,source_sha256=SOURCE,native_sha256=admitted["native"]["sha256"],units=admitted["units_per_build"],processes=admitted["units_per_build"]+1,
  complete_current3271_paired_cold_admission=admitted,complete_original_shared_binding_inverse=BINDING_DERIVATION,
  original_observer_complete_proof=dict(path=observed["complete_readback"]["path"],bytes=observed["complete_readback"]["bytes"],sha256=observed["complete_readback"]["sha256"],inputs=len(historical["actual"]["inputs"])),
  scope="Actual3271 complete training and rank-n producers, all original source phases and both complete fresh cold trees. Every numerical population remains independent.")
''')
inverse=text
for row in reversed(edits):
 assert inverse.count(row['after'])==row['count'],row['after'][:80]
 inverse=inverse.replace(row['after'],row['before'])
assert inverse==basis
derive_record=dict(schema='heptatorch.training-rankn3271.shared-binding.whole-inverse.v1',basis=pin(basis.encode()),effective=pin(text.encode()),edits=edits,whole_previous_binding_inverse=True,entire_root_admission_delegated_without_changes=True,all_original_numeric_Owner_reference_and_resource_files_unchanged=True)
put(H/'binding-derivation.json',dump(derive_record))
binding='''"""Keep the complete training primitives; delegate only cold admission to the full3271 reader."""
import json
from pathlib import Path
import derive
_SHARED=Path(__file__).resolve().parent
_raw=(_SHARED/"basis-binding3168.py").read_bytes()
_proof=json.loads((_SHARED/"binding-derivation.json").read_bytes())
derive.need(derive.pin(_raw)==_proof["basis"],"complete original3168 shared binding")
_effective,BINDING_DERIVATION=derive.apply(_raw,[(e["before"],e["after"],e["count"]) for e in _proof["edits"]],"complete3168 binding with explicit unchanged3271 root cold admission")
derive.need(derive.pin(_effective.encode())==_proof["effective"],"complete effective shared binding and whole inverse")
exec(compile(_effective,str(_SHARED/"binding.py")+":full-current3271-admission","exec",dont_inherit=True,optimize=0),globals())
'''
put(H/'binding.py',binding)
put(H/'README.md','''# Shared training admission for the actual3271 image

This separate binding calls the unmodified `tests/training_rankn3271_native_v1/admission.py::admit(paired, profile_path, profile_sha256)` on every admission. It preserves the old training utilities and original native/Owner modules through a complete-file inverse. It does not rebuild an image or inherit any numerical qualification.

The public API remains `arguments`, `configure`, `source_paths`, `capture_map`, `profile`, `bind_with_profile`, `bind`, `read`, `identity`, `save`, `load`, and `native_modules`. The CLI now accepts the actual binary, first native report, aggregate, paired report, build repository, execution lock, and its SHA. The two complete producer chains and their real physical inputs are read from the exact completed original source/cold receipts, rather than supplied as guessed replacement parent paths.

The root observer's complete original execution lock is retained verbatim. Source capture includes every physical input in its complete cold proof, the actual observer source files, all original numerical primitives, and this entire new binding. Every call still runs the complete original root cold reader; the prior proof is not a substitute for those reads. Product bytes are deliberately included in capture, with the original application output/resource limits unchanged.

The returned profile also supplies the old training `native_first`, `native_second`, `native_units`, and `native_processes` accessors from the original fully checked fields. Every original profile key and the complete original profile dictionary remain present. These are explicit API aliases; the actual execution-lock bytes and the unmodified root `admit` argument are never rewritten.

All numerical populations, Torch provenance, raw frames, full Owner models, error and rollback conditions, and replay comparisons belong to the unchanged independent consumers. No same-image numerical result is claimed by this source package or by the observed cold profile.
''')
check='''#!/usr/bin/env python3
"""Whole source/inverse and explicit observed-profile controls; no native or Torch."""
import argparse,ast,copy,hashlib,json,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import binding
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 binding.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated whole source inspection")
 spec=binding.source_spec();before={str(x):binding.identity(x) for x in binding.source_paths()}
 original=binding.native_admission();root_inverse=original.validate_inverse()
 previous=binding.read(HERE/"basis-binding3168.py").decode();current=binding._effective
 def bodies(s):return {n.name:ast.get_source_segment(s,n) for n in ast.parse(s).body if isinstance(n,ast.FunctionDef)}
 old,new=bodies(previous),bodies(current)
 retained=("need","sha","identity","read","save","load","arguments","configure","capture_map","native_modules","bind")
 binding.need(all(old[n]==new[n] for n in retained),"all retained original helpers and complete native/Owner-module admission are byte-identical")
 profile=json.loads(binding.read(HERE/"execution-lock.json"));binding._check_profile(profile)
 view=binding.profile(types.SimpleNamespace(execution_lock=HERE/"execution-lock.json",execution_lock_sha256="6d6eb7610c005743b1a25466f0d91c4a7d7c207338ab145e592c7f13b6c5bd09"))
 binding.need(view["complete_original_observed_profile"]==profile and all(view[k]==v for k,v in profile.items()) and view["native_first"]==dict(ELF=profile["native"],report=profile["builds"]["native-first"]) and view["native_second"]==dict(ELF=profile["native"],report=profile["builds"]["native-second"]) and view["native_units"]==profile["units"] and view["native_processes"]==profile["units"]+1,"all compatibility accessors derive from the unchanged complete original actual profile")
 rejected=[]
 for name,change in (
  ("source",lambda v:v["source"].update(sha256="0"*64)),
  ("native",lambda v:v["native"].update(sha256="0"*64)),
  ("paired",lambda v:v["paired_report"].update(bytes=v["paired_report"]["bytes"]+1)),
  ("status",lambda v:v.update(status="PENDING_COMPLETE_ACTUAL_COLD_READBACK")),
  ("units",lambda v:v.update(units=v["units"]-1)),
  ("products",lambda v:v.update(products=v["products"]-1)),
  ("scope",lambda v:v.update(numerical_qualification_transferred=True)),
  ("proof",lambda v:v["complete_readback"].update(sha256="0"*64))):
  bad=copy.deepcopy(profile);change(bad)
  try:binding._check_profile(bad)
  except ValueError:rejected.append(name)
  else:raise ValueError("corrupted original execution profile accepted: "+name)
 after={str(x):binding.identity(x) for x in binding.source_paths()};binding.need(before==after,"all complete source inputs unchanged")
 result=dict(schema="heptatorch.training-rankn3271.shared-source-check.v1",status="PASS_COMPLETE_SHARED_SOURCE_ONLY",source=spec["source"],inputs=before,files=len(before),complete_previous_binding_inverse=binding.BINDING_DERIVATION,complete_original_root_admission_inverse=root_inverse,unchanged_original_helpers=list(retained),rejected_profile_controls=rejected,all_complete_inputs_unchanged=True,current_physical_cold_admission_executed=False,native_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
 binding.save(a.output,result);print(json.dumps({k:result[k] for k in ("status","files","rejected_profile_controls","current_physical_cold_admission_executed","native_executed","Torch_executed")}))
if __name__=="__main__":main()
'''
put(H/'check.py',check)
own={p.name:pin(p.read_bytes()) for p in sorted(H.iterdir()) if p.is_file() and p.name!='source-lock.json'}
lock=dict(schema='heptatorch.training-rankn3271.shared-native.source-lock.v1',source=profile['source'],observed_profile=pin(DATA['original_profile'].encode()),original_sources=original,admission_sources=admission_sources,own_sources=own,all_original_numeric_Owner_reference_and_resource_files_unchanged=True)
put(H/'source-lock.json',dump(lock))
for p in H.glob('*.py'):compile(p.read_bytes(),str(p),'exec',dont_inherit=True,optimize=0)
result=dict(status='SOURCE_PREPARED_NOT_EXECUTED',root=str(R),new_source_directory=str(H),old_sources=len(original),root_admission_sources=len(admission_sources),own_sources=len(own)+1,whole_binding_inverse=derive_record,source_files={str(p.relative_to(R)):pin(p.read_bytes()) for p in sorted(H.iterdir()) if p.is_file()},Torch_executed=False,native_executed=False)
put(W/'preparation-v2.json',dump(result))
print(json.dumps({k:result[k] for k in ('status','root','new_source_directory','old_sources','root_admission_sources','own_sources','Torch_executed','native_executed')}))
