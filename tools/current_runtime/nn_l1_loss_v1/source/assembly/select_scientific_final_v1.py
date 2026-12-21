"""Extend the fixed L1 selection with complete independent product-reader originals."""
import argparse,gzip,hashlib,io,json,os,re,stat,sys,tarfile,time
from pathlib import Path,PurePosixPath
P=Path('/var/tmp/HeptaTorch-l1-publication-v1');B=P/'scientific-base-v1';S=P/'scientific-final-v1'
A=Path('/var/tmp/HeptaTorch-root-weighted-entry-independent-v1/public-entry/restore')
FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns','st_uid','st_gid')
TOKENS=re.compile(rb'"(ssh_target|launch_nonce|request_fingerprint|audit_recorded)"\s*:')
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def raw(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(p,v):
 b=v if isinstance(v,bytes)else raw(v);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 return pin(b)
def phys(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink()
 return {k:str(getattr(s,k))for k in FIELDS}
def read(p):
 ph=phys(p);b=p.read_bytes();assert phys(p)==ph and len(b)==int(ph['st_size']);return b,ph
def safe(s):
 p=PurePosixPath(s);assert s and str(p)==s and not p.is_absolute()and '\\'not in s and all(x not in('.','..')for x in p.parts);return s
scan_cache={}
def scan(name,b,depth=0):
 assert depth<=5
 if name.endswith(('.json','.jsonl')):return sorted(set(TOKENS.findall(b)))
 if name.endswith('.json.gz'):return scan(name[:-3],gzip.decompress(b),depth+1)
 if name.endswith(('.tar.xz','.tar.gz','.tgz','.tar')):
  key=pin(b)['sha256']
  if key in scan_cache:return scan_cache[key]
  hits=[];seen=set()
  with tarfile.open(fileobj=io.BytesIO(b),mode='r:*')as tf:
   for m in tf:
    assert m.isfile()and safe(m.name)==m.name and m.name not in seen;seen.add(m.name)
    if m.name.endswith(('.json','.jsonl','.json.gz','.tar.xz','.tar.gz','.tgz','.tar')):
     bb=tf.extractfile(m).read();assert len(bb)==m.size;hits.extend(scan(m.name,bb,depth+1))
  scan_cache[key]=hits;return hits
 return []
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--plan',type=Path,required=True);a=ap.parse_args()
started=time.monotonic();S.mkdir(exist_ok=False);(S/'atoms').mkdir()
bb,bph=read(B/'manifest.json');assert pin(bb)=={'bytes':17355512,'sha256':'374f7465afbed450303123bfc1a2630ca63d01e546abddb3c5855a2491760309'}
bm=json.loads(bb);assert bm['schema']=='heptatorch.l1-f32.scientific-base.v1'and len(bm['files'])==17074 and sum(r['bytes']for r in bm['files'])==401900022
pb,pph=read(a.plan);plan=json.loads(pb);assert plan['schema']=='heptatorch.l1-f32.final-scientific-extension-plan.v1'
ab,aph=read(A/'manifest.json');assert pin(ab)==bm['ancestor']['manifest'];am=json.loads(ab)
ancestor={};sources={};selected=[];paths=set();input_physical={};ancestor_checked={};cas={};locks=[];closure=[]
for r in am['files']:ancestor.setdefault(r['sha256'],r)
locations=json.loads((B/'atom-locations.json').read_bytes())
for r in bm['files']:
 p=Path(r['source']);b,ph=read(p);assert ph==r['physical']and pin(b)=={k:r[k]for k in('bytes','sha256')}and stat.S_IMODE(int(ph['st_mode']))==r['mode']
 selected.append(r);sources[r['source']]=r;paths.add(r['path']);input_physical[str(p)]=ph;cas.setdefault(r['sha256'],r['recipe'])
assert set(locations)==set(bm['atoms']['sha256'])
private_roots=bm['private_excluded_roots']+plan.get('private_excluded_roots',[])
def add(path,expected=None,origin=None):
 p=Path(path);key=str(p);assert p.is_absolute()and '..'not in p.parts
 assert key not in bm['private_excluded_files']and not any(key==s or key.startswith(s+'/')for s in private_roots),('private source',key)
 b,ph=read(p);ip=pin(b);mode=stat.S_IMODE(int(ph['st_mode']))
 if expected is not None:
  assert ip=={k:expected[k]for k in('bytes','sha256')},('bytes',key)
  if 'mode'in expected:assert expected['mode']==mode,('mode',key)
  if 'physical'in expected:
   old=expected['physical']
   if isinstance(old,list):assert len(old)in(7,9)and [int(ph[k])for k in FIELDS[:len(old)]]==old,('physical',key)
   else:assert all(k in ph and ph[k]==str(v)for k,v in old.items()),('physical',key)
 if key in sources:
  r=sources[key];assert r['physical']==ph and r['mode']==mode and {k:r[k]for k in('bytes','sha256')}==ip;return r
 rel=safe('originals/'+key.lstrip('/'));assert rel not in paths;paths.add(rel)
 assert not scan(rel,b),('private SDK marker',key)
 sha=ip['sha256']
 if sha in cas:
  recipe=cas[sha]
  if recipe['kind']=='atom':assert Path(locations[sha]['path']).read_bytes()==b
  else:
   src=A/'restored'/recipe['path'];rb,rph=read(src);assert rb==b;ancestor_checked[recipe['path']]={'path':str(src),'physical':rph,**pin(rb)}
 elif sha in ancestor:
  ar=ancestor[sha];src=A/'restored'/safe(ar['path']);rb,rph=read(src);assert rb==b and stat.S_IMODE(int(rph['st_mode']))==ar['mode'];ancestor_checked[ar['path']]={'path':str(src),'physical':rph,**pin(rb)}
  recipe={'kind':'weighted-record','path':ar['path'],'sha256':sha}
 else:
  atom=S/'atoms'/sha;save(atom,b);locations[sha]={'path':str(atom),'bytes':len(b)};recipe={'kind':'atom','sha256':sha}
 cas.setdefault(sha,recipe)
 row={'path':rel,'source':key,**ip,'mode':mode,'physical':ph,'recipe':recipe,'closure_origin':origin}
 selected.append(row);sources[key]=row;input_physical[key]=ph;return row
for r in plan['pins']:add(r['path'],r,'exact-final-product-handoff-pin')
for root in plan['roots']:
 root=Path(root);assert root.is_dir()and not root.is_symlink()
 for p in sorted(root.rglob('*')):
  if p.is_dir():assert not p.is_symlink();continue
  if p.name.startswith('.hepta-lock-'):assert p.stat().st_size==0;locks.append(str(p));continue
  add(p,origin='complete-final-independent-product-reader-directory')
def walk(v,ledger,key=None):
 if isinstance(v,dict):
  source=v.get('path')or key
  if isinstance(source,str)and source.startswith('/')and type(v.get('bytes'))is int and isinstance(v.get('sha256'),str):
   add(source,v,'exact-final-product-input-closure:'+ledger);closure.append({'source':source,'ledger':ledger,'bytes':v['bytes'],'sha256':v['sha256']})
  for k,x in v.items():walk(x,ledger,k if isinstance(k,str)and k.startswith('/')else None)
 elif isinstance(v,list):
  for x in v:walk(x,ledger)
for p in plan['ledgers']:add(p,origin='exact-final-product-ledger');walk(json.loads(Path(p).read_bytes()),p)
for p in [Path(__file__),a.plan,P/'source/restore.py',P/'source/restore_l1_v2.py',P/'source/restore-derivation-input-v1.json',P/'source/restore-derivation-input-v2.json']:
 add(p,origin='complete-public-restore-and-selection-provenance')
assert len(selected)==len(sources)==len(paths)
for path,ph in input_physical.items():assert phys(Path(path))==ph,('original changed',path)
for r in ancestor_checked.values():assert phys(Path(r['path']))==r['physical']
assert phys(B/'manifest.json')==bph and phys(A/'manifest.json')==aph and phys(a.plan)==pph
manifest={**{k:v for k,v in bm.items()if k not in('files','atoms','schema')},'schema':'heptatorch.l1-f32.scientific-records.v1','files':selected,
 'atoms':{'count':len(locations),'bytes':sum(r['bytes']for r in locations.values()),'sha256':sorted(locations)},
 'private_excluded_roots':private_roots,'coordination_locks_excluded':bm['coordination_locks_excluded']+locks,
 'final_product_input_closure':plan['product_input_count'],'product_historical_identity_boundary':plan['historical_identity_boundary'],
 'product_checker':plan['product_checker'],'product_historical_inputs':plan['product_historical_inputs'],'complete_final_product_directories':plan['roots']}
mp=save(S/'manifest.json',manifest);save(S/'atom-locations.json',locations);save(S/'source-inputs-before-after.json',{'sources':input_physical,'ancestor_records':list(ancestor_checked.values()),'closure':closure,'all_unchanged':True})
report={'status':'PASS_COMPLETE_L1_FINAL_SCIENTIFIC_SELECTION','files':len(selected),'bytes':sum(r['bytes']for r in selected),'unique_atoms':len(locations),'atom_bytes':sum(r['bytes']for r in locations.values()),'added_logical_files':len(selected)-17074,'manifest':mp,'all_original_byte_and_physical_identities_unchanged':True,'product_inputs':plan['product_input_count'],'new_native_Torch_compiler_execution':False,'seconds':time.monotonic()-started}
save(S/'report.json',report);print(json.dumps(report,sort_keys=True))
