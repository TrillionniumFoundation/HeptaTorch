from pathlib import Path
import base64,gzip,hashlib,io,json,os,stat,tarfile
R=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-recovered-work-v2/functional-reductions-v1')
W=Path('/tmp/HeptaTorch-functional-reductions-package-v2')
P=Path('/tmp/HeptaTorch-functional-reductions-publication-v2')
def enc(x):return (json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def fpin(p):
 h=hashlib.sha256();n=0
 with p.open('rb') as f:
  for b in iter(lambda:f.read(65536),b''):h.update(b);n+=len(b)
 return {'bytes':n,'sha256':h.hexdigest()}
def physical(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1
 return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def stable(p):
 before=physical(p);b=p.read_bytes();assert physical(p)==before
 return b,before
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b)
def add(tf,name,b,mode):
 t=tarfile.TarInfo(name);t.size=len(b);t.mode=mode;t.uid=t.gid=0;t.mtime=0;tf.addfile(t,io.BytesIO(b))
paths=sorted(p for p in R.rglob('*') if p.is_file() or p.is_symlink())
rows=[]
for p in paths:
 b,ph=stable(p);rows.append({'path':p.relative_to(R).as_posix(),'source':str(p),'physical':ph,'mode':stat.S_IMODE(ph[2]),**pin(b)})
manifest={'schema':'heptatorch.functional-reductions.complete-originals.v1','root':str(R),'logical_files':len(rows),'logical_bytes':sum(r['bytes'] for r in rows),'files':rows,
 'publication_snapshot_is_new_physical_observation':True,'historic_actual_identities_remain_in_original_records':True}
mb=enc(manifest);save(W/'original-manifest.json',mb)
archive=W/'complete-originals.tar.gz'
with archive.open('xb') as f,gzip.GzipFile(filename='',fileobj=f,mode='wb',compresslevel=6,mtime=0) as gz,tarfile.open(fileobj=gz,mode='w|',format=tarfile.PAX_FORMAT) as tf:
 add(tf,'manifest.json',mb,0o644)
 for row,p in zip(rows,paths,strict=True):
  b,ph=stable(p);assert ph==row['physical'] and pin(b)=={k:row[k] for k in ('bytes','sha256')}
  add(tf,'originals/'+row['path'],b,row['mode'])
assert [p.relative_to(R).as_posix() for p in sorted(R.rglob('*')) if p.is_file() or p.is_symlink()]==[r['path'] for r in rows]
h=hashlib.sha256();size=0
with gzip.open(archive,'rb') as f:
 for b in iter(lambda:f.read(65536),b''):h.update(b);size+=len(b)
tp={'bytes':size,'sha256':h.hexdigest()};byname={r['path']:r for r in rows};seen=set()
with tarfile.open(archive,'r|gz') as tf:
 it=iter(tf);m=next(it);assert m.name=='manifest.json' and m.isreg() and tf.extractfile(m).read()==mb
 for item in it:
  assert item.isreg() and item.name.startswith('originals/')
  name=item.name[10:];assert name in byname and name not in seen;row=byname[name]
  b=tf.extractfile(item).read();original,ph=stable(R/name)
  assert b==original and pin(b)=={k:row[k] for k in ('bytes','sha256')} and ph==row['physical']
  assert item.size==row['bytes'] and item.mode==row['mode'];seen.add(name)
assert seen==set(byname)
parts=[];offset=0
with archive.open('rb') as f:
 for number,b in enumerate(iter(lambda:f.read(48000),b'')):
  raw=base64.b64encode(b)+b'\n';name='archive/part-%05d.b64'%number
  save(P/name,raw);assert (P/name).read_bytes()==raw
  parts.append({'path':name,**pin(raw),'decoded':pin(b),'decoded_offset':offset});offset+=len(b)
idx={'schema':'heptatorch.functional-reductions.complete-archive.v1','original_root':str(R),
 'archive':fpin(archive),'tar':tp,'manifest':pin(mb),'parts':parts,
 'logical_files':len(rows),'logical_bytes':manifest['logical_bytes'],
 'complete_h_remote_originals':1412,'nested_h_archive':{'bytes':462623,'sha256':'acdb936748abe047630529a642aed9d58c868bb1d9adaf5f992f78500493a5ea'},
 'native_images_external_not_copied':True,'default_promoted':False,'source33_qualified':False,'original35_qualified':False}
save(P/'archive-index.json',enc(idx))
report={'status':'PASS_COMPLETE_ARCHIVE_WHOLE_READBACK','files':len(rows),'logical_bytes':manifest['logical_bytes'],'archive':idx['archive'],'tar':tp,'manifest':idx['manifest'],'originals_all_bytes_modes_and_physical_ids_unchanged':True,'native_executed':False,'torch_executed':False}
save(P/'evidence/seal-readback.json',enc(report))
print(json.dumps(report,sort_keys=True))
