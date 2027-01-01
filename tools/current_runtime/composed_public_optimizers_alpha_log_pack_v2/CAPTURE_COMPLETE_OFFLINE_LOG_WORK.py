#!/usr/bin/env python3
"""Capture complete new source, old failed diagnostics, and every new byte result."""
import argparse,base64,hashlib,io,json,os,resource,signal,stat,time,zipfile
from pathlib import Path
LIMIT=16777216
PART=196608
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def identity(s):return [str(getattr(s,x))for x in('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')]
def read(p,cap):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and 0<=s.st_size<=cap,'regular bounded file')
 fd=os.open(p,os.O_RDONLY|os.O_CLOEXEC|os.O_NOFOLLOW)
 with os.fdopen(fd,'rb')as f:
  need(identity(os.fstat(f.fileno()))==identity(s),'opened same file');b=f.read(s.st_size+1)
  need(len(b)==s.st_size and f.read(1)==b''and identity(os.fstat(f.fileno()))==identity(s),'whole EOF stable')
 need(identity(p.lstat())==identity(s),'final physical match');return b,identity(s)
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'whole exclusive write');f.flush();os.fsync(f.fileno())
 need(read(p,len(b))[0]==b,'complete write readback')
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--source',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 start=time.monotonic();c0=resource.getrusage(resource.RUSAGE_SELF)
 need(resource.getrlimit(resource.RLIMIT_CPU)==(30,30)and resource.getrlimit(resource.RLIMIT_AS)==(268435456,268435456)and os.getpriority(os.PRIO_PROCESS,0)==19,'bounded capture30CPU45wall256MiB')
 signal.signal(signal.SIGALRM,lambda *_:(_ for _ in()).throw(TimeoutError('capture45wall')));signal.alarm(45)
 need(a.source.is_dir()and not a.source.is_symlink()and not a.output.exists(),'isolated completed source and fresh output')
 files=[];census=[];total=0
 for p in sorted(a.source.rglob('*')):
  if '__pycache__'in p.parts:continue
  need(not p.is_symlink(),'no symlink in source census')
  if p.is_dir():continue
  name=p.relative_to(a.source).as_posix();need(all(x not in('','.','..')for x in name.split('/')),'safe member')
  b,s=read(p,LIMIT-total);total+=len(b);files.append((name,b,s));census.append({'path':name,**pin(b),'physical_decimal_strings':s})
 need(total<=LIMIT and len(files)>=116,'full source/control/failed/success/readback population')
 c={'schema':'heptatorch.full65.log-pack.complete-original-census.v2','files':census,'file_count':len(files),'decoded_original_bytes':total,
    'original_physical_versions_are_not_restored_versions':True,'native_or_CI_execution':False}
 cb=enc(c);buffer=io.BytesIO()
 with zipfile.ZipFile(buffer,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=False)as z:
  for name,b,_ in files:z.writestr('originals/'+name,b)
  z.writestr('CENSUS.json',cb)
 archive=buffer.getvalue();need(len(archive)<=LIMIT,'bounded complete capsule')
 with zipfile.ZipFile(io.BytesIO(archive))as z:
  need(len(z.infolist())==len(files)+1 and len(set(z.namelist()))==len(z.namelist()),'whole unique ZIP population')
  for name,b,_ in files:need(z.read('originals/'+name)==b,'whole member CRC/EOF/content')
  need(z.read('CENSUS.json')==cb,'whole inner census')
 for name,b,s in files:need(read(a.source/name,len(b))==(b,s),'all full originals remain fixed')
 a.output.mkdir(parents=True,exist_ok=False);put(a.output/'complete.zip',archive);put(a.output/'CENSUS.json',cb)
 parts=[]
 for sequence,offset in enumerate(range(0,len(archive),PART)):
  b=archive[offset:offset+PART];value={'schema':'heptatorch.exact-complete-capsule-base64-part.v1','sequence':sequence,'offset':offset,**pin(b),'base64':base64.b64encode(b).decode('ascii')}
  raw=enc(value);name='parts/PART_%03d.json'%sequence;put(a.output/name,raw);parts.append({'path':name,**pin(raw),'decoded_offset':offset,'decoded':pin(b)})
 rebuilt=b''.join(base64.b64decode(json.loads((a.output/r['path']).read_bytes())['base64'],validate=True)for r in parts)
 need(rebuilt==archive,'all transport parts rebuild whole ZIP')
 index={'schema':'heptatorch.full65.log-pack.complete-capsule-index.v2','archive':pin(archive),'archive_physical_decimal_strings':read(a.output/'complete.zip',LIMIT)[1],
        'CENSUS':pin(cb),'original_count':len(files),'ZIP_members':len(files)+1,'decoded_original_bytes':total,'parts':parts,
        'whole_CRC_SHA_Git_EOF_verified':True,'new_physical_capture_only':True}
 put(a.output/'INDEX.json',enc(index))
 c1=resource.getrusage(resource.RUSAGE_SELF);cpu=(c1.ru_utime-c0.ru_utime)+(c1.ru_stime-c0.ru_stime);wall=time.monotonic()-start
 need(cpu<=30 and wall<=45,'actual complete capture limits')
 report={'schema':'heptatorch.full65.log-pack.actual-complete-capture.v2','status':'PASS_COMPLETE_CAPTURE_AND_PART_REVERSE','archive':pin(archive),'INDEX':pin((a.output/'INDEX.json').read_bytes()),
         'original_count':len(files),'ZIP_members':len(files)+1,'decoded_original_bytes':total,'parts':len(parts),'CPU_seconds':cpu,'wall_seconds':wall,'native_or_CI_execution':False}
 put(a.output/'REPORT.json',enc(report));signal.alarm(0);print(json.dumps(report,sort_keys=True));return 0
if __name__=='__main__':raise SystemExit(main())
