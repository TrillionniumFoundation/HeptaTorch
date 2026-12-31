"""Create-only complete output capture immediately after a bounded diagnostic."""
from pathlib import Path
import argparse,gzip,hashlib,io,json,os,resource,signal,stat,tarfile,zlib
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def version(s):return [s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,'complete ordinary unique output')
 with p.open('rb') as f:b=f.read();c=os.fstat(f.fileno())
 need(version(a)==version(c)==version(p.lstat()),'physical output stable');return b,version(a)
q=argparse.ArgumentParser();q.add_argument('label',choices=['build','original','candidate','source','model','model-failures']);a=q.parse_args()
resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(512<<20,512<<20));resource.setrlimit(resource.RLIMIT_CORE,(0,0));os.nice(19)
def alarm(s,f):raise TimeoutError('bounded30second output capture')
signal.signal(signal.SIGALRM,alarm);signal.alarm(30)
root={'build':Path('/dev/shm/heptatorch-view-sync-read-cache-native-recovered-v1'),'source':Path('/dev/shm/heptatorch-view-sync-read-cache-source-v1'),'model':Path('/dev/shm/heptatorch-view-sync-read-cache-model-v4'),'model-failures':Path('/dev/shm/heptatorch-view-sync-model-failures-v1')}.get(a.label,Path('/dev/shm/heptatorch-view-sync-fixed-'+a.label+'-v1'))
out=Path('/dev/shm/heptatorch-view-sync-stage-snapshots-v1');out.mkdir(exist_ok=True)
target=out/(a.label+'.tar.gz');need(not target.exists(),'fresh exact capture')
files=[];contents={}
for p in sorted(root.rglob('*')):
 if not p.is_file():continue
 raw,v=read(p);row={'logical':p.relative_to(root).as_posix(),'actual_path':str(p),'version':v,**pin(raw),'member':'content/'+pin(raw)['sha256']};files.append(row);contents.setdefault(row['sha256'],p)
need(any(r['logical']=='REPORT.json' for r in files),'complete original report present')
manifest=enc({'schema':'heptatorch.view-sync-read-cache.immediate-actual-snapshot.v1','label':a.label,'files':files,'files_count':len(files),'physical_bytes':sum(r['bytes'] for r in files),'native_executed_by_capture':False})
with target.open('xb') as f:
 with gzip.GzipFile(fileobj=f,mode='wb',compresslevel=6,mtime=0) as gz:
  with tarfile.open(fileobj=gz,mode='w|',format=tarfile.USTAR_FORMAT) as t:
   ti=tarfile.TarInfo('MANIFEST.json');ti.size=len(manifest);ti.mode=0o400;t.addfile(ti,io.BytesIO(manifest))
   for sha,p in sorted(contents.items()):
    b,v=read(p);need(pin(b)['sha256']==sha,'whole content remains identical');ti=tarfile.TarInfo('content/'+sha);ti.size=len(b);ti.mode=0o400;t.addfile(ti,io.BytesIO(b))
packed=target.read_bytes();d=zlib.decompressobj(16+zlib.MAX_WBITS);sha=hashlib.sha256();size=0
for i in range(0,len(packed),65536):
 b=d.decompress(packed[i:i+65536]);sha.update(b);size+=len(b)
b=d.flush();sha.update(b);size+=len(b);need(d.eof and not d.unused_data and not d.unconsumed_tail,'whole single gzip stream CRC/EOF')
with tarfile.open(target,'r:gz') as t:
 members=t.getmembers();need(len(members)==len(contents)+1 and len({m.name for m in members})==len(members),'complete closed unique members')
 need(t.extractfile('MANIFEST.json').read()==manifest,'complete manifest equality')
 for r in files:
  b=t.extractfile(r['member']).read();need(pin(b)=={k:r[k] for k in ('bytes','sha256')},'complete restored original bytes');now,v=read(Path(r['actual_path']));need(now==b and v==r['version'],'complete physical final read')
(out/(a.label+'.MANIFEST.json')).write_bytes(manifest)
report={'schema':'heptatorch.view-sync-read-cache.immediate-snapshot-readback.v1','status':'PASS_WHOLE_BYTES_CAPTURE_ONLY','label':a.label,'files_count':len(files),'physical_bytes':sum(r['bytes'] for r in files),'compressed':pin(packed),'decoded_tar':{'bytes':size,'sha256':sha.hexdigest()},'manifest':pin(manifest),'all_original_files_roundtripped':True,'native_qualification':None}
(out/(a.label+'.SNAPSHOT_REPORT.json')).write_bytes(enc(report));signal.alarm(0);print(json.dumps(report,sort_keys=True))
