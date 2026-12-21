"""Select complete weighted histories and native closure into a content-addressed base."""
import gzip,hashlib,io,json,os,re,stat,sys,tarfile,time
from pathlib import Path,PurePosixPath
P=Path('/var/tmp/HeptaTorch-weighted-publication-v1');S=P/'scientific-base-v1'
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
wb,wph=read(P/'private/weighted-fixed-inventory-v1.json')
assert pin(wb)=={'bytes':7151028,'sha256':'1c2a432d853509120c081d81f19a41f34551b3a979942048ce8d950f24d38fe7'}
wi=json.loads(wb);assert wi['files']==10492 and wi['bytes']==156419158
cb,cph=read(C/'handoff-v1/manifest.json')
assert pin(cb)=={'bytes':2974681,'sha256':'df2dd242ab441738b25bb606a563968a3f2418d0d7113f69d3b6368fec1371b0'}
cm=json.loads(cb);assert cm['files']==5279 and cm['logical_bytes']==429056792
jb,jph=read(J/'manifest.json')
assert pin(jb)=={'bytes':4234555,'sha256':'d9e0771966963b960133086c9abf645407b346df0b853da3a5aacdf4f0a8dab9'}
jm=json.loads(jb);assert len(jm['files'])==4845 and sum(r['bytes']for r in jm['files'])==239249786
ancestor={}
for row in jm['files']:ancestor.setdefault(row['sha256'],row)
selected=[];sources={};aliases=[];paths=set();atoms={};ancestor_checked={};ledger={}
def add(logical,p,expected=None,origin=None):
 logical=safe(logical);p=Path(p);key=str(p)
 b,ph=read(p);ip=pin(b);mode=stat.S_IMODE(int(ph['st_mode']))
 if expected:
  assert ip=={k:expected[k]for k in('bytes','sha256')}and mode==expected['mode'],key
  prior=expected['physical']
  if isinstance(prior,list):assert len(prior)==7 and [int(ph[k])for k in FIELDS[:7]]==prior,key
  else:assert all(ph[k]==str(v)for k,v in prior.items()),key
 if key in sources:
  old=sources[key];assert all(old[k]==v for k,v in ip.items())and old['physical']==ph and old['mode']==mode
  aliases.append({'path':logical,'canonical':old['path'],'source':key,**ip,'mode':mode});return
 assert logical not in paths;paths.add(logical)
 hits=scan(logical,b);assert not hits,('unexpected private SDK markers',key,hits)
 if ip['sha256']in ancestor:
  ar=ancestor[ip['sha256']];ap=J/'restored'/safe(ar['path'])
  if ar['path']not in ancestor_checked:
   ab,aph=read(ap);assert pin(ab)=={k:ar[k]for k in('bytes','sha256')}and stat.S_IMODE(int(aph['st_mode']))==ar['mode']
   ancestor_checked[ar['path']]={'source':str(ap),'physical':aph,**pin(ab)}
  assert ap.read_bytes()==b
  recipe={'kind':'joint-record','path':ar['path'],'sha256':ip['sha256']}
 else:
  if ip['sha256']not in atoms:
   save(S/'atoms'/ip['sha256'],b);atoms[ip['sha256']]=len(b)
  else:assert(S/'atoms'/ip['sha256']).read_bytes()==b
  recipe={'kind':'atom','sha256':ip['sha256']}
 row={'path':logical,'source':key,**ip,'mode':mode,'physical':ph,'recipe':recipe}
 if origin is not None:row['closure_origin']=origin
 selected.append(row);sources[key]=row;ledger[key]=ph
for row in wi['rows']:
 assert not row['private_markers']
 add('weighted/'+row['relative'],row['path'],row,origin='weighted-fixed-history')
for row in cm['entries']:
 add('core/'+row['logical_path'],row['original_path'],row,origin='native-combined-scientific-handoff')
for logical,p in [('provenance/weighted-fixed-source-inventory.json',P/'private/weighted-fixed-inventory-v1.json'),
                  ('provenance/core-scientific-handoff-manifest.json',C/'handoff-v1/manifest.json'),
                  ('provenance/core-scientific-handoff-report.json',C/'handoff-v1/report.json'),
                  ('provenance/scientific-base-selector.py',Path(__file__))]:
 add(logical,p,origin='exact-selection-provenance')
assert len(sources)==len(selected)and len(paths)==len(selected)
assert all(phys(Path(p))==ph for p,ph in ledger.items())
assert all(phys(Path(v['source']))==v['physical']for v in ancestor_checked.values())
assert phys(P/'private/weighted-fixed-inventory-v1.json')==wph and phys(C/'handoff-v1/manifest.json')==cph and phys(J/'manifest.json')==jph
manifest={'schema':'heptatorch.weighted-mse.scientific-base.v1','files':selected,'aliases':aliases,
 'ancestor':{'namespace':'tools/current_runtime/axis_copy_mse_integration_v1','tree':'4ef5d83a44e2e31b195c8802520e36242d70bc15','manifest':pin(jb),'files':4845,'bytes':239249786},
 'input_closures':{'weighted_fixed_inventory':pin(wb),'core_scientific_manifest':pin(cb),'weighted_source_files':wi['files'],'core_source_files':cm['files']},
 'atoms':{'count':len(atoms),'bytes':sum(atoms.values()),'sha256':sorted(atoms)},
 'originals_unchanged':True,'all_selected_scientific_bytes_complete':True,'private_excluded_roots':cm['private_excluded_roots']+[str(P/'private')],
 'coordination_locks_excluded':cm['excluded_coordination_locks'],'private_marker_scan':'explicit known raw operator SDK keys; not a general secret detector',
 'current12_weighted_composition_qualified':False,'full_PyTorch_complete':False,'default_promoted':False,'native_Torch_compiler_executed':False}
mp=save(S/'manifest.json',manifest)
save(S/'source-inputs-before-after.json',{'sources':[{'path':p,'physical':ph}for p,ph in ledger.items()],'ancestor_records':list(ancestor_checked.values()),'all_unchanged':True})
report={'status':'PASS_COMPLETE_WEIGHTED_HISTORY_AND_NATIVE_BASE_SELECTION','files':len(selected),'bytes':sum(r['bytes']for r in selected),'aliases':len(aliases),'new_atoms':len(atoms),'new_atom_bytes':sum(atoms.values()),'ancestor_unique_files_read':len(ancestor_checked),'manifest':mp,'all_original_byte_and_physical_identities_unchanged':True,'new_native_Torch_compiler_execution':False,'seconds':time.monotonic()-start}
save(S/'report.json',report);print(json.dumps(report,sort_keys=True))
