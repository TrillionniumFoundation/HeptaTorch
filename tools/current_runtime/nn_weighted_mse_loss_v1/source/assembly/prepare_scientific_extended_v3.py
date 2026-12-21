"""Select complete weighted histories and native closure into a content-addressed base."""
import gzip,hashlib,io,json,os,re,stat,sys,tarfile,time
from pathlib import Path,PurePosixPath
P=Path('/var/tmp/HeptaTorch-weighted-publication-v1');S=P/'scientific-extended-v3'
C=Path('/var/tmp/HeptaTorch-weighted-core-layout-combined-v1')
J=Path('/var/tmp/HeptaTorch-root-joint171-review-v1/entry/restore')
FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns','st_uid','st_gid')
TOKENS=re.compile(rb'"(ssh_target|launch_nonce|request_fingerprint|audit_recorded)"\s*:')
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def raw(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def phys(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink()
 return {k:str(getattr(s,k))for k in FIELDS}
def read(p):
 before=phys(p);b=p.read_bytes();assert phys(p)==before and len(b)==int(before['st_size'])
 return b,before
def save(p,v):
 b=v if isinstance(v,bytes)else raw(v);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 return pin(b)
def safe(s):
 p=PurePosixPath(s);assert s and str(p)==s and not p.is_absolute()and '\\'not in s and all(x not in('.','..')for x in p.parts)
 return s
scan_cache={}
def scan(name,b,depth=0):
 assert depth<=5
 if name.endswith(('.json','.jsonl')):
  return [{'member':name,'marker':x.decode()}for x in sorted(set(TOKENS.findall(b)))]
 if name.endswith('.json.gz'):return scan(name[:-3],gzip.decompress(b),depth+1)
 if name.endswith(('.tar.xz','.tar.gz','.tgz','.tar')):
  key=pin(b)['sha256']
  if key in scan_cache:return scan_cache[key]
  found=[];seen=set()
  with tarfile.open(fileobj=io.BytesIO(b),mode='r:*')as tf:
   for m in tf:
    assert m.isfile()and safe(m.name)==m.name and m.name not in seen;seen.add(m.name)
    if m.name.endswith(('.json','.jsonl','.json.gz','.tar.xz','.tar.gz','.tgz','.tar')):
     bb=tf.extractfile(m).read();assert len(bb)==m.size
     found.extend(scan(m.name,bb,depth+1))
  scan_cache[key]=found;return found
 return []

assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
start=time.monotonic();S.mkdir(exist_ok=False);(S/'atoms').mkdir()
B=P/'scientific-base-v1'
bb,bph=read(B/'manifest.json');assert pin(bb)=={'bytes':14436193,'sha256':'9ec1346c04752028b7df0fe63cb90ccad3d5c8b986e4dd7cbcc05c574f3696ab'}
bm=json.loads(bb);assert len(bm['files'])==15524 and sum(x['bytes']for x in bm['files'])==594431828
jb,jph=read(J/'manifest.json');assert pin(jb)==bm['ancestor']['manifest'];jm=json.loads(jb)
ancestor={}
for row in jm['files']:ancestor.setdefault(row['sha256'],row)
selected=[];sources={};paths=set();atom_locations={};ancestor_checked={};ledger={};locks=[];closure_pins=[]
def check_expected(p,ip,ph,mode,expected):
 if expected is None:return
 assert ip=={k:expected[k]for k in('bytes','sha256')},('input byte mismatch',str(p))
 if 'mode'in expected:assert mode==expected['mode'],('input mode mismatch',str(p))
 if 'physical'in expected:
  prior=expected['physical']
  if isinstance(prior,list):assert len(prior)in(7,9)and[int(ph[k])for k in FIELDS[:len(prior)]]==prior,('historical physical mismatch',str(p))
  else:assert all(k in ph and ph[k]==str(v)for k,v in prior.items()),('historical physical mismatch',str(p))
def add(p,expected=None,origin=None,known_recipe=None):
 p=Path(p);key=str(p);assert p.is_absolute()and str(p)==key and '..'not in p.parts
 assert key==str(P/'private/weighted-fixed-inventory-v1.json')or not any(key==x or key.startswith(x+'/')for x in private_roots),('private input forbidden',key)
 if key==str(P/'private/weighted-fixed-inventory-v1.json'):assert expected is not None and {k:expected[k]for k in('bytes','sha256')}=={'bytes':7151028,'sha256':'1c2a432d853509120c081d81f19a41f34551b3a979942048ce8d950f24d38fe7'}
 b,ph=read(p);ip=pin(b);mode=stat.S_IMODE(int(ph['st_mode']));check_expected(p,ip,ph,mode,expected)
 if key in sources:
  old=sources[key];assert all(old[k]==v for k,v in ip.items())and old['physical']==ph and old['mode']==mode
  return old
 logical=safe('originals/'+key.lstrip('/'));assert logical not in paths;paths.add(logical)
 hits=scan(logical,b);assert not hits,('unexpected private SDK markers',key,hits)
 if known_recipe is not None:
  recipe=known_recipe
  if recipe['kind']=='atom':
   atom=B/'atoms'/recipe['sha256'];ab,aph=read(atom);assert ab==b
   atom_locations[recipe['sha256']]={'path':str(atom),'bytes':len(b)}
  else:
   assert recipe['kind']=='joint-record'
   ap=J/'restored'/safe(recipe['path'])
   if recipe['path']not in ancestor_checked:
    ab,aph=read(ap);assert ab==b
    ancestor_checked[recipe['path']]={'source':str(ap),'physical':aph,**pin(ab)}
 elif ip['sha256']in ancestor:
  ar=ancestor[ip['sha256']];ap=J/'restored'/safe(ar['path'])
  if ar['path']not in ancestor_checked:
   ab,aph=read(ap);assert pin(ab)=={k:ar[k]for k in('bytes','sha256')}and stat.S_IMODE(int(aph['st_mode']))==ar['mode']
   ancestor_checked[ar['path']]={'source':str(ap),'physical':aph,**pin(ab)}
  assert ap.read_bytes()==b
  recipe={'kind':'joint-record','path':ar['path'],'sha256':ip['sha256']}
 else:
  sha=ip['sha256']
  if sha in atom_locations:assert Path(atom_locations[sha]['path']).read_bytes()==b
  else:
   candidate=B/'atoms'/sha
   if candidate.exists():ab,aph=read(candidate);assert ab==b
   elif (P/'scientific-extended-v2/atoms'/sha).exists():candidate=P/'scientific-extended-v2/atoms'/sha;ab,aph=read(candidate);assert ab==b
   else:candidate=S/'atoms'/sha;save(candidate,b)
   atom_locations[sha]={'path':str(candidate),'bytes':len(b)}
  recipe={'kind':'atom','sha256':sha}
 row={'path':logical,'source':key,**ip,'mode':mode,'physical':ph,'recipe':recipe}
 if origin is not None:row['closure_origin']=origin
 selected.append(row);sources[key]=row;ledger[key]=ph;return row
private_roots=list(dict.fromkeys(bm['private_excluded_roots']+[str(P/'private'),'/var/tmp/HeptaTorch-mse-f64-compat-operator-private-v1']))
for r in bm['files']:add(r['source'],r,'complete-weighted-and-core-base',r['recipe'])
W=Path('/var/tmp/HeptaTorch-root-weighted-mse-v1');K=Path('/var/tmp/HeptaTorch-mse-f64-compat-v1')
roots=[K,W/'candidate-v7-joint-current12',W/'candidate-v8-joint-f64-weighted',
 Path('/var/tmp/HeptaTorch-weighted-f64-joint-independent-products-v1'),
 Path('/var/tmp/HeptaTorch-weighted-f64-joint-diagnostic9-v1'),
 Path('/var/tmp/HeptaTorch-weighted-f64-v8-diagnostic9-v1'),
 Path('/var/tmp/HeptaTorch-mse-f64-joint-handoff-v1'),
 Path('/var/tmp/HeptaTorch-weighted-products-portable-v1'),
 Path('/var/tmp/HeptaTorch-weighted-f64-products-portable-v1')]
for root in roots:
 assert root.is_dir()and not root.is_symlink(),str(root)
 for p in sorted(root.rglob('*')):
  if p.is_dir():assert not p.is_symlink();continue
  if p.name.startswith('.hepta-lock-'):assert p.stat().st_size==0;locks.append(str(p));continue
  add(p,origin='complete-frozen-scientific-directory')
ledgers=[
 K/'combined-weighted-source-v1/inputs-before.json',
 K/'combined-weighted-materialized-v1/inputs-before.json',
 K/'combined-weighted-cold-v1/inputs-before.json',
 K/'combined-weighted-qualification-v1/regression163-v1/execution-inputs-before.json',
 K/'combined-current12-qualification-v1/regression308-v1/inputs-before.json',
 K/'combined-current12-f64-93-v1/current12-inputs-before.json',
 Path('/var/tmp/HeptaTorch-weighted-f64-joint-independent-products-v1/readback-v1/inputs.json'),
 Path('/var/tmp/HeptaTorch-weighted-f64-products-portable-v1/required-inputs.json'),
 Path('/var/tmp/HeptaTorch-weighted-products-portable-v1/successor-v2/required-inputs.json')]
def walk(v,origin,key=None):
 if isinstance(v,dict):
  p=v.get('path')or key
  if isinstance(p,str)and p.startswith('/')and type(v.get('bytes'))is int and isinstance(v.get('sha256'),str):
   add(p,v,origin);closure_pins.append({'source':p,'ledger':origin,'bytes':v['bytes'],'sha256':v['sha256']})
  for k,x in v.items():walk(x,origin,k if isinstance(k,str)and k.startswith('/')else None)
 elif isinstance(v,list):
  for x in v:walk(x,origin)
for lp in ledgers:
 add(lp,origin='exact-external-closure-ledger');walk(json.loads(lp.read_bytes()),str(lp))
profiles=[]
required_profile_sources={r['profile']for r in json.loads((P/'history-plan-v1/runs.json').read_bytes())['runs']}
for rr in [K/'combined-current12-qualification-v1/regression308-v1',K/'combined-weighted-qualification-v1/regression308-v1',C/'regression308-v1']:
 required_profile_sources.update(str(p)for p in(rr/'profiles').glob('*.json'))
for profile_source in sorted(required_profile_sources):
 row=add(profile_source,origin='executed-finite-population-profile')
 if True:
  try:v=json.loads(Path(row['source']).read_bytes())
  except (UnicodeDecodeError,json.JSONDecodeError):continue
  if not isinstance(v,dict)or not isinstance(v.get('bindings'),str)or 'modules'not in v:continue
  modules=v['modules']
  if isinstance(modules,list):modules={r['name']:{k:r[k]for k in('bytes','sha256')}for r in modules}
  assert isinstance(modules,dict)
  for name,expected in modules.items():
   assert Path(name).name==name;add(Path(v['bindings'])/name,expected,'exact-profile-module-closure:'+row['source'])
  products=v.get('products')
  if products is None:products={k:v[k]for k in('image','runtime','build')if k in v}
  for name,expected in products.items():
   if isinstance(expected,dict)and isinstance(expected.get('path'),str):add(expected['path'],expected,'exact-profile-product-closure:'+row['source'])
  profiles.append(row['source'])
add(Path(__file__),origin='exact-selection-provenance')
assert len(sources)==len(selected)==len(paths)
for p,ph in ledger.items():assert phys(Path(p))==ph,('original changed during selection',p)
assert all(phys(Path(v['source']))==v['physical']for v in ancestor_checked.values())
assert phys(B/'manifest.json')==bph and phys(J/'manifest.json')==jph
handoff=json.loads(Path('/var/tmp/HeptaTorch-mse-f64-joint-handoff-v1/handoff.json').read_bytes())
manifest={**{k:v for k,v in bm.items()if k not in('files','aliases','atoms','current12_weighted_composition_qualified')},
 'schema':'heptatorch.weighted-mse.scientific-records.v1',
 'stage':'extended complete scientific selection; public executable packet pending',
 'files':selected,'selection_aliases':bm['aliases'],
 'atoms':{'count':len(atom_locations),'bytes':sum(v['bytes']for v in atom_locations.values()),'sha256':sorted(atom_locations)},
 'private_excluded_roots':private_roots,
 'exact_scientific_metadata_exception':{'path':str(P/'private/weighted-fixed-inventory-v1.json'),'bytes':7151028,'sha256':'1c2a432d853509120c081d81f19a41f34551b3a979942048ce8d950f24d38fe7','operator_SDK':False},
 'coordination_locks_excluded':bm['coordination_locks_excluded']+locks,
 'current12_weighted_composition_qualified':True,
 'final_frontend':handoff['final_frontend'],'final_products':handoff['cold']['products'],
 'final_same_frontend_populations':{'weighted173':173,'unweightedF64_93':93,'current308':308,'layout9':9},
 'final_separate_frozen_frontend_population':{'frozen11_163':163},
 'final_shared_image_sha256':handoff['cold']['products']['image']['sha256'],
 'external_pin_checks':len(closure_pins),'profile_closures':profiles}
mp=save(S/'manifest.json',manifest);save(S/'atom-locations.json',atom_locations)
save(S/'source-inputs-before-after.json',{'sources':[{'path':p,'physical':ph}for p,ph in ledger.items()],'ancestor_records':list(ancestor_checked.values()),'all_unchanged':True,'external_closure_pins':closure_pins})
report={'status':'PASS_COMPLETE_WEIGHTED_AND_F64_SCIENTIFIC_SELECTION','files':len(selected),'bytes':sum(r['bytes']for r in selected),'unique_atoms':len(atom_locations),'atom_bytes':sum(v['bytes']for v in atom_locations.values()),'ancestor_unique_files_read':len(ancestor_checked),'external_pin_checks':len(closure_pins),'profile_closures':len(profiles),'manifest':mp,'all_original_byte_and_physical_identities_unchanged':True,'new_native_Torch_compiler_execution':False,'seconds':time.monotonic()-start}
save(S/'report.json',report);print(json.dumps(report,sort_keys=True))
