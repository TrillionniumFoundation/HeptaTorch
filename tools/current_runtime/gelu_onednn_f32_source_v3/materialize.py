import hashlib,json,os,pathlib,sys
a=json.load(sys.stdin);root=pathlib.Path(a['root']);parent=pathlib.Path(a['parent']);source=parent/'tools/current_runtime/source';seen={}
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(p,want=None):
 st=p.stat();q={k:getattr(st,k)for k in('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns')}
 assert not p.is_symlink() and st.st_nlink==1
 b=p.read_bytes();assert q=={k:getattr(p.stat(),k)for k in q}
 assert want is None or sha(b)==want,(str(p),sha(b),want)
 v={'bytes':len(b),'sha256':sha(b),'physical':q};assert str(p)not in seen or seen[str(p)]==v;seen[str(p)]=v;return b
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
manifest_raw=read(source/'manifest.json',a['parent_manifest_sha256']);m=json.loads(manifest_raw)
builder_raw=read(parent/'tools/current_runtime/build.py','7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46')
inspector_raw=read(parent/'tools/stack_budget/inspect_stack.py','71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92')
scope={'__name__':'private_source_materializer','__file__':str(parent/'tools/current_runtime/build.py')}
exec(compile(builder_raw,scope['__file__'],'exec'),scope)
oldraw=read(source/m['runtime']['path'],m['runtime']['sha256']);old=scope['parse_source'](oldraw)
assert len(old['definitions'])==3847 and sha(oldraw)=='d6ef8b87520105966c4745358956ac2eea9886f7e4094ef20343428562072dbc'
units={};owner={};headers={};all_definitions=dict(old['definitions'])
for e in m['units']:
 raw=read(source/e['path'],e['sha256']);p=scope['parse_source'](raw,unit=True);units[e['name']]={'entry':e,'raw':raw,'parsed':p}
 for match in scope['HEADER'].finditer(raw):
  header=match[0];headers[match[1].decode()]=header.split(b' entry(')[0]+b' external()\n' if b' entry('in header else header
 for name in p['definitions']:
  if e['name']not in('rng03','owners'):owner[name]=e['name']
patch={k:v.encode()for k,v in a['replacements'].items()};new={k:v.encode()for k,v in a['additions'].items()}
assert set(patch)<=set(old['definitions']) and not set(new)&set(old['definitions'])
for k,b in {**patch,**new}.items():
 p=scope['parse_source'](b'hia-asm.v1 hepta.hia.program.v8 check_patch\n'+b);assert list(p['definitions'])==[k]
 header=b.split(b'\n',1)[0]+b'\n';headers[k]=header.split(b' entry(')[0]+b' external()\n';all_definitions[k]=b
new_names={e['name']for e in a['new_units']};assert not new_names&set(units) and len(new_names)==len(a['new_units'])
for n,original in a.get('owner_of',{}).items():a['owners'][n]=owner[original]
assert set(a['owners'])>=set(new)
previous_owner=dict(owner);owner.update(a['owners'])
assert all(v in set(units)|new_names for v in owner.values())
runtime_raw=oldraw.split(b'\n',1)[0]+b'\n'+b''.join(all_definitions.values());runtime=scope['parse_source'](runtime_raw)
out={};entries=[];changed=[];declarations={}
for e in [*m['units'][:-1],*a['new_units'],m['units'][-1]]:
 name=e['name'];u=units.get(name)
 if name in('rng03','owners'):
  out[e['path']]=u['raw'];entries.append(dict(e));continue
 original_local=list(u['parsed']['definitions'])if u else []
 local=[n for n in original_local if owner[n]==name]
 local+=[n for n in all_definitions if owner[n]==name and n not in local]
 if u and local==original_local and not set(local)&set(patch):
  out[e['path']]=u['raw'];entries.append(dict(e));continue
 needed=set()
 for n in local:needed.update(x.decode()for x in scope['CALL'].findall(all_definitions[n]))
 external=needed-set(local)
 imports=[n for n in(u['parsed']['imports']if u else[])if n in external]
 imports+=[n for n in sorted(external-set(imports))]
 unit_raw=('hia-asm.v1 hepta.hia.program.v8 '+name+'\nexports('+','.join(local)+')\n').encode()+b''.join(headers[n]for n in imports)+b''.join(all_definitions[n]for n in local)
 parsed=scope['parse_source'](unit_raw,unit=True);out[e['path']]=unit_raw
 item={k:v for k,v in e.items()if k!='expected_object_sha256'};item['sha256']=sha(unit_raw);entries.append(item);changed.append(name)
 declarations[name]={'imports':imports,'definitions':local,'functions':parsed['functions'],'blocks':parsed['blocks'],'instructions':parsed['instructions']}
manifest={**m,'name':m['name']+'-gelu-onednn-f32-r38-v3','runtime':{'path':'runtime.hepta','sha256':sha(runtime_raw),**{k:runtime[k]for k in('functions','blocks','instructions')}},'units':entries};manifest.pop('expected_native_sha256',None)
out['runtime.hepta']=runtime_raw;out['manifest.json']=enc(manifest)
before=dict(seen);root.mkdir(parents=True,exist_ok=False);basis=root/'basis';src=basis/'tools/current_runtime/source'
for n,b in out.items():save(src/n,b)
save(basis/'tools/current_runtime/build.py',builder_raw);save(basis/'tools/stack_budget/inspect_stack.py',inspector_raw);save(root/'patch-input.json',enc(a));save(root/'inputs-before.json',enc(before))
_,checked,summary=scope['check_sources'](manifest,src,lambda p,w:read(p,w))
for p in before:read(pathlib.Path(p))
assert all(seen[p]==v for p,v in before.items())
files={n:{'bytes':len(b),'sha256':sha(b)}for n,b in out.items()}
report={'status':'PASS_PRIVATE_SOURCE_CHECK','runtime':manifest['runtime'],'manifest':files['manifest.json'],'parent_runtime':m['runtime'],'changed_functions':sorted(patch),'added_functions':sorted(new),'relocated_functions':{n:{'from':previous_owner[n],'to':owner[n]}for n in previous_owner if previous_owner[n]!=owner[n]},'whole_original_functions_unchanged':sum(all_definitions[n]==b for n,b in old['definitions'].items()),'changed_units':changed,'new_units':sorted(new_names),'unit_capacities':{n:{k:v for k,v in d.items()if k in('functions','blocks','instructions')}for n,d in declarations.items()},'declarations':declarations,'files':files,'check_sources':summary,'limits':scope['LIMITS'],'parent_bytes_and_physical_unchanged':True,'compiler_executed':False,'native_executed':False,'Torch_executed':False,'qualified':False,'source33':False,'original35':False,'default_changed':False}
save(root/'source-materializer.py',a['source_materializer'].encode());save(root/'upstream-provenance.json',enc(a['upstream_provenance']));save(root/'source-report.json',enc(report));print(json.dumps({k:v for k,v in report.items()if k not in('declarations','files','check_sources')},sort_keys=True))
