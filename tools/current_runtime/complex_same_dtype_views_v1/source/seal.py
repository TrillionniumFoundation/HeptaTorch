"""Freeze complete regular originals, using lossless content-addressed archive bodies."""
import base64,gzip,hashlib,io,json,lzma,os,stat,tarfile,time
from pathlib import Path
P=Path(__file__).resolve().parent;W=P.with_name('HeptaTorch-complex-same-dtype-view-v1');U=P/'repository/tools/current_runtime/complex_same_dtype_views_v1'
ATTRS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
def enc(x):return (json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def physical(p):
 st=p.lstat();assert stat.S_ISREG(st.st_mode) and not p.is_symlink(),p;return {k:getattr(st,k) for k in ATTRS}
def row(p,logical):
 st=physical(p);b=p.read_bytes();assert physical(p)==st
 return {'logical':logical,'original':str(p),'mode':stat.S_IMODE(st['st_mode']),**pin(b),'physical':st}
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
started=time.monotonic();rows=[];seen=set()
for p in sorted(W.rglob('*')):
 if p.is_dir():continue
 rows.append(row(p,'task/'+p.relative_to(W).as_posix()));seen.add(str(p))
for item in json.loads((W/'materialized-v2/inputs-before.json').read_bytes()):
 p=Path(item['path'])
 if str(p) in seen:continue
 prefix=Path('/workspace/HeptaTorch-complex-neg-vector-native-v2/materialized-v1');relative=p.relative_to(prefix).as_posix()
 r=row(p,'basis/'+relative);assert {k:r[k] for k in ('bytes','sha256','physical')}=={k:item[k] for k in ('bytes','sha256','physical')}
 rows.append(r);seen.add(str(p))
rows.sort(key=lambda r:r['logical']);assert len({r['logical'] for r in rows})==len(rows)
blobs={}
for r in rows:
 if r['sha256'] in blobs:assert blobs[r['sha256']]['bytes']==r['bytes']
 else:blobs[r['sha256']]=r
index={'schema':'heptatorch.complete-originals.content-addressed.v1','files':rows,'empty_directories':['task/lifecycle-native-v1'],'count':len(rows),'bytes':sum(r['bytes'] for r in rows),'unique_blobs':len(blobs),'unique_bytes':sum(r['bytes'] for r in blobs.values()),'physical_identity_scope':'Original file identities retained as historical records; any public restoration creates a new physical identity.'}
indexraw=enc(index);write(P/'originals-index.json',indexraw)
archive=P/'complete-originals.tar.xz'
tar_hash=hashlib.sha256();tar_size=0
class TarSink:
 def __init__(self,sink):self.sink=sink
 def write(self,b):
  global tar_size
  tar_size+=len(b);tar_hash.update(b);return self.sink.write(b)
 def flush(self):return self.sink.flush()
with lzma.LZMAFile(archive,'xb',format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=3) as xf:
 with tarfile.open(fileobj=TarSink(xf),mode='w|',format=tarfile.PAX_FORMAT) as tf:
  info=tarfile.TarInfo('index.json');info.size=len(indexraw);info.mode=0o644;info.mtime=0;tf.addfile(info,io.BytesIO(indexraw))
  for sha,r in sorted(blobs.items()):
   p=Path(r['original']);assert physical(p)==r['physical'];b=p.read_bytes();assert pin(b)=={k:r[k] for k in ('bytes','sha256')}
   info=tarfile.TarInfo('blobs/'+sha);info.size=len(b);info.mode=0o644;info.mtime=0;tf.addfile(info,io.BytesIO(b));assert physical(p)==r['physical']
parts=[]
with archive.open('rb') as f:
 for i in range(100000):
  raw=f.read(45000)
  if not raw:break
  body=base64.b64encode(raw)+b'\n';name='archive/part-%04d.b64'%i;write(U/name,body);parts.append({'path':name,**pin(body),'decoded':pin(raw)})
for r in rows:
 p=Path(r['original']);assert physical(p)==r['physical'];assert pin(p.read_bytes())=={k:r[k] for k in ('bytes','sha256')}
archive_pin=pin(archive.read_bytes())
manifest={'schema':'heptatorch.complex-same-dtype-views.archive.v1','archive':archive_pin,'tar':{'bytes':tar_size,'sha256':tar_hash.hexdigest()},'index':pin(indexraw),'parts':parts,'original_files':len(rows),'original_bytes':index['bytes'],'unique_blobs':len(blobs),'unique_bytes':index['unique_bytes'],'all_original_bytes_mode_and_physical_unchanged':True,'compression':'XZ CRC64, content-addressed tar, no omissions','producer_source':pin(Path(__file__).read_bytes()),'elapsed_seconds':time.monotonic()-started}
write(U/'archive.json',enc(manifest));write(P/'seal-report.json',enc(manifest));print(json.dumps({k:v for k,v in manifest.items() if k!='parts'}))
