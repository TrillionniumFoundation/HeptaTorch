"""Package every frozen SiLU376 original, sharing only exact atoms from immutable Joint3892."""
import pathlib,sys,json,hashlib,stat,os,tarfile,io,lzma,base64,re,gzip,time
P=pathlib.Path('/var/tmp/HeptaTorch-silu376-publication-r36-v1')
S=P/'complete-scientific-v1'
OUT=P/'payload-v2'
PACKET=P/'repository-v2/tools/current_runtime/nn_silu_f32_v1'
F=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns','st_uid','st_gid')
SNAPSHOT={'bytes':13970652,'sha256':'ec161fe520c83ce063cc740c9831e4a444d397abc31fc750e21ed9f6a44a3953'}
MANIFEST={'bytes':4868735,'sha256':'0f7dcbfb624ab43e3e20cf95440615315709ee2b5bf98753aaf95dac84ff0f90'}
PARENT_MANIFEST={'bytes':73638406,'sha256':'ba701ca892dffbff2204e03bc88efcb7ebc2597d907ce86badc917d3f355526e'}
PARENT_INDEX={'bytes':191169,'sha256':'51a17a404e6af23153ca124550f6baa2a3cbe20cadad635a9a5ee056e029d63e'}
PARENT_TREE='feead35fbd362990a6d4cedbc719b2b27e0a64c6'
PRIVATE=re.compile(rb'"(ssh_target|launch_nonce|request_fingerprint|audit_recorded)"\s*:')
SCANNED=set()
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def ph(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not p.is_symlink()
 return {k:str(getattr(s,k)) for k in F}
def safe(s):
 p=pathlib.PurePosixPath(s);assert s and str(p)==s and not p.is_absolute() and '\\' not in s and all(x not in ('.','..') for x in p.parts);return s
def read(p,w=None):
 before=ph(p);b=p.read_bytes();assert ph(p)==before and len(b)==int(before['st_size'])
 if w is not None:assert pin(b)=={k:w[k] for k in ('bytes','sha256')},str(p)
 return b,before
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return pin(b)
def scan(name,b,depth=0):
 assert depth<=6
 if name.endswith(('.json','.jsonl')):assert not PRIVATE.search(b),('private operator marker',name)
 elif name.endswith('.json.gz'):scan(name[:-3],gzip.decompress(b),depth+1)
 elif name.endswith(('.tar.xz','.tar.gz','.tgz','.tar')):
  sha=pin(b)['sha256']
  if sha in SCANNED:return
  seen=set()
  with tarfile.open(fileobj=io.BytesIO(b),mode='r:*') as tf:
   for t in tf:
    assert t.isfile() and safe(t.name)==t.name and t.name not in seen;seen.add(t.name)
    if t.name.endswith(('.json','.jsonl','.json.gz','.tar.xz','.tar.gz','.tgz','.tar')):
     raw=tf.extractfile(t).read();assert len(raw)==t.size;scan(t.name,raw,depth+1)
  SCANNED.add(sha)
def add(tf,name,b):
 t=tarfile.TarInfo(safe(name));t.size=len(b);t.mode=0o644;t.uid=t.gid=t.mtime=0;t.uname=t.gname='';tf.addfile(t,io.BytesIO(b))
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
began=time.monotonic();OUT.mkdir(mode=0o700);PACKET.mkdir(parents=True,exist_ok=False);atoms_root=OUT/'atoms';atoms_root.mkdir()
joint_packet=pathlib.Path('/var/tmp/HeptaTorch-abs-softplus-logsigmoid-joint-publication-v1/repository-v2/tools/current_runtime/abs_softplus_logsigmoid_joint_v1')
index_raw,index_ph=read(joint_packet/'EXECUTION_INPUTS.json',PARENT_INDEX);jindex=json.loads(index_raw);index_rows={r['path']:r for r in jindex['files']}
transport_raw,transport_ph=read(joint_packet/'transport.json',{'bytes':231528,'sha256':'1c2945eb2354ec8bbde9c52ddabcd1deae317c7d682dcb47727d06d338e2af40'});jtransport=json.loads(transport_raw)
assert jtransport['manifest']==PARENT_MANIFEST and jtransport['archive']=={'bytes':37604812,'sha256':'f8b544963efb61fe722b458a4f8adade273732c2792da4524e3dbd80cb51c642'} and len(jtransport['parts'])==836
chunks=[];part_observations=[]
for r in jtransport['parts']:
 name=safe(r['path']);assert {k:index_rows[name][k] for k in ('bytes','sha256')}=={k:r[k] for k in ('bytes','sha256')}
 raw,current=read(joint_packet/name,r);assert raw.endswith(b'\n') and b'\n' not in raw[:-1];chunk=base64.b64decode(raw[:-1],validate=True)
 assert pin(chunk)=={'bytes':r['decoded_bytes'],'sha256':r['decoded_sha256']};chunks.append(chunk);part_observations.append({'path':str(joint_packet/name),**pin(raw),'physical9':current})
parent_archive=b''.join(chunks);assert pin(parent_archive)==jtransport['archive'];write(OUT/'parent-scientific-atoms.tar.xz',parent_archive)
with tarfile.open(fileobj=io.BytesIO(parent_archive),mode='r:xz') as tf:
 first=tf.next();assert first.name=='manifest.json' and first.isfile();parent_raw=tf.extractfile(first).read();assert pin(parent_raw)==PARENT_MANIFEST
parent_path=OUT/'parent-manifest.json';write(parent_path,parent_raw);parent_ph=ph(parent_path);parent=json.loads(parent_raw)
for r in part_observations:assert read(pathlib.Path(r['path']),r)[1]==r['physical9']
assert read(joint_packet/'EXECUTION_INPUTS.json',PARENT_INDEX)[1]==index_ph and read(joint_packet/'transport.json')[1]==transport_ph
write(OUT/'immutable-parent-parts-readback.json',enc({'namespace_tree':PARENT_TREE,'index':PARENT_INDEX,'archive':jtransport['archive'],'manifest':PARENT_MANIFEST,'parts':part_observations,'all_part_bytes_and_current_nine_fields_unchanged':True,'old_missing_cache_not_backfilled':True}))
assert parent['schema']=='heptatorch.abs-softplus-logsigmoid-joint.scientific-base.v1' and parent['private_sdk_included'] is False
assert len(parent['files'])==96765 and sum(r['bytes'] for r in parent['files'])==2237663503
parent_atoms={}
for r in parent['files']:
 if r['sha256'] in parent_atoms:assert parent_atoms[r['sha256']]==r['bytes']
 parent_atoms[r['sha256']]=r['bytes']
source=S/'complete-scientific-originals.tar.xz';snapshot,source_ph=read(source,SNAPSHOT)
with tarfile.open(fileobj=io.BytesIO(snapshot),mode='r:xz') as tf:
 mraw=tf.extractfile('scientific-source-manifest.json').read();assert pin(mraw)==MANIFEST;manifest=json.loads(mraw)
 rows=manifest['files'];assert len(rows)==6604 and sum(r['bytes'] for r in rows)==150304046
 by_member={'restored-inputs-v1/'+safe(r['path']):r for r in rows};assert len(by_member)==len(rows)
 originals=set()
 for r in rows:
  assert r['source'] not in originals and pathlib.Path(r['source']).is_absolute() and r['path']=='originals/'+r['source'].lstrip('/');originals.add(r['source'])
 expected_aux={'metadata/'+n for n in ('frozen-source-rows.json','source-observations.json','exact-byte-recovery-report.json','aggregate-recovery-report.json','handoff.json','inventory.json','external-reference-ledger.json')}|{'current-source-observations.json','scientific-source-manifest.json'}
 atoms={};aux=[];seen=set();scientific=0
 for t in tf:
  assert t.isfile() and safe(t.name)==t.name and t.name not in seen;seen.add(t.name);b=tf.extractfile(t).read();assert len(b)==t.size
  p=pin(b)
  if t.name in by_member:
   r=by_member[t.name];assert p=={k:r[k] for k in ('bytes','sha256')} and t.mode==r['mode'];scientific+=1
  else:
   assert t.name in expected_aux;aux.append({'path':t.name,**p,'mode':t.mode})
  sha=p['sha256']
  if sha in atoms:assert atoms[sha]['bytes']==len(b)
  else:
   scan(t.name,b);shared=sha in parent_atoms
   if shared:assert parent_atoms[sha]==len(b)
   else:write(atoms_root/sha,b)
   atoms[sha]={'sha256':sha,'bytes':len(b),'origin':'immutable_joint3892' if shared else 'this_packet'}
 assert scientific==6604 and seen==set(by_member)|expected_aux and len(seen)==6613
report_raw,report_ph=read(S/'report.json',{'bytes':2276,'sha256':'94865399c88c4f45df032ada0d31164927a058ceca4c859ea4bb35b13022538a'})
rp=pin(report_raw);scan('complete-snapshot-report.json',report_raw);write(atoms_root/rp['sha256'],report_raw);atoms[rp['sha256']]={**rp,'origin':'this_packet'};aux.append({'path':'complete-snapshot-report.json',**rp,'mode':0o600})
aux.sort(key=lambda r:r['path'])
catalog={'schema':'heptatorch.silu376.shared-scientific-atoms.v1','atoms':[atoms[k] for k in sorted(atoms)],'scientific_manifest':MANIFEST,'scientific_files':6604,'scientific_bytes':150304046,'auxiliary_files':len(aux),'source_snapshot':SNAPSHOT,'source_snapshot_current_physical9':source_ph,'source_archive_member_count':6613,'every_source_archive_member_fully_read_and_hash_verified':True,'shared_parent_namespace_tree':PARENT_TREE,'shared_parent_manifest':PARENT_MANIFEST,'shared_parent_packet_index':PARENT_INDEX,'private_operator_SDK_included':False,'new_native_Torch_compiler_observer_execution':False}
catalog_raw=enc(catalog);aux_raw=enc({'schema':'heptatorch.silu376.auxiliary-originals.v1','files':aux})
write(OUT/'manifest.json',mraw);write(OUT/'catalog.json',catalog_raw);write(OUT/'auxiliary-index.json',aux_raw)
archive=OUT/'scientific-atoms.tar.xz'
with archive.open('xb') as f:
 with lzma.LZMAFile(f,'wb',filters=[{'id':lzma.FILTER_LZMA2,'preset':6,'dict_size':64<<20}]) as z:
  with tarfile.open(fileobj=z,mode='w|',format=tarfile.PAX_FORMAT) as tf:
   add(tf,'manifest.json',mraw);add(tf,'catalog.json',catalog_raw);add(tf,'auxiliary-index.json',aux_raw)
   for sha in sorted(atoms):
    if atoms[sha]['origin']=='this_packet':add(tf,'atoms/'+sha,read(atoms_root/sha,atoms[sha])[0])
 f.flush();os.fsync(f.fileno())
expected={'manifest.json':mraw,'catalog.json':catalog_raw,'auxiliary-index.json':aux_raw};seen=set()
with tarfile.open(archive,'r:xz') as tf:
 for t in tf:
  assert t.isfile() and t.name not in seen;seen.add(t.name);b=tf.extractfile(t).read();assert len(b)==t.size
  if t.name in expected:assert b==expected[t.name]
  else:
   assert t.name.startswith('atoms/');r=atoms[t.name[6:]];assert r['origin']=='this_packet' and pin(b)=={k:r[k] for k in ('bytes','sha256')}
local=[r for r in atoms.values() if r['origin']=='this_packet'];shared=[r for r in atoms.values() if r['origin']=='immutable_joint3892']
assert seen==set(expected)|{'atoms/'+r['sha256'] for r in local}
parts=[];digest=hashlib.sha256();size=0
with archive.open('rb') as f:
 while chunk:=f.read(45000):
  name='parts/%05d.xz.b64'%len(parts);raw=base64.b64encode(chunk)+b'\n';parts.append({'path':name,**write(PACKET/name,raw),'decoded_bytes':len(chunk),'decoded_sha256':hashlib.sha256(chunk).hexdigest()});digest.update(chunk);size+=len(chunk)
transport={'schema':'heptatorch.silu376.shared-parent-transport.v1','archive':{'bytes':size,'sha256':digest.hexdigest()},'manifest':MANIFEST,'catalog':pin(catalog_raw),'auxiliary_index':pin(aux_raw),'scientific_files':6604,'scientific_bytes':150304046,'unique_atoms':len(atoms),'local_atoms':len(local),'local_atom_bytes':sum(r['bytes'] for r in local),'shared_atoms':len(shared),'shared_atom_bytes':sum(r['bytes'] for r in shared),'auxiliary_files':len(aux),'parts':parts,'dependency':{'namespace_tree':PARENT_TREE,'packet_index':PARENT_INDEX,'manifest':PARENT_MANIFEST,'relative_packet':'../abs_softplus_logsigmoid_joint_v1','shared_reference_is_not_new_qualification':True},'all_archive_members_fully_read_back':True,'all_original_scientific_files_recoverable':True}
tp=write(PACKET/'transport.json',enc(transport))
assert read(source,SNAPSHOT)[1]==source_ph and read(parent_path,PARENT_MANIFEST)[1]==parent_ph and read(S/'report.json',rp)[1]==report_ph
report={'schema':'heptatorch.silu376.payload-assembly.v1','status':'PASS_COMPLETE_6604_ORIGINALS_WITH_IMMUTABLE_JOINT_SHARED_ATOMS','scientific_files':6604,'scientific_bytes':150304046,'auxiliary_files':len(aux),'source_snapshot':SNAPSHOT,'manifest':MANIFEST,'archive':transport['archive'],'catalog':transport['catalog'],'auxiliary_index':transport['auxiliary_index'],'transport':tp,'parts':len(parts),'unique_atoms':len(atoms),'local_atoms':len(local),'local_atom_bytes':transport['local_atom_bytes'],'shared_atoms':len(shared),'shared_atom_bytes':transport['shared_atom_bytes'],'dependency':transport['dependency'],'all_archive_members_fully_read_back':True,'all_source_bytes_and_nine_physical_fields_unchanged':True,'historical_physical_identity_separate_from_current':True,'private_operator_SDK_included':False,'new_native_Torch_compiler_observer_execution':False,'seconds':time.monotonic()-began}
write(OUT/'report.json',enc(report));print(json.dumps(report,sort_keys=True),flush=True)
