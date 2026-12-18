#!/usr/bin/env python3
"""Preserve one completed failed ordinary production build without executing its products."""
import base64, hashlib, io, json, lzma, os, stat, sys, tarfile
from pathlib import Path
ROOT=Path('/tmp/HeptaTorch-combined-core3670-native-H-v1')
OUT=Path('/tmp/HeptaTorch-combined-core3670-failed-build-archive-H-v1')
SOURCE={'bytes':11813908,'sha256':'a0e5eda426372c0b7b76e8edb5c7809ee26ddd6f321c9a56cbae4b9b2a259db5'}
REPORT={'bytes':42716,'sha256':'709f747582f285bc0ff0ef49edf07515edf119cc132e42a5a6dd308445062580'}
def need(ok,msg):
 if not ok: raise ValueError(msg)
def pin(b): return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def read(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,'ordinary single-link file')
 b=p.read_bytes();z=p.lstat()
 need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable whole file')
 return b,stat.S_IMODE(a.st_mode)
def js(v):return (json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b)
def filepin(p):
 h=hashlib.sha256();n=0
 with p.open('rb') as f:
  while True:
   b=f.read(1048576)
   if not b:break
   n+=len(b);h.update(b)
 return {'bytes':n,'sha256':h.hexdigest()}
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated complete archive')
os.umask(0o022);OUT.mkdir(parents=True,exist_ok=False)
need(pin(read(ROOT/'native-sampled-v1/build/source/aggregate.hepta')[0])==SOURCE,'exact completed source')
raw=read(ROOT/'native-sampled-v1/build/native-first/build.json')[0];need(pin(raw)==REPORT,'exact failed native report')
j=json.loads(raw);need(j['status']=='FAIL' and j['error']=='native tool refused: link' and len(j['processes'])==33,'retained failure')
need(all(p['started'] and p['exit_code']==0 and p['stderr_bytes']==0 and p['stdout_EOF'] and p['stderr_EOF'] for p in j['processes'][:-1]),'all32 compiler results')
last=j['processes'][-1]
need(last['name']=='link' and last['exit_code']==2 and last['input_bytes']==16858764 and last['stdout_bytes']==0 and last['stderr_bytes']==0 and last['stdout_EOF'] and last['stderr_EOF'],'exact failed link result')
paths=sorted(ROOT.rglob('*'));need(all(not p.is_symlink() for p in paths),'all ordinary archive paths')
files=[p for p in paths if p.is_file()]
rows=[];identities={}
for p in files:
 b,mode=read(p);rel=p.relative_to(ROOT).as_posix()
 rows.append({'path':str(p),'member':'original/'+rel,'mode':mode,**pin(b)})
 identities[str(p)]={'mode':mode,**pin(b)}
index={'schema':'heptatorch.combined-core3670.failed-build-complete-archive.v1','source':SOURCE,'job_id':'1a28ad92643-774e-64de','request_digest':'3633044c828ef9d546e834ac74dec8e03d32a124fc4bae7feb2b669e26a1a742','status':'FAIL_RETAINED','files':rows,'file_count':len(rows),'original_bytes':sum(r['bytes'] for r in rows),'runtime_executed':False,'torch_executed':False,'numerical_qualification_granted':False}
indexraw=js(index);save(OUT/'archive-index.json',indexraw)
tarpath=OUT/'complete-failed-build.tar'
with tarfile.open(tarpath,'w',format=tarfile.PAX_FORMAT) as tf:
 for row in rows:
  b,mode=read(Path(row['path']));need({'mode':mode,**pin(b)}==identities[row['path']],'unchanged complete file at archive')
  info=tarfile.TarInfo(row['member']);info.size=len(b);info.mode=mode;info.mtime=0;info.uid=0;info.gid=0;info.uname='';info.gname='';tf.addfile(info,io.BytesIO(b))
 info=tarfile.TarInfo('archive-index.json');info.size=len(indexraw);info.mode=0o644;info.mtime=0;tf.addfile(info,io.BytesIO(indexraw))
tarid=filepin(tarpath);xzpath=OUT/'complete-failed-build.tar.xz'
with tarpath.open('rb') as src,lzma.open(xzpath,'xb',format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=6) as dst:
 while True:
  b=src.read(1048576)
  if not b:break
  dst.write(b)
xzid=filepin(xzpath);parts=[]
with xzpath.open('rb') as f:
 k=0
 while True:
  b=f.read(49152)
  if not b:break
  encoded=base64.b64encode(b)+b'\n';name='parts/part-%04d.base64'%k
  save(OUT/name,encoded);parts.append({'path':name,'offset':k*49152,'decoded':pin(b),'encoded':pin(encoded)});k+=1
need(sorted(str(p) for p in ROOT.rglob('*') if p.is_file())==sorted(identities),'whole population unchanged')
for name,want in identities.items():
 b,mode=read(Path(name));need({'mode':mode,**pin(b)}==want,'all complete archive inputs reread')
transport={'schema':'heptatorch.combined-core3670.failed-build-transport.v1','status':'PASS_COMPLETE_FAILED_BUILD_ARCHIVE_ONLY','original_failure_status_retained':'FAIL','source':SOURCE,'job_id':index['job_id'],'file_count':len(rows),'original_bytes':index['original_bytes'],'index':pin(indexraw),'tar':tarid,'xz':xzid,'parts':parts,'complete_inputs_unchanged':True,'runtime_executed':False,'torch_executed':False,'compiler_or_linker_executed':False,'numerical_qualification_granted':False}
save(OUT/'transport.json',js(transport))
print(json.dumps({k:transport[k] for k in ('status','file_count','original_bytes','index','tar','xz','numerical_qualification_granted')},sort_keys=True))
