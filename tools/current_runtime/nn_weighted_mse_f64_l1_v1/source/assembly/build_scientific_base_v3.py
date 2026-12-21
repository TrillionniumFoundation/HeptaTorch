"""Freeze all standalone strict weighted-F64 and joint F64/L1 scientific originals."""
import gzip,hashlib,io,json,os,re,stat,sys,tarfile,time
from pathlib import Path,PurePosixPath
P=Path('/var/tmp/HeptaTorch-weighted-f64-joint-publication-v1')
S=P/'scientific-base-v3'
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
ancestors=[
 {'kind':'l1-record','root':'/var/tmp/HeptaTorch-l1-publication-v1/public-entry-v1/restore','manifest':{'bytes':17694672,'sha256':'b97130046a9ad9abe4f70ee799e8f493c60bef59441be9e18340e976ed99b59b'},'files':17380,'schema':'heptatorch.l1-f32.scientific-records.v1','namespace':'tools/current_runtime/nn_l1_loss_v1','tree':'635daf8697f4ec891972b8cbcdc22438ac2953fc'},
 {'kind':'weighted-record','root':'/var/tmp/HeptaTorch-root-weighted-entry-independent-v1/public-entry/restore','manifest':{'bytes':32405840,'sha256':'deac0337ea044cd2b5b79ba2cbdf093151f21f28209b9d95c9d28dbbfe34f957'},'files':32703,'schema':'heptatorch.weighted-mse.scientific-records.v1','namespace':'tools/current_runtime/nn_weighted_mse_loss_v1','tree':'dd27901b3d38b88b9cc11c07b7daee8359c0deb2'}]
ancestor_by_source={};ancestor_by_hash={};ancestor_manifests=[];ancestor_physical={}
for a in ancestors:
 root=Path(a['root']);ab,aph=read(root/'manifest.json');assert pin(ab)==a['manifest']
 am=json.loads(ab);assert am['schema']==a['schema']and len(am['files'])==a['files']
 ancestor_physical[str(root/'manifest.json')]=aph
 for r in am['files']:
  if r['source']in ancestor_by_source:
   old=ancestor_by_source[r['source']][1];assert {k:old[k]for k in('bytes','sha256','mode','physical')}=={k:r[k]for k in('bytes','sha256','mode','physical')}
  else:ancestor_by_source[r['source']]=(a,r)
  ancestor_by_hash.setdefault(r['sha256'],(a,r))
 ancestor_manifests.append({k:v for k,v in a.items()if k not in('root','schema')})
private_roots=[str(P/'private'),'/var/tmp/HeptaTorch-weighted-mse-f64-operator-private-v1','/var/tmp/HeptaTorch-weighted-core-resume-private-v1','/var/tmp/HeptaTorch-mse-f64-compat-operator-private-v1']
excluded_files=['/var/tmp/HeptaTorch-root-l1-f32-v1/publication-handoff-v1.json']
selected=[];sources={};paths=set();atom_locations={};ancestor_checked={};input_physical={};locks=[];external_checks=[];inventory_roots={};directory_references=[]
def expected_check(path,pb,ph,mode,expected):
 if expected is None:return
 assert pb=={k:expected[k]for k in('bytes','sha256')},('byte pin',str(path),pb,expected)
 if 'mode'in expected:assert mode==expected['mode'],('mode',str(path))
 if 'physical'in expected:
  old=expected['physical']
  if isinstance(old,list):assert len(old)in(7,9)and [int(ph[k])for k in FIELDS[:len(old)]]==old,('physical',str(path))
  else:
   alias={'device':'st_dev','inode':'st_ino','mode':'st_mode','links':'st_nlink','bytes':'st_size','mtime_ns':'st_mtime_ns','ctime_ns':'st_ctime_ns'}
   if set(old)==set(alias):old={alias[k]:v for k,v in old.items()}
   assert all(k in ph and ph[k]==str(v)for k,v in old.items()),('physical',str(path))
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
  a,ar=ancestor_by_hash[pb['sha256']];ap=Path(a['root'])/'restored'/safe(ar['path']);ak=a['kind']+':'+ar['path']
  if ak not in ancestor_checked:
   bb,bph=read(ap);assert pin(bb)=={k:ar[k]for k in('bytes','sha256')}and stat.S_IMODE(int(bph['st_mode']))==ar['mode']
   ancestor_checked[ak]={'kind':a['kind'],'path':str(ap),'physical':bph,**pin(bb)}
  assert ap.read_bytes()==b;recipe={'kind':a['kind'],'path':ar['path'],'sha256':pb['sha256']}
 else:
  sha=pb['sha256'];atom=S/'atoms'/sha
  if sha in atom_locations:assert atom.read_bytes()==b
  else:save(atom,b);atom_locations[sha]={'path':str(atom),'bytes':len(b)}
  recipe={'kind':'atom','sha256':sha}
 row={'path':logical,'source':key,**pb,'mode':mode,'physical':ph,'recipe':recipe}
 if origin:row['closure_origin']=origin
 selected.append(row);sources[key]=row;input_physical[key]=ph;return row
handoffs=[
 {'path':'/var/tmp/HeptaTorch-weighted-f64-mse-handoff-v1/handoff.json','bytes':23133,'sha256':'c34a96b108a341592034fc613f06fa48f3bbaf6978df1cc30003467e7ad2dfb9','inventory_count':15397},
 {'path':'/var/tmp/HeptaTorch-weighted-f64-l1-joint-handoff-v1/handoff.json','bytes':17322,'sha256':'adf21988f449d3408c9055229be5c8abd4d8f138da0aff0b1e9a8f66608ee610','inventory_count':11300}]
fixed_inventory={}
for hpin in handoffs:
 add(hpin['path'],hpin,'exact-frozen-scientific-handoff');h=json.loads(Path(hpin['path']).read_bytes())
 ip=h['scientific_inventory'];add(ip['path'],ip,'exact-frozen-scientific-inventory');inv=json.loads(Path(ip['path']).read_bytes());assert len(inv['files'])==hpin['inventory_count']
 for row in inv['files']:
  assert row['path']not in fixed_inventory;fixed_inventory[row['path']]=row
  add(row['path'],row,'complete-frozen-scientific-inventory')
 for root,counts in inv['roots'].items():
  assert root not in inventory_roots;members={r['path']for r in inv['files']if r['root']==root}
  assert len(members)==counts['files']and sum(r['bytes']for r in inv['files']if r['root']==root)==counts['bytes']
  actual=set()
  for p in sorted(Path(root).rglob('*')):
   if p.is_dir():assert not p.is_symlink();continue
   if p.name.startswith('.hepta-lock-'):assert p.stat().st_size==0;locks.append(str(p));continue
   assert not p.is_symlink();actual.add(str(p))
  assert actual==members,('frozen root inventory completeness',root,sorted(actual-members),sorted(members-actual))
  inventory_roots[root]=counts
 ep=h['external_reference_ledger'];add(ep['path'],ep,'exact-external-reference-ledger');ext=json.loads(Path(ep['path']).read_bytes())
 assert not ext['nonexistent_references']and not ext['private_files_excluded']
 for row in ext['exact_existing_files']:
  add(row['path'],row,'exact-external-reference-ledger:'+ep['path']);external_checks.append({'source':row['path'],'ledger':ep['path'],**{k:row[k]for k in('bytes','sha256')}})
 directory_references.extend(ext['directory_references'])
def add_tree(root,origin):
 root=Path(root);assert root.is_dir()and not root.is_symlink();count=0
 for p in sorted(root.rglob('*')):
  if p.is_dir():assert not p.is_symlink();continue
  if p.name.startswith('.hepta-lock-'):assert p.stat().st_size==0;locks.append(str(p));continue
  expected=fixed_inventory.get(str(p))
  if expected is None and str(p)in ancestor_by_source:expected=ancestor_by_source[str(p)][1]
  add(p,expected,origin);count+=1
 assert count,('empty required directory',str(root))
plan=json.loads((P/'readers-v1/history-plan.json').read_bytes());profiles={r['profile']for r in plan['runs']}
for run in plan['runs']:
 for key in('plan','observer','runner','comparer','replay_request','compare_request'):
  if key in run:add(run[key],origin='actual-executed-history-request-closure')
 add_tree(run['reference'],'complete-frozen-reference-directory')
 add_tree(Path(run['runner']).parent,'complete-original-observer-reader-source')
F=Path('/var/tmp/HeptaTorch-root-env6-axis-copy-mse-fusion-v1')
M=Path('/var/tmp/HeptaTorch-root-env6-mse93-v1')
T=Path('/var/tmp/HeptaTorch-root-env6-loadstate286-v1/primary-entry-v1/originals/task')
for root in [F/'qualification-v1/axis-inputs',M/'frozen/source',M/'frozen/plans',M/'reference/actual-v1',T/'source',T/'frozen-v1',T/'reference-v1/restored-originals/actual-v1']:
 add_tree(root,'complete-frozen-471-external-source-reference-closure')
regression_roots=[Path('/var/tmp/HeptaTorch-weighted-mse-f64-v1/candidate5-regression-controls-v1'),Path('/var/tmp/HeptaTorch-weighted-f64-l1-joint-v1/regression-controls-v1')]
for root in regression_roots:profiles.update(str(p)for p in(root/'regression308-v1/profiles').glob('*.json'))
for source in sorted(profiles):
 add(source,origin='executed-population-profile');profile=json.loads(Path(source).read_bytes());modules=profile['modules']
 if isinstance(modules,list):modules={r['name']:{k:r[k]for k in('bytes','sha256')}for r in modules}
 assert len(modules)==12
 for filename,expected in modules.items():assert Path(filename).name==filename;add(Path(profile['bindings'])/filename,expected,'executed-profile-module:'+source)
 products=profile.get('products',{k:profile[k]for k in('image','runtime','build')if k in profile})
 for expected in products.values():add(expected['path'],expected,'executed-profile-product:'+source)
def walk(v,ledger,key=None):
 if isinstance(v,dict):
  source=v.get('path')or key
  if isinstance(source,str)and source.startswith('/')and type(v.get('bytes'))is int and isinstance(v.get('sha256'),str):
   add(source,v,'exact-external-input-ledger:'+ledger);external_checks.append({'source':source,'ledger':ledger,'bytes':v['bytes'],'sha256':v['sha256']})
  for k,x in v.items():walk(x,ledger,k if isinstance(k,str)and k.startswith('/')else None)
 elif isinstance(v,list):
  for x in v:walk(x,ledger)
ledger_paths=sorted(k for k in fixed_inventory if Path(k).suffix=='.json'and ('inputs-before'in Path(k).name or Path(k).name in('inputs.json','historical-inputs.json','required-inputs.json')))
historical_origin_only_ledgers={
 '/var/tmp/HeptaTorch-weighted-mse-f64-v1/candidate5-regression-controls-v1/regression163-v1/work/required-regressions-v10r1/rng18/frozen/inputs.json',
 '/var/tmp/HeptaTorch-weighted-f64-l1-joint-v1/regression-controls-v1/regression163-v1/work/required-regressions-v10r1/rng18/frozen/inputs.json'}
assert historical_origin_only_ledgers.issubset(set(ledger_paths))
ledger_paths=[p for p in ledger_paths if p not in historical_origin_only_ledgers]
for key in ledger_paths:walk(json.loads(Path(key).read_bytes()),key)
historical_origin_bindings=[]
classification=json.loads((P/'source/historical-ledger-path-classification-v1.json').read_bytes())
assert len(classification['missing'])==60 and {r['ledger']for r in classification['missing']}==historical_origin_only_ledgers
for r in classification['missing']:
 assert r['path'].startswith('/workspace/HeptaTorch-rng-successor18-v1/')and not Path(r['path']).exists()
 copy=Path(r['ledger']).parent.parent/r['path'].removeprefix('/workspace/HeptaTorch-rng-successor18-v1/')
 row=add(copy,fixed_inventory[str(copy)],'actual-frozen-successor18-copy-not-retired-origin')
 equal={k:row[k]for k in('bytes','sha256')}=={k:r[k]for k in('bytes','sha256')}
 historical_origin_bindings.append({**r,'current_copy':str(copy),'current_copy_pin':{k:row[k]for k in('bytes','sha256')},'bytes_equal':equal,'historical_origin_current_physical_identity_claimed':False})
different=[r for r in historical_origin_bindings if not r['bytes_equal']]
assert len(different)==4 and {Path(r['path']).name for r in different}=={'nn.py','profile.json'}
add_tree(P/'readers-v1','public-reader-derivations-and-frozen-history-plan')
for p in [Path(__file__),P/'source/build_scientific_base_v2.py',P/'source/scientific-base-v2-failure.json',P/'source/historical-physical-field-schema-v1.json',P/'source/build_scientific_base_v1.py',P/'source/scientific-base-v1-failure.json',P/'source/historical-ledger-path-classification-v1.json',P/'source/historical-ledger-copy-check-v1.json',P/'source/historical-ledger-content-check-v1.json',P/'source/build_readers_v1.py',P/'source/readers-build-input-v1.json',P/'source/history-roots-v1.json',P/'source/probe_history_requests_v1.py',P/'source/history-plan-v1.json']:add(p,origin='public-selection-and-reader-provenance')
assert len(selected)==len(sources)==len(paths)
for path,ph in input_physical.items():assert phys(Path(path))==ph,('source changed during selection',path)
for r in ancestor_checked.values():assert phys(Path(r['path']))==r['physical']
for path,ph in ancestor_physical.items():assert phys(Path(path))==ph
manifest={'schema':'heptatorch.weighted-f64-l1.scientific-base.v1','files':selected,'ancestors':ancestor_manifests,
 'atoms':{'count':len(atom_locations),'bytes':sum(v['bytes']for v in atom_locations.values()),'sha256':sorted(atom_locations)},
 'private_excluded_roots':private_roots,'private_excluded_files':excluded_files,'coordination_locks_excluded':sorted(set(locks)),
 'complete_scientific_inventory_roots':inventory_roots,'external_pin_checks':len(external_checks),'input_ledgers_consumed':ledger_paths,'profile_closures':sorted(profiles),
 'directory_references_metadata':directory_references,'directory_references_are_not_asserted_complete_file_closures':True,
 'historical_origin_only_ledgers':sorted(historical_origin_only_ledgers),'historical_origin_copy_bindings':historical_origin_bindings,'retired_historical_origin_paths_recovered':False,
 'history_runs':14,'history_cases':2091,'history_sessions':2091,'history_frames':237013,
 'all_saved_record_execution_cases':3033,'all_saved_record_execution_sessions':3035,'all_saved_record_execution_frames':345219,
 'final_J_main':{'cases':1320,'sessions':1321,'frames':161526},'final_J_diagnostic9':{'cases':9,'sessions':9,'frames':309},
 'final_J_including_diagnostic9':{'cases':1329,'sessions':1330,'frames':161835},
 'final_J_current12_including_diagnostic9':{'cases':1166,'sessions':1167,'frames':146303},'separate_frozen11':{'cases':163,'sessions':163,'frames':15532},
 'N_image_sha256':'122a6292b186d630658415c77d3490ca400f7c1ac39ee07dda05d28a19241630','J_image_sha256':'84b87353c3ce2c70fd58c7391de351cc1a183b14347c6143de555b208eddadf0',
 'default_changed':False,'all17_full_contract_gates_remain_open':True,'reference_policy_mutated':False,'new_native_Torch_compiler_execution':False}
mp=save(S/'manifest.json',manifest);save(S/'atom-locations.json',atom_locations)
save(S/'source-inputs-before-after.json',{'sources':input_physical,'ancestor_records':list(ancestor_checked.values()),'external_checks':external_checks,'all_unchanged':True})
report={'status':'PASS_COMPLETE_N_AND_J_BASE_SCIENTIFIC_SELECTION','files':len(selected),'bytes':sum(r['bytes']for r in selected),'unique_atoms':len(atom_locations),'atom_bytes':sum(v['bytes']for v in atom_locations.values()),'ancestor_unique_files_read':len(ancestor_checked),'external_pin_checks':len(external_checks),'profile_closures':len(profiles),'complete_inventory_roots':len(inventory_roots),'manifest':mp,'all_original_byte_and_physical_identities_unchanged':True,'directory_references_not_overclaimed':True,'new_native_Torch_compiler_execution':False,'seconds':time.monotonic()-started}
save(S/'report.json',report);print(json.dumps(report,sort_keys=True))
