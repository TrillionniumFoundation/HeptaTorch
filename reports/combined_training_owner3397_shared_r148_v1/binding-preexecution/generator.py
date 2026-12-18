#!/usr/bin/env python3
"""Bind the completed3397 whole observer while preserving every original training API."""
import ast,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
I=json.loads((HERE/'inputs.json').read_bytes());OLD=I['old_files']
B=json.loads((HERE/'binding-input.json').read_bytes())
OUT=HERE/'binding';OUT.mkdir(exist_ok=False)
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):
 if isinstance(raw,str):raw=raw.encode()
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def js(v):return json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n'
def put(name,text):
 p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text);return pin(text)
class Derivation:
 def __init__(self,basis):self.basis=basis;self.text=basis;self.edits=[]
 def change(self,before,after,count=1):
  need(before!=after and self.text.count(before)==count and after not in self.text,'unique complete edit '+repr(before[:90]))
  self.text=self.text.replace(before,after);self.edits.append(dict(before=before,after=after,count=count))
 def proof(self,schema):
  inverse=self.text
  for e in reversed(self.edits):
   need(inverse.count(e['after'])==e['count'],'whole inverse cardinality');inverse=inverse.replace(e['after'],e['before'])
  need(inverse==self.basis,'entire original source restored');ast.parse(self.text)
  return dict(schema=schema,basis=pin(self.basis),derived=pin(self.text),edits=self.edits,whole_original_source_inverse=True,original_semantic_checks_removed=0)
def apply(raw,proof):
 need(pin(raw)==proof['basis'],'whole previous stage basis')
 d=Derivation(raw)
 for e in proof['edits']:d.change(e['before'],e['after'],e['count'])
 d.proof('inspection')
 need(pin(d.text)==proof.get('effective',proof.get('derived')),'whole previous effective binding')
 return d.text
profile_raw=B['profile_text'];profile=json.loads(profile_raw);profile_pin=pin(profile_raw)
need(profile_pin==dict(bytes=1209,sha256='2d260f508f31a7f3324449019e746fcc3fbc9b5753ef83c2a1fa48cf0468d80b'),'complete actually observed profile')
need(profile['status']=='PASS_OBSERVED_COMPLETE_PAIR' and profile['functions']==3397 and profile['units']==29 and profile['products']==94,'actual cold profile only')
observer_raw=B['observer_source_lock'];observer=json.loads(observer_raw);observer_pin=pin(observer_raw)
need(observer_pin==dict(bytes=7726,sha256='04c9d5fd3155b655dcaa46e4c6a59a84202ad57d85f6d40d99a84e8ee19fdb74') and len(observer['files'])==50,'entire completed51-file observer census')
base3395=apply(OLD['basis-binding3368.py'],json.loads(OLD['binding-derivation.json']))
need(pin(base3395)==dict(bytes=10810,sha256='3fc57a9ab038736e3c770759a8edb5eb76c216c844c87a362f9e6693441eb937'),'whole materialized3395 effective binding')
d=Derivation(base3395)
changes=[
('Explicit3395 admission through all complete original dense paired-product readers.','Explicit3397 admission through all whole original source readers and both actual dense cold product trees.'),
('fc490a6d79ef389fb86b2fa4ba7a398589ef7931a8bfe0477a0bd8403ea86795','dd5b20e3d5f43402fd264d8d754c30267640ea8448a54a83a2012e2ad5ddeb4a'),
('tools/current_runtime/training_f32_joint3395_v1/compose.py','tools/current_runtime/combined_training_owner3397_r148_v1/compose.py'),
('heptatorch.training-f32-joint3395.shared-native.source-lock.v1','heptatorch.combined3397.shared-native.source-lock.r148.v1'),
('dict(bytes=11117635,sha256=SOURCE)','dict(bytes=11126583,sha256=SOURCE)'),
('2d3e7ac8e71f3286894ebba51f6349841d603ae32bbd3437c117dab13cad8c8a',observer_pin['sha256']),
('the complete unchanged fifteen-file actual observer and all three reader inverses','the complete51-file actual observer and all four complete reader inverses'),
('5eab42505342109fe43c55ae745e47d2a8cc837551d6e70c7de933c1885dbd7d',profile_pin['sha256']),
('dict(bytes=1210,sha256=','dict(bytes=1209,sha256='),
('training_f32_joint3395_unchanged_complete_admission','combined3397_unchanged_complete_admission'),
('the complete actually observed3395 execution profile, without projections','the complete actually observed3397 execution profile, without projections'),
('heptatorch.training-f32-joint3395.observed-pair.v1','heptatorch.combined3397.observed-pair.r148.v1'),
('value["functions"]==3395','value["functions"]==3397'),
('heptatorch.training-f32-joint3395.complete-paired-readback.v1','heptatorch.combined3397.complete-paired-readback.r148.v1'),
('return dict(functions=3395,','return dict(functions=3397,'),
('complete_current3395_paired_cold_admission=','complete_current3397_paired_cold_admission='),
('Actual3395 complete source admission with four whole parent identities, complete Q60/3392/3348 inverses, all34 original producer files, original ScalarType routing, dense29 partition, and both complete94-product fresh cold trees.',
 'Actual3397 complete source admission with four immediate and seven ancestor inverses, the whole unchanged3395 source reader, all106 original source inputs and136 cold inputs, all three exact Owner builder inverses, original ScalarType routing, dense29 partition, and both complete94-product fresh cold trees.')]
for before,after in changes:d.change(before,after,d.text.count(before))
proof=d.proof('heptatorch.combined3397.complete-binding-derivation.r148.v1');proof['effective']=proof.pop('derived')
put('binding-derivation.json',js(proof));put('basis-binding3395.py',base3395)
for name in ('basis-binding3168.py','basis-binding3271.py','basis-binding3368.py','basis-check3368.py','basis-source-lock3271.json','derive.py','original-binding3271-derivation.json','original-binding3368-derivation.json'):put(name,OLD[name])
put('original-binding3395-derivation.json',OLD['binding-derivation.json'])
put('basis-binding-wrapper3395.py',OLD['binding.py'])
put('basis-check3395.py',OLD['check.py']);put('original-check3395-derivation.json',OLD['check-derivation.json'])
w=Derivation(OLD['binding.py'])
w.change('Three complete binding inverses, unchanged numeric primitives, actual3395 admission.','Four complete binding inverses, unchanged numeric primitives, actual3397 admission.')
w.change(' ("basis-binding3368.py",None,"binding-derivation.json"),',' ("basis-binding3368.py","basis-binding3395.py","original-binding3395-derivation.json"),\n ("basis-binding3395.py",None,"binding-derivation.json"),')
w.change('_previous=dict(_inverses[-2]);_previous["complete_previous_binding_inverse"]=_inverses[0]',
 '_previous=dict(_inverses[-2]);_older=dict(_inverses[-3]);_older["complete_previous_binding_inverse"]=_inverses[0]\n_previous["complete_previous_binding_inverse"]=_older')
w.change(':full-current3395-admission',':full-current3397-admission')
put('binding.py',w.text);put('binding-wrapper-inverse.json',js(w.proof('heptatorch.combined3397.complete-binding-wrapper-inverse.r148.v1')))
c=Derivation(OLD['check.py'])
c.change('previous=binding.read(HERE/"basis-binding3368.py").decode();current=binding._effective',
 'previous=binding.read(HERE/"basis-binding3395.py").decode();current=binding._effective')
c.change('5eab42505342109fe43c55ae745e47d2a8cc837551d6e70c7de933c1885dbd7d',profile_pin['sha256'])
c.change('heptatorch.training-f32-joint3395.shared-source-check.v1','heptatorch.combined3397.shared-source-check.r148.v1')
needle=' original=binding.native_admission();root_inverse=original.validate_inverse()'
extra=needle+"""
 for basis_name,current_name,proof_name in (
  ("basis-binding-wrapper3395.py","binding.py","binding-wrapper-inverse.json"),
  ("basis-check3368.py","basis-check3395.py","original-check3395-derivation.json"),
  ("basis-check3395.py","check.py","check-derivation.json")):
  proof=json.loads(binding.read(HERE/proof_name));basis=binding.read(HERE/basis_name);current_raw=binding.read(HERE/current_name)
  binding.need(binding.derive.pin(basis)==proof["basis"] and binding.derive.pin(current_raw)==proof["derived"],"whole original wrapper and source-check identities")
  restored=current_raw
  for edit in reversed(proof["edits"]):
   before_text,after_text=edit["before"].encode(),edit["after"].encode()
   binding.need(restored.count(after_text)==edit["count"],"whole wrapper or source-check inverse cardinality")
   restored=restored.replace(after_text,before_text)
  binding.need(restored==basis and proof["whole_original_source_inverse"],"every whole original wrapper and source check restored")"""
c.change(needle,extra)
put('check.py',c.text);put('check-derivation.json',js(c.proof('heptatorch.combined3397.complete-shared-source-check-inverse.r148.v1')))
put('execution-lock.json',profile_raw)
readme="""# Complete shared admission for combined3397

This binding uses the completed actual3397 readback, source11126583/dd5b20e3d5f43402fd264d8d754c30267640ea8448a54a83a2012e2ad5ddeb4a, native12533760/e60c66ed129c5d8b5ed6956af5c8ea4343a1461491ca8591158f1bf06e043d98, and the entire1209-byte observed execution profile2d260f508f31a7f3324449019e746fcc3fbc9b5753ef83c2a1fa48cf0468d80b.

Every bind rereads both actual29-unit94-product cold trees, all136 cold inputs, all106 source inputs, every complete original process and product mode, all four immediate and seven ancestor source inverses, and all three exact Owner builder substitutions. The whole unchanged3395 source reader is actually invoked, preserving the complete original Q60/training and prior source contracts.

Four complete binding stages and all complete original reader, observer, wrapper and source-check inverses are retained. All174 original numerical, reference, Owner and resource helpers remain unchanged. The original eight corrupted-profile controls remain prerequisites.

The existing arguments/configure/source_paths/capture_map/profile/bind_with_profile/bind/read/identity/native_modules APIs are preserved. All six explicit physical paths and the complete caller-pinned observed profile remain necessary. Full original profile fields remain available with native_first/native_second/native_units/native_processes compatibility accessors.

Cold/source admission does not qualify a numerical population. Original binary96 and retained96 remain separate consumers, each requiring its unchanged complete source/reference, native, replay, lifetime and resource gates on this image. No registry counts, default runtime or full PyTorch-rewrite completion is promoted.
"""
put('README.md',readme)
oldspec=json.loads(OLD['source-lock.json'])
prefix=B['observer_namespace']+'/'
admission_sources={prefix+n:w for n,w in observer['files'].items()}
admission_sources[prefix+'observer-source-lock.json']=observer_pin
own={p.relative_to(OUT).as_posix():pin(p.read_bytes()) for p in sorted(OUT.rglob('*')) if p.is_file()}
spec=dict(schema='heptatorch.combined3397.shared-native.source-lock.r148.v1',source=profile['source'],
 original_sources=oldspec['original_sources'],admission_sources=admission_sources,own_sources=own,observed_profile=profile_pin,
 all_original_numeric_Owner_reference_and_resource_files_unchanged=True)
put('source-lock.json',js(spec))
allfiles={p.relative_to(OUT).as_posix():dict(text=p.read_text(),pin=pin(p.read_bytes())) for p in sorted(OUT.rglob('*')) if p.is_file()}
result=dict(schema='heptatorch.combined3397.shared-binding-derivation.r148.v1',status='PASS_COMPLETE_BINDING_SOURCE_DERIVATION_ONLY',
 namespace=B['observer_namespace'],repository=B['observer_repository'],profile=profile_pin,source=profile['source'],native=profile['native'],
 original_helpers=len(spec['original_sources']),complete_admission_sources=len(admission_sources),binding_files=len(allfiles),
 APIs_preserved=['arguments','configure','source_paths','capture_map','profile','bind_with_profile','bind','read','identity','native_modules'],
 original_profile_corruption_controls=8,source_control_execution_pending=True,native_executed=False,Torch_executed=False,numerical_qualification_transferred=False,files=allfiles)
(HERE/'binding-package.json').write_text(js(result))
print(js({k:v for k,v in result.items() if k!='files'}),end='')
