import ast,hashlib,json,pathlib,re
R=pathlib.Path('/dev/shm/heptatorch-view-countdiv2937-c10d-v1');OLD=R/'basis-inherited2929';REPO=R/'repository';NEW=REPO/'tests/typed_view_countdiv2937_v1/inherited'
NEW.mkdir(parents=True,exist_ok=True)
OT='tests/typed_leaf_readonly2929_v1/inherited';NT='tests/typed_view_countdiv2937_v1/inherited'
OB='tests/typed_leaf_readonly2929_v1/binding.py';NB='tests/typed_view_countdiv2937_v1/binding.py'
OU='tools/current_runtime/typed_leaf_readonly2925_v1/build.py';NU='tools/current_runtime/typed_view_countdiv2934_v1/build.py'
BS='8c738c5e394a7c8c39a58450dd1c73354aa0174a3e1bea2c1c691ed958e852db';US='691cfe098542cb07866257eef6e8fd8720ac8da2a4047a3b5bac78f06c7364c5'
SOURCE='99a4841957f8fed62323e2daf3e00e2a267377488c2b29e44abdefe112f52756';NATIVE='6e5fcbef509adc3c19eb368c76d65d87886b4401c5712761fa892d5b995f73ed'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def dump(x):return (json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
def write(name,b):
 p=NEW/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
def current(name):return (NEW/name).read_bytes()
def need(v,m):
 if not v:raise AssertionError(m)
def edit(a,b):
 global raw,changes
 a=a.encode()if isinstance(a,str)else a;b=b.encode()if isinstance(b,str)else b
 n=raw.count(a)
 if not n:return
 need(a!=b,'nonempty semantic profile change')
 existing=b in raw;parts=raw.split(a);offsets=[];at=len(parts[0])
 for part in parts[1:]:offsets.append(at);at+=len(b)+len(part)
 raw=raw.replace(a,b);row=dict(before=a.decode(),after=b.decode(),count=n)
 if existing:row['after_offsets']=offsets
 changes.append(row)
def common():
 for a,b in [(OT,NT),(OB,NB),(OU,NU),('b22d6d47de1fbf8118c0a528d2cca87d45c5653567a37aa227332754b99193e5',SOURCE),('0d39b98bde04c78ac156ab3a6e8d3a759eb45639618261b8ce1775911187029d',NATIVE),('c5bc2c7685537f78d82f2a09282b1c4c764de05e5697babed0cda2cb697de8f2',BS),('bf6ad55105eb84ccdeba3b3b2dbed13e2504ec3ae36985eee98adeaa7b7787d8',US),('ACTUAL2929','ACTUAL2937'),('COMPLETE2929','COMPLETE2937'),('actual2929','actual2937'),('readonly2929','countdiv2937'),('leafpure2929','viewcountdiv2937'),('TO2929','TO2937'),('to2929','to2937'),('and2929','and2937'),('complete2929','complete2937'),("functions']==2929","functions']==2937"),('functions=2929','functions=2937'),('candidate_version=2929','candidate_version=2937'),("'candidate_version': 2929","'candidate_version': 2937"),('to 2929.','to 2937.'),('actual 2929 image.','actual 2937 image.'),('published 2929 complete','published 2937 complete')]:edit(a,b)
def inverse(b,edits):
 for e in reversed(edits):
  a=e['before'].encode();v=e['after'].encode()
  if 'after_offsets'in e:
   need(len(e['after_offsets'])==e['count'],'full inverse positions')
   for at in reversed(e['after_offsets']):need(b[at:at+len(v)]==v,'exact inverse at offset');b=b[:at]+a+b[at+len(v):]
  else:need(b.count(v)==e['count'],('inverse multiplicity',v));b=b.replace(v,a)
 return b
def forward(b,edits):
 for e in edits:
  a=e['before'].encode();v=e['after'].encode();need(b.count(a)==e['count'],('forward multiplicity',a));b=b.replace(a,v)
 return b
def finish(name,proofs):
 global raw,changes
 basis=(OLD/name).read_bytes();need(inverse(raw,changes)==basis and forward(basis,changes)==raw,'whole current-to2929 source inverse/forward');ast.parse(raw)
 write(name,raw)
 own=dict(schema='heptatorch.actual2937.complete-wrapper-source-inverse.v1',basis_path=OT+'/'+name,basis=pin(basis),basis_sha256=pin(basis)['sha256'],source=pin(raw),source_sha256=pin(raw)['sha256'],edits=changes,entire_original_byte_inverse=True,all_original_numeric_Owner_Version_storage_release_assertions_preserved=True,original_deadlines_unchanged=True,numeric_executed_by_derivation=False)
 write(name.removesuffix('.py')+'-inverse-to2929.json',dump(own))
 for oldname in proofs:
  oldraw=(OLD/oldname).read_bytes();p=json.loads(oldraw);need(p['source_sha256']==pin(basis)['sha256'],'fixed prior complete inverse')
  ancestor=inverse(basis,p['edits']);need(hashlib.sha256(ancestor).hexdigest()==p['basis_sha256'],'entire prior ancestor SHA')
  p['edits']=p['edits']+changes;p['schema']='heptatorch.actual2937.complete-wrapper-source-inverse.v1';p['source']=pin(raw);p['source_sha256']=pin(raw)['sha256'];p['prior_complete_proof']=pin(oldraw);p['complete_additional2929_inverse']=True
  need(inverse(raw,p['edits'])==ancestor and forward(ancestor,p['edits'])==raw,'composed full original ancestor inverse/forward')
  write(oldname,dump(p))
 return own
allproof=[]
for name,proofs in [('native32.py',['native32-source-inverse.json','native32-source-inverse-to2912.json']),('native24.py',['native24-source-inverse.json','native24-source-inverse-to2912.json']),('run-four.py',['run-four-source-inverse-to2912.json'])]:
 raw=(OLD/name).read_bytes();changes=[];common();allproof.append(finish(name,proofs))
raw=(OLD/'original816/prepare-inputs.py').read_bytes();changes=[]
edit("BINDING = {'bytes': 8651, 'sha256': 'c5bc2c7685537f78d82f2a09282b1c4c764de05e5697babed0cda2cb697de8f2'}","BINDING = {'bytes': 8982, 'sha256': '"+BS+"'}")
common();edit('heptatorch.typed-leaf-countdiv2937.original816-inputs.v1','heptatorch.typed-view-countdiv2937.original816-inputs.v1')
allproof.append(finish('original816/prepare-inputs.py',['original816/prepare-source-inverse.json']))
raw=(OLD/'original816/run.py').read_bytes();changes=[]
edit('61aaca0fcdbf89b3f5df2c77ae6c3a77fc909e2d94a884b50d7fcc504b86f016',pin(current('original816/prepare-inputs.py'))['sha256']);common()
allproof.append(finish('original816/run.py',['original816/run-source-inverse.json']))
raw=(OLD/'run-inherited56.py').read_bytes();changes=[]
tree=ast.parse(raw);node=next(n for n in tree.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='PINS'for t in n.targets));pins=ast.literal_eval(node.value)
lines=raw.splitlines(keepends=True);oldblock=b''.join(lines[node.lineno-1:node.end_lineno]);newpins={}
for path,value in pins.items():
 if path.startswith(OT+'/'):
  target=NT+path[len(OT):];newpins[target]=pin(current(path[len(OT)+1:]))
 elif path==OB:newpins[NB]=pin((REPO/NB).read_bytes())
 elif path==OU:newpins[NU]=pin((REPO/NU).read_bytes())
 else:newpins[path]=value
edit(oldblock,b'PINS='+json.dumps(newpins,indent=2).encode()+b'\n');common()
allproof.append(finish('run-inherited56.py',['run-inherited56-source-inverse.json']))
raw=(OLD/'run-all.py').read_bytes();changes=[];common();edit('fixed2929 ELF','fixed2937 ELF');allproof.append(finish('run-all.py',[]))
proof=dict(status='PASS_COMPLETE2937_INHERITED876_WRAPPER_SOURCE_INVERSES_ONLY',original_2929_lock=pin((R/'original876-source-lock.json').read_bytes()),wrappers=allproof,complete_older_ancestor_inverses_composed=True,all_old_fixtures_references_and_numerical_observers_unchanged=True,all_original_timeouts_unchanged=True,native_or_Torch_executed=False,old_unknown_jobs_restarted=False)
write('complete-source-derivation.json',dump(proof))
payload={str(p.relative_to(REPO)):dict(text=p.read_text(),**pin(p.read_bytes()))for p in sorted(NEW.rglob('*'))if p.is_file()}
(R/'inherited-new-source-payload.json').write_bytes(dump(payload))
print(json.dumps(dict(files=len(payload),source_bytes=sum(x['bytes']for x in payload.values()),all_seven_complete_wrappers_inverted=True)))
