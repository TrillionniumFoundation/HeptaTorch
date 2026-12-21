"""Freeze L1 histories and their exact external closure without publishing private operator SDK."""
import gzip,hashlib,io,json,os,re,stat,sys,tarfile,time
from pathlib import Path,PurePosixPath
P=Path('/var/tmp/HeptaTorch-l1-publication-v1')
L=Path('/var/tmp/HeptaTorch-root-l1-f32-v1')
S=P/'scientific-base-v1'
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
 before=phys(p);b=p.read_bytes();assert phys(p)==before and len(b)==int(before['st_size']);return b,before
def safe(s):
 p=PurePosixPath(s);assert s and str(p)==s and not p.is_absolute()and '\\'not in s and all(x not in('.','..')for x in p.parts);return s
scan_cache={}
def scan(name,b,depth=0):
 assert depth<=5
 if name.endswith(('.json','.jsonl')):return [{'member':name,'marker':x.decode()}for x in sorted(set(TOKENS.findall(b)))]
 if name.endswith('.json.gz'):return scan(name[:-3],gzip.decompress(b),depth+1)
 if name.endswith(('.tar.xz','.tar.gz','.tgz','.tar')):
  key=pin(b)['sha256']
  if key in scan_cache:return scan_cache[key]
  found=[];seen=set()
  with tarfile.open(fileobj=io.BytesIO(b),mode='r:*')as tf:
   for m in tf:
    assert m.isfile()and safe(m.name)==m.name and m.name not in seen;seen.add(m.name)
    if m.name.endswith(('.json','.jsonl','.json.gz','.tar.xz','.tar.gz','.tgz','.tar')):
     bb=tf.extractfile(m).read();assert len(bb)==m.size;found.extend(scan(m.name,bb,depth+1))
  scan_cache[key]=found;return found
 return []
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
started=time.monotonic();S.mkdir(exist_ok=False);(S/'atoms').mkdir()
ab,aph=read(A/'manifest.json');assert pin(ab)=={'bytes':32405840,'sha256':'deac0337ea044cd2b5b79ba2cbdf093151f21f28209b9d95c9d28dbbfe34f957'}
am=json.loads(ab);assert am['schema']=='heptatorch.weighted-mse.scientific-records.v1'and len(am['files'])==32703
ancestor_by_source={r['source']:r for r in am['files']};ancestor_by_hash={}
for r in am['files']:ancestor_by_hash.setdefault(r['sha256'],r)
private_roots=[str(P/'private'),'/var/tmp/HeptaTorch-mse-f64-compat-operator-private-v1','/var/tmp/HeptaTorch-weighted-core-resume-private-v1','/var/tmp/HeptaTorch-weighted-mse-f64-operator-private-v1']
excluded_files=[str(L/'publication-handoff-v1.json')]
selected=[];sources={};paths=set();atom_locations={};ancestor_checked={};input_physical={};locks=[];external_checks=[]
def expected_check(path,pb,ph,mode,expected):
 if expected is None:return
 assert pb=={k:expected[k]for k in('bytes','sha256')},('byte pin',str(path),pb,expected)
 if 'mode'in expected:assert mode==expected['mode'],('mode',str(path))
 if 'physical'in expected:
  old=expected['physical']
  if isinstance(old,list):assert len(old)in(7,9)and [int(ph[k])for k in FIELDS[:len(old)]]==old,('physical',str(path))
  else:assert all(k in ph and ph[k]==str(v)for k,v in old.items()),('physical',str(path))
def add(path,expected=None,origin=None):
 p=Path(path);key=str(p);assert p.is_absolute()and '..'not in p.parts
 assert key not in excluded_files and not any(key==r or key.startswith(r+'/')for r in private_roots),('private original excluded',key)
 b,ph=read(p);pb=pin(b);mode=stat.S_IMODE(int(ph['st_mode']));expected_check(p,pb,ph,mode,expected)
 if key in sources:
  r=sources[key];assert {k:r[k]for k in('bytes','sha256')}==pb and r['mode']==mode and r['physical']==ph
  return r
 logical=safe('originals/'+key.lstrip('/'));assert logical not in paths;paths.add(logical)
 hits=scan(logical,b);assert not hits,('private SDK marker',key,hits)
 if pb['sha256']in ancestor_by_hash:
  ar=ancestor_by_hash[pb['sha256']];ap=A/'restored'/safe(ar['path'])
  if ar['path']not in ancestor_checked:
   bb,bph=read(ap);assert pin(bb)=={k:ar[k]for k in('bytes','sha256')}and stat.S_IMODE(int(bph['st_mode']))==ar['mode']
   ancestor_checked[ar['path']]={'path':str(ap),'physical':bph,**pin(bb)}
  assert ap.read_bytes()==b;recipe={'kind':'weighted-record','path':ar['path'],'sha256':pb['sha256']}
 else:
  sha=pb['sha256'];atom=S/'atoms'/sha
  if sha in atom_locations:assert atom.read_bytes()==b
  else:save(atom,b);atom_locations[sha]={'path':str(atom),'bytes':len(b)}
  recipe={'kind':'atom','sha256':sha}
 row={'path':logical,'source':key,**pb,'mode':mode,'physical':ph,'recipe':recipe}
 if origin:row['closure_origin']=origin
 selected.append(row);sources[key]=row;input_physical[key]=ph;return row
def add_tree(root,origin):
 root=Path(root);assert root.is_dir()and not root.is_symlink()
 for p in sorted(root.rglob('*')):
  if p.is_dir():assert not p.is_symlink();continue
  if str(p)in excluded_files:continue
  if p.name.startswith('.hepta-lock-'):assert p.stat().st_size==0;locks.append(str(p));continue
  add(p,origin=origin)
add_tree(L,'complete-frozen-L1-scientific-directory')
W=Path('/var/tmp/HeptaTorch-root-weighted-mse-v1/frozen-v1')
K=Path('/var/tmp/HeptaTorch-mse-f64-compat-v1')
F=Path('/var/tmp/HeptaTorch-root-env6-axis-copy-mse-fusion-v1')
M=Path('/var/tmp/HeptaTorch-root-env6-mse93-v1')
T=Path('/var/tmp/HeptaTorch-root-env6-loadstate286-v1/primary-entry-v1/originals/task')
external_roots=[W/'source',W/'reference/actual-v1',K/'source',K/'reference/actual-v1',F/'qualification-v1/axis-inputs',M/'frozen/source',M/'frozen/plans',M/'reference/actual-v1',T/'source',T/'frozen-v1',T/'reference-v1/restored-originals/actual-v1']
for root in external_roots:
 rows=[r for r in am['files']if Path(r['source']).is_relative_to(root)]
 assert rows,('ancestor directory absent',str(root))
 for r in rows:add(r['source'],r,'exact-published-weighted-ancestor-closure')
add(K/'frozen-plan.json',ancestor_by_source[str(K/'frozen-plan.json')],'exact-frozen-F64-plan')
def walk(v,ledger,key=None):
 if isinstance(v,dict):
  source=v.get('path')or key
  if isinstance(source,str)and source.startswith('/')and type(v.get('bytes'))is int and isinstance(v.get('sha256'),str):
   add(source,v,'exact-external-input-ledger:'+ledger);external_checks.append({'source':source,'ledger':ledger,'bytes':v['bytes'],'sha256':v['sha256']})
  for k,x in v.items():walk(x,ledger,k if isinstance(k,str)and k.startswith('/')else None)
 elif isinstance(v,list):
  for x in v:walk(x,ledger)
ledger_paths=[L/'frozen-v1/inputs-before.json',L/'native-abs-layout-v1/inputs-before.json',L/'current-and-frozen-qualification-v1/regression308-v1/inputs-before.json',L/'current-and-frozen-qualification-v1/regression163-v1/execution-inputs-before.json',L/'f64-93-qualification-v1/current12-inputs-before.json']
for root in ('candidate-v1-native-composition','candidate-v2-abs-layout','weighted173-qualification-v1'):
 ledger_paths.extend([L/root/'composition-inputs-before.json',L/root/'inputs-before.json'])
for p in ledger_paths:add(p,origin='closure-ledger');walk(json.loads(p.read_bytes()),str(p))
plan_path=P/'readers-v1/history-plan.json';plan=json.loads(plan_path.read_bytes());profiles={r['profile']for r in plan['runs']}
profiles.update(str(p)for p in(L/'current-and-frozen-qualification-v1/regression308-v1/profiles').glob('*.json'))
for source in sorted(profiles):
 row=add(source,origin='executed-population-profile');profile=json.loads(Path(source).read_bytes());modules=profile['modules']
 if isinstance(modules,list):modules={r['name']:{k:r[k]for k in('bytes','sha256')}for r in modules}
 assert len(modules)==12
 for filename,expected in modules.items():assert Path(filename).name==filename;add(Path(profile['bindings'])/filename,expected,'executed-profile-module:'+source)
 products=profile.get('products',{k:profile[k]for k in('image','runtime','build')if k in profile})
 for expected in products.values():add(expected['path'],expected,'executed-profile-product:'+source)
add_tree(P/'readers-v1','public-reader-derivation-and-frozen-plan')
for p in [Path(__file__),P/'source/build_readers_v1.py',P/'source/readers-build-input-v1.json']:add(p,origin='selection-and-reader-provenance')
assert len(selected)==len(sources)==len(paths)
for path,ph in input_physical.items():assert phys(Path(path))==ph,('source changed during selection',path)
for r in ancestor_checked.values():assert phys(Path(r['path']))==r['physical']
assert phys(A/'manifest.json')==aph
manifest={'schema':'heptatorch.l1-f32.scientific-base.v1','files':selected,
 'ancestor':{'namespace':'tools/current_runtime/nn_weighted_mse_loss_v1','tree':'dd27901b3d38b88b9cc11c07b7daee8359c0deb2','manifest':pin(ab),'files':32703},
 'atoms':{'count':len(atom_locations),'bytes':sum(v['bytes']for v in atom_locations.values()),'sha256':sorted(atom_locations)},
 'private_excluded_roots':private_roots,'private_excluded_files':excluded_files,'coordination_locks_excluded':locks,
 'external_pin_checks':len(external_checks),'profile_closures':sorted(profiles),
 'history_runs':5,'history_cases':1496,'history_sessions':1496,'history_frames':150821,
 'qualified_cases':1147,'qualified_sessions':1148,'qualified_frames':138308,
 'same_final_frontend_populations':{'L1_F32':410,'weighted_F32_MSE':173,'unweighted_F64_MSE':93,'current12_regressions':308},
 'separate_frozen11_population':163,'final_image_sha256':'482da50ac3ef3e6f6be299c9069541edbc5e9678faf31bafdeecf7da40eab7db',
 'default_changed':False,'all17_full_contract_gates_remain_open':True,'reference_policy_mutated':False}
mp=save(S/'manifest.json',manifest);save(S/'atom-locations.json',atom_locations)
save(S/'source-inputs-before-after.json',{'sources':input_physical,'ancestor_records':list(ancestor_checked.values()),'external_checks':external_checks,'all_unchanged':True})
report={'status':'PASS_COMPLETE_L1_BASE_SCIENTIFIC_SELECTION','files':len(selected),'bytes':sum(r['bytes']for r in selected),'unique_atoms':len(atom_locations),'atom_bytes':sum(v['bytes']for v in atom_locations.values()),'ancestor_unique_files_read':len(ancestor_checked),'external_pin_checks':len(external_checks),'profile_closures':len(profiles),'manifest':mp,'all_original_byte_and_physical_identities_unchanged':True,'new_native_Torch_compiler_execution':False,'seconds':time.monotonic()-started}
save(S/'report.json',report);print(json.dumps(report,sort_keys=True))
