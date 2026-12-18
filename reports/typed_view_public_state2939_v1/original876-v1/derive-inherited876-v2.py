#!/usr/bin/env python3
"""Derive only the complete outer artifact bindings; preserve all numerical bodies by byte inverses."""
import ast,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OLD=ROOT/'basis-inherited2937';REPO=ROOT/'repository'
OT='tests/typed_view_countdiv2937_v1/inherited';NT='tests/typed_view_public_state2939_v1/inherited'
OB='tests/typed_view_countdiv2937_v1/binding.py';NB='tests/typed_view_public_state2939_v1/binding.py'
OU='tools/current_runtime/typed_view_countdiv2934_v1/build.py';NU='tools/current_runtime/typed_view_public_state2937_v1/build.py'
BS='5c6726acf0d4be472c86ac06f08357dad34b26dfd6a6984908cf4a9b0e688b90'
US='f2ca4dfdae58c87e384a79589c6cf888231915ed275687b965938fa90e670b65'
SOURCE='74764611917fe95fc1edb7b30a5724e7689686449aca4e52507b36e97b421f44'
NATIVE='736f11b233c93b9f93bb69a897945661a581bc5fbda7a3fa5e91ced80b3c4b2b'
files={};proofs=[]
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def dump(v):return (json.dumps(v,indent=2,sort_keys=True)+'\n').encode()
def put(name,b):
 need(name not in files,'unique complete derived file');files[name]=b
def inverse(b,changes):
 for e in reversed(changes):
  a=e['before'].encode();v=e['after'].encode()
  if 'after_offsets'in e:
   need(len(e['after_offsets'])==e['count'],'complete inverse offsets')
   for at in reversed(e['after_offsets']):
    need(b[at:at+len(v)]==v,'exact inverse byte position');b=b[:at]+a+b[at+len(v):]
  else:need(b.count(v)==e['count'],'inverse multiplicity');b=b.replace(v,a)
 return b
def forward(b,changes):
 for e in changes:
  a=e['before'].encode();v=e['after'].encode();need(b.count(a)==e['count'],'forward multiplicity');b=b.replace(a,v)
 return b
class Derive:
 def __init__(self,name):self.name=name;self.basis=(OLD/name).read_bytes();self.raw=self.basis;self.changes=[]
 def edit(self,a,b,required=False):
  a=a.encode()if isinstance(a,str)else a;b=b.encode()if isinstance(b,str)else b
  n=self.raw.count(a)
  need(n or not required,'required full selector '+repr(a))
  if not n:return
  need(a!=b,'actual explicit binding update');existing=b in self.raw;parts=self.raw.split(a);at=len(parts[0]);positions=[]
  for part in parts[1:]:positions.append(at);at+=len(b)+len(part)
  self.raw=self.raw.replace(a,b);row=dict(before=a.decode(),after=b.decode(),count=n)
  if existing:row['after_offsets']=positions
  self.changes.append(row)
 def common(self):
  for a,b in [(OT,NT),(OB,NB),(OU,NU),
   ('99a4841957f8fed62323e2daf3e00e2a267377488c2b29e44abdefe112f52756',SOURCE),
   ('6e5fcbef509adc3c19eb368c76d65d87886b4401c5712761fa892d5b995f73ed',NATIVE),
   ('8c738c5e394a7c8c39a58450dd1c73354aa0174a3e1bea2c1c691ed958e852db',BS),
   ('691cfe098542cb07866257eef6e8fd8720ac8da2a4047a3b5bac78f06c7364c5',US),
   ('typed-view-countdiv2937','typed-view-public2939'),('viewcountdiv2937','viewpublic2939'),('countdiv2937','viewpublic2939'),
   ('ACTUAL2937','ACTUAL2939'),('COMPLETE2937','COMPLETE2939'),('actual2937','actual2939'),
   ('TO2937','TO2939'),('to2937','to2939'),('and2937','and2939'),('complete2937','complete2939'),
   ("functions']==2937","functions']==2939"),('functions=2937','functions=2939'),
   ('candidate_version=2937','candidate_version=2939'),("'candidate_version': 2937","'candidate_version': 2939"),
   ('to 2937.','to 2939.'),('actual 2937 image.','actual 2939 image.'),('published 2937 complete','published 2939 complete'),
   ('fixed2937 ELF','fixed2939 ELF'),
   ('native_process17_input3_outer','native_process21_input3_outer'),
   ("['complete_outer_build']['inputs']==17","['complete_outer_build']['inputs']==21"),
   ('dict(inputs=17,processes=3','dict(inputs=21,processes=3'),
   ('outer_inputs=17','outer_inputs=21'),('56 native processes,17 inputs,3 outer','56 native processes,21 inputs,3 outer')]:self.edit(a,b)
 def finish(self,oldproofs):
  need(inverse(self.raw,self.changes)==self.basis and forward(self.basis,self.changes)==self.raw,'entire2937 inverse and independent forward')
  ast.parse(self.raw);put(self.name,self.raw)
  own=dict(schema='heptatorch.actual2939.complete-wrapper-source-inverse.v1',basis_path=OT+'/'+self.name,basis=pin(self.basis),basis_sha256=pin(self.basis)['sha256'],source=pin(self.raw),source_sha256=pin(self.raw)['sha256'],edits=self.changes,
   entire_original_byte_inverse=True,all_original_numeric_Owner_Version_storage_release_assertions_preserved=True,original_deadlines_unchanged=True,
   artifact_input_population_explicitly_updated=dict(previous=17,current=21,reason='Actual2939 adds four complete source-inverse inputs; full reader checks all21'),numeric_executed_by_derivation=False)
  put(self.name.removesuffix('.py')+'-inverse-to2937.json',dump(own));proofs.append(own)
  for oldname in oldproofs:
   oldraw=(OLD/oldname).read_bytes();p=json.loads(oldraw);need(p['source_sha256']==pin(self.basis)['sha256'],'exact prior source inverse')
   ancestor=inverse(self.basis,p['edits']);need(hashlib.sha256(ancestor).hexdigest()==p['basis_sha256'],'entire prior ancestor SHA')
   p.update(schema=own['schema'],source=pin(self.raw),source_sha256=pin(self.raw)['sha256'],prior_complete_proof=pin(oldraw),complete_additional2937_inverse=True)
   p['edits']=p['edits']+self.changes
   need(inverse(self.raw,p['edits'])==ancestor and forward(ancestor,p['edits'])==self.raw,'full composed ancestor inverse and forward')
   put(oldname,dump(p))
need(pin((REPO/NB).read_bytes())==dict(bytes=9886,sha256=BS),'actual2939 full21-input binder')
need(pin((REPO/NU).read_bytes())==dict(bytes=9256,sha256=US),'actual2939 builder')
lock=(ROOT/'original2937-source-lock.json').read_bytes();need(pin(lock)==dict(bytes=31678,sha256='27fe9016a85d82db6b3c7f576e20508a10d84982dd7f8fd93f363eecc98d35af'),'entire original170-file lock')
oldpins=json.loads(lock)['files'];need(len(oldpins)==170,'whole170 original sources')
for name,p in oldpins.items():
 if name.startswith(OT+'/'):need(pin((OLD/name[len(OT)+1:]).read_bytes())==p,'all23 old wrapper/proof sources')
for name,ancestor in [('native32.py',['native32-source-inverse.json','native32-source-inverse-to2912.json']),('native24.py',['native24-source-inverse.json','native24-source-inverse-to2912.json']),('run-four.py',['run-four-source-inverse-to2912.json'])]:
 d=Derive(name);d.common();d.finish(ancestor)
d=Derive('original816/prepare-inputs.py')
d.edit("BINDING = {'bytes': 8982, 'sha256': '8c738c5e394a7c8c39a58450dd1c73354aa0174a3e1bea2c1c691ed958e852db'}","BINDING = {'bytes': 9886, 'sha256': '"+BS+"'}",required=True)
d.common();d.finish(['original816/prepare-source-inverse.json'])
d=Derive('original816/run.py')
d.edit('b8bc7b89a34055631305ded48a05049b646cfb7dc1d6580085bde245f88f7694',pin(files['original816/prepare-inputs.py'])['sha256'],required=True)
d.common();d.finish(['original816/run-source-inverse.json'])
d=Derive('run-inherited56.py');tree=ast.parse(d.raw)
node=next(n for n in tree.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='PINS'for t in n.targets));pins=ast.literal_eval(node.value)
oldblock=b''.join(d.raw.splitlines(keepends=True)[node.lineno-1:node.end_lineno]);newpins={}
for path,value in pins.items():
 if path.startswith(OT+'/'):newpins[NT+path[len(OT):]]=pin(files[path[len(OT)+1:]])
 elif path==OB:newpins[NB]=pin((REPO/NB).read_bytes())
 elif path==OU:newpins[NU]=pin((REPO/NU).read_bytes())
 else:newpins[path]=value
d.edit(oldblock,b'PINS='+json.dumps(newpins,indent=2).encode()+b'\n',required=True);d.common();d.finish(['run-inherited56-source-inverse.json'])
d=Derive('run-all.py');d.common();d.finish([])
need(len(proofs)==7 and len(files)==22,'all seven complete wrappers and all composed proofs')
for p in proofs:
 need(b'2937'not in files[p['basis_path'][len(OT)+1:]].replace(NU.encode(),b''),'only actual2939 builder directory retains its parent2937 name')
put('complete-source-derivation.json',dump(dict(status='PASS_COMPLETE2939_INHERITED876_WRAPPER_SOURCE_INVERSES_ONLY',original2937_lock=pin(lock),wrappers=proofs,complete_older_ancestor_inverses_composed=True,all_original_fixtures_references_numeric_observers_unchanged=True,all_original_timeouts_unchanged=True,native_or_Torch_executed=False,old_unknown_jobs_restarted=False,actual_objects=55,actual_native_build_processes=56,actual_outer_inputs=21,actual_outer_processes=3)))
target=REPO/NT;need(not target.exists(),'new exclusive derived directory');target.mkdir(parents=True)
for name,b in files.items():
 p=target/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);need(p.read_bytes()==b,'entire newly written source')
payload={str(p.relative_to(REPO)):dict(text=p.read_text(),**pin(p.read_bytes()))for p in sorted(target.rglob('*'))if p.is_file()}
(ROOT/'inherited-new-source-payload.json').write_bytes(dump(payload))
print(json.dumps(dict(status='PASS_COMPLETE2939_SEVEN_WRAPPER_INVERSES_SOURCE_ONLY',files=len(files),source_bytes=sum(map(len,files.values())),edits=[len(p['edits'])for p in proofs],native_executed=False)))
