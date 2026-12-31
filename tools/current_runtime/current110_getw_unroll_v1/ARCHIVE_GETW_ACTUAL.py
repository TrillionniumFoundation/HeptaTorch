"""Losslessly freeze all build and both bounded native diagnostic outputs."""
from pathlib import Path
import base64,gzip,hashlib,io,json,os,stat,tarfile,zlib

BASE=Path('/tmp/heptatorch-getw-fixed8-v1')
OUT=Path('/dev/shm/heptatorch-getw-fixed8-actual-archive-v1')
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def version(s):return [s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode) and s.st_nlink==1,'ordinary unique physical file')
 with p.open('rb') as f:b=f.read();t=os.fstat(f.fileno())
 need(version(s)==version(t)==version(p.lstat()),'stable complete file')
 return b,version(s)
need(not OUT.exists(),'fresh archive output');OUT.mkdir()
records=[];unique={}
for dirname in ['native-build-v1','bounded-atomicity-original-v1','bounded-atomicity-candidate-v1']:
 for p in sorted((BASE/dirname).rglob('*')):
  if not p.is_file():continue
  b,v=read(p);d=pin(b);records.append({'logical':p.relative_to(BASE).as_posix(),'actual_path':str(p),'version':v,**d,'content_member':'contents/'+d['sha256']});unique.setdefault(d['sha256'],p)
manifest={'schema':'heptatorch.getw-fixed8.all-actual-content-archive.v1','files':records,'physical_files':len(records),'physical_bytes':sum(r['bytes'] for r in records),'unique_contents':len(unique),'diagnostic_only':True,'full3043_qualification':None}
mr=enc(manifest);(OUT/'COMPLETE_ACTUAL_FILES.json').write_bytes(mr)
archive=OUT/'COMPLETE_ACTUAL_CONTENTS.tar.gz'
with archive.open('xb') as f:
 with gzip.GzipFile(fileobj=f,mode='wb',mtime=0,compresslevel=6) as gz:
  with tarfile.open(fileobj=gz,mode='w|',format=tarfile.USTAR_FORMAT) as tar:
   for name,data in [('MANIFEST.json',mr)]:
    ti=tarfile.TarInfo(name);ti.size=len(data);ti.mode=0o400;tar.addfile(ti,io.BytesIO(data))
   for sha,p in sorted(unique.items()):
    b,v=read(p);need(pin(b)['sha256']==sha,'whole unique input unchanged');ti=tarfile.TarInfo('contents/'+sha);ti.size=len(b);ti.mode=0o400;tar.addfile(ti,io.BytesIO(b))
packed=archive.read_bytes();d=zlib.decompressobj(16+zlib.MAX_WBITS);whole=d.decompress(packed)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail,'one full gzip extent and CRC')
with tarfile.open(fileobj=io.BytesIO(whole),mode='r:') as tar:
 members=tar.getmembers();need(len(members)==len(unique)+1 and len({m.name for m in members})==len(members),'complete unique member set')
 need(tar.extractfile('MANIFEST.json').read()==mr,'whole original manifest')
 for r in records:
  b=tar.extractfile(r['content_member']).read();need(pin(b)=={k:r[k] for k in ('bytes','sha256')},'every physical file restored from complete bytes')
  now,v=read(Path(r['actual_path']));need(version(Path(r['actual_path']).lstat())==r['version'] and now==b,'entire terminal physical input reread')
parts=[];rows=[]
for i,start in enumerate(range(0,len(packed),480000)):
 b=packed[start:start+480000];name='actual-archive/part-%03d.json'%i;p=OUT/name;p.parent.mkdir(exist_ok=True)
 raw=enc({'schema':'heptatorch.lossless-fixed-binary-part.v1','index':i,'offset':start,'encoding':'base64','raw':pin(b),'data_base64':base64.b64encode(b).decode()});p.write_bytes(raw)
 row={'name':name,**pin(raw),'git_blob_sha':hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()};rows.append(row);parts.append({**row,'offset':start,'raw':pin(b)})
envelope={'schema':'heptatorch.getw-fixed8.actual-archive-gzip-parts.v1','compressed':pin(packed),'decoded_tar':pin(whole),'manifest':pin(mr),'physical_files':len(records),'physical_bytes':sum(r['bytes'] for r in records),'unique_content_files':len(unique),'parts':parts,'complete_gzip_crc_tar_and_all_files_replayed':True,'native_executed_by_this_archiver':False}
for name,raw in [('COMPLETE_ACTUAL_CONTENTS.envelope.json',enc(envelope)),('COMPLETE_ACTUAL_FILES.json',mr)]:
 (OUT/name).write_bytes(raw);rows.append({'name':name,**pin(raw),'git_blob_sha':hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()})
(OUT/'FILES.json').write_bytes(enc(rows));print(json.dumps({'files':len(rows),'physical':len(records),'physical_bytes':sum(r['bytes'] for r in records),'compressed':pin(packed),'decoded_tar':pin(whole),'output':str(OUT)},sort_keys=True))
