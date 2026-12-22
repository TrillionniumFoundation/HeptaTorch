"""Freeze full activation/mode originals with one fixed F64J payload predecessor."""
import gzip,hashlib,io,json,os,re,stat,sys,tarfile,time
from pathlib import Path,PurePosixPath
P=Path('/var/tmp/HeptaTorch-activation-mode-joint-publication-v1')
S=P/'scientific-final-v1'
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
 assert depth<=6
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
pb,pph=read(P/'source/scientific-selection-plan-v1.json');plan=json.loads(pb);assert plan['schema']=='heptatorch.activation-mode.scientific-selection-plan.v1'
ancestor=plan['ancestor'];aroot=Path(ancestor['root']);ab,aph=read(aroot/'manifest.json');assert pin(ab)==ancestor['manifest'];am=json.loads(ab)
assert am['schema']==ancestor['schema']and len(am['files'])==ancestor['files']
by_hash={};by_source={}
for r in am['files']:
 by_hash.setdefault(r['sha256'],r);assert r['source']not in by_source;by_source[r['source']]=r
selected=[];sources={};paths=set();atoms={};ancestor_checked={};locks=[];input_physical={};external_checks=[];complete_roots={};inventory_metadata=[];excluded_copies=[]
def expect(p,b,ph,want):
 if want is None:return
 assert pin(b)=={k:want[k]for k in('bytes','sha256')},('bytes',str(p))
 if 'mode'in want:assert stat.S_IMODE(int(ph['st_mode']))==want['mode'],('mode',str(p))
 old=want.get('physical',want.get('physical9'))
 if old is not None:
  if isinstance(old,list):assert len(old)in(7,9)and [int(ph[k])for k in FIELDS[:len(old)]]==old,('physical list',str(p))
  else:
   aliases={'device':'st_dev','inode':'st_ino','mode':'st_mode','links':'st_nlink','bytes':'st_size','mtime_ns':'st_mtime_ns','ctime_ns':'st_ctime_ns'}
   if set(old)==set(aliases):old={aliases[k]:v for k,v in old.items()}
   assert all(k in ph and ph[k]==str(v)for k,v in old.items()),('physical mapping',str(p))
def add(source,want=None,origin=None):
 p=Path(source);key=str(p);assert p.is_absolute()and '..'not in p.parts
 assert key not in plan['private_excluded_files']and not any(key==x or key.startswith(x+'/')for x in plan['private_excluded_roots']),('private source excluded',key)
 b,ph=read(p);expect(p,b,ph,want);bp=pin(b);mode=stat.S_IMODE(int(ph['st_mode']))
 if key in sources:
  old=sources[key];assert old['physical']==ph and old['mode']==mode and {k:old[k]for k in('bytes','sha256')}==bp;return old
 rel=safe('originals/'+key.lstrip('/'));assert rel not in paths;paths.add(rel);assert not scan(rel,b),('private SDK marker',key)
 sha=bp['sha256']
 if sha in by_hash:
  row=by_hash[sha];src=aroot/'restored'/safe(row['path']);assert src.resolve(strict=True)==src
  if row['path']not in ancestor_checked:
   bb,bph=read(src);assert pin(bb)=={k:row[k]for k in('bytes','sha256')}and stat.S_IMODE(int(bph['st_mode']))==row['mode']
   ancestor_checked[row['path']]={'path':str(src),'physical':bph,**pin(bb)}
  assert src.read_bytes()==b;recipe={'kind':'f64-record','path':row['path'],'sha256':sha}
 else:
  if sha in atoms:assert Path(atoms[sha]['path']).read_bytes()==b
  else:
   path=S/'atoms'/sha;save(path,b);atoms[sha]={'path':str(path),'bytes':len(b)}
  recipe={'kind':'atom','sha256':sha}
 row={'source':key,'path':rel,**bp,'mode':mode,'physical':ph,'recipe':recipe,'closure_origin':origin}
 selected.append(row);sources[key]=row;input_physical[key]=ph;return row
fixed={}
def tree_files(root):
 root=Path(root);assert root.is_dir()and not root.is_symlink();result=[]
 for p in sorted(root.rglob('*')):
  if p.is_dir():assert not p.is_symlink();continue
  if p.name.startswith('.hepta-lock-'):assert p.stat().st_size==0;locks.append(str(p));continue
  assert not p.is_symlink();result.append(p)
 return result
def add_tree(root,origin,exclude=()):
 count=0
 for p in tree_files(root):
  if any(p.is_relative_to(Path(x))for x in exclude):continue
  want=fixed.get(str(p))
  if want is None and str(p)in by_source:want=by_source[str(p)]
  add(p,want,origin);count+=1
 assert count,('empty required directory',str(root))
def walk(value,ledger,key=None):
 if isinstance(value,dict):
  path=value.get('source')or value.get('path')or key
  if isinstance(path,str)and path.startswith('/')and type(value.get('bytes'))is int and isinstance(value.get('sha256'),str):
   add(path,value,'exact-closure-ledger:'+ledger);external_checks.append({'source':path,'ledger':ledger,'bytes':value['bytes'],'sha256':value['sha256']})
  for k,v in value.items():walk(v,ledger,k if isinstance(k,str)and k.startswith('/')else None)
 elif isinstance(value,list):
  for v in value:walk(v,ledger)
handoffs=[]
for hp in plan['handoffs']:
 add(hp['path'],hp,'frozen-handoff');h=json.loads(Path(hp['path']).read_bytes());handoffs.append(h)
for index,ip in enumerate(plan['inventories']):
 add(ip['path'],ip,'frozen-complete-inventory');inv=json.loads(Path(ip['path']).read_bytes());rows=inv['files']
 assert len(rows)==ip['files']and sum(r['bytes']for r in rows)==ip['bytes_total']
 for r in rows:
  source=r.get('source',r.get('path'));add(source,r,'frozen-complete-inventory:'+ip['path'])
  if source in fixed:
   old=fixed[source];assert {k:old[k]for k in('bytes','sha256')}=={k:r[k]for k in('bytes','sha256')}
  else:fixed[source]=r
 roots=inv.get('roots',handoffs[index].get('all_roots_preserved',[]))
 if isinstance(roots,dict):roots=list(roots.values())
 for root in roots:
  members={r.get('source',r.get('path'))for r in rows if r.get('source',r.get('path')).startswith(root.rstrip('/')+'/')}
  actual={str(p)for p in tree_files(root)};assert actual==members,('frozen root completeness',root,sorted(actual-members),sorted(members-actual))
  complete_roots[root]={'files':len(actual),'bytes':sum(sources[p]['bytes']for p in actual)}
 inventory_metadata.append({'path':ip['path'],'files':len(rows),'bytes':sum(r['bytes']for r in rows),'all_full_bytes_and_historical_physical_fields_equal':True})
for hp,h in zip(plan['handoffs'],handoffs):
 walk(h,hp['path'])
 if 'external_reference_ledger'in h:
  ep=h['external_reference_ledger'];add(ep['path'],ep,'frozen-external-reference-ledger');walk(json.loads(Path(ep['path']).read_bytes()),ep['path'])
for root in plan['extra_roots']:add_tree(root,'complete-handoff-and-independent-review-root')
for root in plan['portable_roots']:
 root=Path(root);excluded=[str(p)for p in root.iterdir()if p.is_dir()and p.name in('restored-inputs','restored-inputs-v1')]
 excluded_copies.extend(excluded);add_tree(root,'complete-portable-source-derivations-and-execution-records',excluded)
 for name in('required-inputs.json','historical-inputs.json','historical-inputs-nine.json'):
  p=root/name
  if p.exists():walk(json.loads(p.read_bytes()),str(p))
history=json.loads((P/'source/history-plan-v1.json').read_bytes());profiles={r['profile']for r in history['runs']+history['controls']}
for run in history['runs']:
 for key in('plan','observer','runner','comparer','capture_request','replay_request','compare_request'):add(run[key],origin='actual-executed-history-request')
 add_tree(run['reference'],'complete-original-frozen-reference-directory');add_tree(Path(run['runner']).parent,'complete-original-worker-source')
for run in history['controls']:
 for key in('runner','plan','capture_request','replay_request'):add(run[key],origin='actual-native-control-request')
F=Path('/var/tmp/HeptaTorch-root-env6-axis-copy-mse-fusion-v1');M=Path('/var/tmp/HeptaTorch-root-env6-mse93-v1');T=Path('/var/tmp/HeptaTorch-root-env6-loadstate286-v1/primary-entry-v1/originals/task')
for root in[F/'qualification-v1/axis-inputs',M/'frozen/source',M/'frozen/plans',M/'reference/actual-v1',T/'source',T/'frozen-v1',T/'reference-v1/restored-originals/actual-v1']:
 add_tree(root,'complete-frozen-471-external-reference-and-worker-directory')
reg=Path('/var/tmp/HeptaTorch-mode-tanh-regression308-successor-v2/regression308-v1/profiles');profiles.update(str(p)for p in reg.glob('*.json'))
for source in sorted(profiles):
 add(source,origin='actual-executed-profile');profile=json.loads(Path(source).read_bytes());modules=profile['modules']
 if isinstance(modules,list):modules={r['name']:{k:r[k]for k in('bytes','sha256')}for r in modules}
 assert len(modules)==12
 for name,want in modules.items():assert Path(name).name==name;add(Path(profile['bindings'])/name,want,'executed-profile-module:'+source)
 products=profile.get('products',{k:profile[k]for k in('image','runtime','build')if k in profile})
 for want in products.values():add(want['path'],want,'executed-profile-product:'+source)
add_tree(P/'readers-v1','exact-public-reader-source-and-forward-inverse')
add_tree(P/'source','complete-public-selection-and-history-provenance')
assert len(selected)==len(sources)==len(paths)
for source,ph in input_physical.items():
 b,current=read(Path(source));assert current==ph and pin(b)=={k:sources[source][k]for k in('bytes','sha256')},('source changed',source)
for row in ancestor_checked.values():
 b,current=read(Path(row['path']));assert current==row['physical']and pin(b)=={k:row[k]for k in('bytes','sha256')}
assert phys(aroot/'manifest.json')==aph and phys(P/'source/scientific-selection-plan-v1.json')==pph
manifest={'schema':'heptatorch.activation-mode.scientific-records.v1','files':selected,'ancestors':[{k:v for k,v in ancestor.items()if k not in('root','schema')}],
 'atoms':{'count':len(atoms),'bytes':sum(v['bytes']for v in atoms.values()),'sha256':sorted(atoms)},
 'private_excluded_roots':plan['private_excluded_roots'],'private_excluded_files':plan['private_excluded_files'],'coordination_locks_excluded':sorted(set(locks)),
 'complete_scientific_roots':complete_roots,'inventory_checks':inventory_metadata,'exact_external_pin_checks':len(external_checks),'profile_closures':sorted(profiles),
 'excluded_fresh_copy_roots':excluded_copies,'excluded_copy_reason':'All original input bytes, independent before/after identities and complete execution records retained; prior fresh-copy payloads can be rederived and are not claimed to retain original inode metadata.',
 'history_runs':16,'history_numeric_cases':2800,'history_numeric_sessions':2800,'history_numeric_frames':261872,'history_control_checks':22,'history_control_sessions':6,'history_control_frames':244,
 'all_saved_record_numeric_cases':3271,'all_saved_record_checks':3293,'all_saved_record_sessions':3278,'all_saved_record_frames':316528,
 'final_combined':history['final_combined'],'final_image_sha256':'bccbaa130c8161b6d7e781a79c4c65cd8d6da1b730152693e3034c38d5b7653a',
 'invalid_observer_history_is_not_final_functional_coverage':True,'old_39_frame_failure_preserved':True,'frozen_163_legacy_frontend_separate':True,
 'default_changed':False,'all17_full_contract_gates_remain_open':True,'reference_policy_mutated':False,'new_native_Torch_compiler_execution':False}
mp=save(S/'manifest.json',manifest);save(S/'atom-locations.json',atoms)
save(S/'source-inputs-before-after.json',{'sources':input_physical,'ancestor_records':list(ancestor_checked.values()),'external_checks':external_checks,'all_full_bytes_and_physical9_unchanged':True})
report={'status':'PASS_COMPLETE_ACTIVATION_MODE_SCIENTIFIC_SELECTION','files':len(selected),'bytes':sum(r['bytes']for r in selected),'unique_atoms':len(atoms),'atom_bytes':sum(v['bytes']for v in atoms.values()),'ancestor_unique_files_read':len(ancestor_checked),'external_pin_checks':len(external_checks),'profile_closures':len(profiles),'complete_inventory_roots':len(complete_roots),'manifest':mp,'all_original_byte_and_physical_identities_unchanged':True,'native_Torch_compiler_executed':False,'seconds':time.monotonic()-started}
save(S/'report.json',report);print(json.dumps(report,sort_keys=True))
