"""Seal the complete immutable scientific selection into public transport parts."""
import base64,hashlib,io,json,lzma,os,stat,sys,tarfile,time
from pathlib import Path,PurePosixPath
P=Path('/var/tmp/HeptaTorch-weighted-f64-joint-publication-v1');E=P/'scientific-final-v1'
Q=P/'repository-v1/tools/current_runtime/nn_weighted_mse_f64_l1_v1'
FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns','st_uid','st_gid')
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def raw(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(p,v):
 b=v if isinstance(v,bytes)else raw(v);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 return pin(b)
def physical(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink()
 return {k:str(getattr(s,k))for k in FIELDS}
def read(p):
 ph=physical(p);b=p.read_bytes();assert physical(p)==ph and len(b)==int(ph['st_size']);return b,ph
def safe(s):
 p=PurePosixPath(s);assert str(p)==s and s and not p.is_absolute()and all(x not in('.','..')for x in p.parts)and '\\'not in s
 return s
def add(tf,name,b):
 t=tarfile.TarInfo(safe(name));t.size=len(b);t.mode=0o644;t.mtime=0;t.uid=t.gid=0;t.uname=t.gname='';tf.addfile(t,io.BytesIO(b))
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
started=time.monotonic();Q.mkdir(parents=True,exist_ok=False)
mraw,mph=read(E/'manifest.json');selection=json.loads((E/'report.json').read_bytes());assert pin(mraw)==selection['manifest']=={'bytes':29301180,'sha256':'c51e48e36d78b29af81e1a78e9d2fdbfd1f13ed82c7d979b9b55c34e6d5928d3'}
manifest=json.loads(mraw);assert manifest['schema']=='heptatorch.weighted-f64-l1.scientific-records.v1'and len(manifest['files'])==selection['files']and sum(x['bytes']for x in manifest['files'])==selection['bytes']
by_source={r['source']:r for r in manifest['files']};assert len(by_source)==len(manifest['files'])
locraw,lph=read(E/'atom-locations.json');locations=json.loads(locraw)
assert len(locations)==manifest['atoms']['count']==selection['unique_atoms']and sum(r['bytes']for r in locations.values())==manifest['atoms']['bytes']==selection['atom_bytes']
atom_observed={};archive=E/'public-scientific-atoms-v1.tar.xz';used=set();n=0
with archive.open('xb')as stream:
 with lzma.LZMAFile(stream,'wb',filters=[{'id':lzma.FILTER_LZMA2,'preset':6,'dict_size':64<<20}])as compressed:
  with tarfile.open(fileobj=compressed,mode='w|',format=tarfile.PAX_FORMAT)as tf:
   add(tf,'manifest.json',mraw)
   for r in manifest['files']:
    if r['recipe']['kind']!='atom'or r['sha256']in used:continue
    k=r['sha256'];p=Path(locations[k]['path']);data,ph=read(p);assert pin(data)=={j:r[j]for j in('bytes','sha256')}
    assert len(data)==locations[k]['bytes'];add(tf,'atoms/'+k,data);used.add(k);n+=len(data);atom_observed[str(p)]=ph
 stream.flush();os.fsync(stream.fileno())
assert used==set(locations)==set(manifest['atoms']['sha256'])and n==manifest['atoms']['bytes']
seen=set();nread=0
with tarfile.open(archive,'r:xz')as tf:
 for m in tf:
  assert m.isfile()and safe(m.name)==m.name and m.name not in seen;seen.add(m.name)
  b=tf.extractfile(m).read();assert len(b)==m.size
  if m.name=='manifest.json':assert b==mraw
  else:assert m.name.startswith('atoms/')and pin(b)['sha256']==m.name[6:]and len(b)==locations[m.name[6:]]['bytes'];nread+=len(b)
assert seen=={'manifest.json'}|{'atoms/'+k for k in used}and nread==n
ah=hashlib.sha256();size=0;parts=[]
with archive.open('rb')as f:
 while data:=f.read(45000):
  name='parts/%04d.xz.b64'%len(parts);content=base64.b64encode(data)+b'\n'
  parts.append({'path':name,**save(Q/name,content),'decoded_bytes':len(data),'decoded_sha256':hashlib.sha256(data).hexdigest()});ah.update(data);size+=len(data)
transport={'schema':'heptatorch.weighted-f64-l1.transport.v1','archive':{'bytes':size,'sha256':ah.hexdigest()},
 'manifest.json':pin(mraw),'parts':parts,'ancestors':manifest['ancestors'],
 'weighted_manifest':next(a['manifest']for a in manifest['ancestors']if a['kind']=='weighted-record'),
 'l1_manifest':next(a['manifest']for a in manifest['ancestors']if a['kind']=='l1-record'),
 'scientific_files':len(manifest['files']),'scientific_bytes':sum(r['bytes']for r in manifest['files']),
 'atoms':manifest['atoms'],'all_archive_members_fully_read_back':True,
 'original_physical_identity_distinct_from_restored_identity':True}
save(Q/'transport.json',transport)
for source,ph in atom_observed.items():assert physical(Path(source))==ph
assert physical(E/'manifest.json')==mph and physical(E/'atom-locations.json')==lph
report={'status':'PASS_COMPLETE_SCIENTIFIC_ARCHIVE_AND_PARTS','scientific_files':len(manifest['files']),'scientific_bytes':sum(r['bytes']for r in manifest['files']),'unique_atoms':len(used),'atom_bytes':n,'archive':transport['archive'],'manifest':pin(mraw),'parts':len(parts),'archive_members_fully_read_back':len(seen),'native_Torch_compiler_executed':False,'seconds':time.monotonic()-started}
save(P/'transport-assembly-v1/report.json',report);print(json.dumps(report,sort_keys=True))
