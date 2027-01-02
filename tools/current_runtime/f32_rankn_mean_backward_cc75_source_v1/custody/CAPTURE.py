import base64,hashlib,json,os,resource,signal,stat,sys,time,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
t0=time.monotonic();c0=time.process_time()
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def ver(s):return (s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns)
def read(p):
 p=Path(p);need(all(not q.is_symlink() for q in (p,*p.parents)),'no symlink')
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode) and a.st_size<=8388608,'bounded regular file')
  with os.fdopen(os.dup(fd),'rb') as f:b=f.read(8388609)
  need(ver(a)==ver(os.fstat(fd))==ver(p.lstat()),'stable complete read')
  return b
 finally:os.close(fd)
def write(p,b):
 with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,'whole output readback')
qraw=sys.stdin.buffer.read(65537);need(len(qraw)<=65536 and hashlib.sha256(qraw).hexdigest()=='b336c1e27217550a09c2d1a42fd11921b9fffcda07cf0a519c9222974641370d','exact bounded request');q=json.loads(qraw)
out=Path(q['output']);need(not out.exists(),'fresh output');out.mkdir(parents=True)
files=[];total=0
for f in q['files']:
 b=read(f['path']);need(pin(b)==f['pin'],'original complete pin '+f['name']);total+=len(b);need(total<=16777216,'complete decoded cap')
 c=zlib.compress(b,9);d=zlib.decompressobj();back=d.decompress(c);back+=d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail and back==b,'complete zlib inverse')
 files.append({'path':f['name'],'source_path':f['path'],'raw':pin(b),'compressed':pin(c),'data_base64':base64.b64encode(c).decode()})
carrier=(json.dumps({'schema':'heptatorch.tracked-mean.complete-source-originals-carrier.v1','original_count':len(files),'decoded_bytes':total,'files':files,'source_only':True},sort_keys=True,indent=2)+'\n').encode();need(len(carrier)<=8388608,'carrier cap');write(out/'CARRIER.json',carrier)
report={'schema':'heptatorch.tracked-mean.source-custody-result.v1','status':'PASS_COMPLETE_ORIGINAL_BYTES_AND_ZLIB_INVERSE','request':pin(qraw),'original_count':len(files),'decoded_bytes':total,'carrier':pin(carrier),'files':[{k:v for k,v in f.items() if k!='data_base64'} for f in files],'CPU_seconds':time.process_time()-c0,'wall_seconds':time.monotonic()-t0,'native_VM_Torch_executed':False}
rr=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode();write(out/'REPORT.json',rr);print(json.dumps({'status':report['status'],'carrier':report['carrier'],'original_count':len(files),'decoded_bytes':total,'CPU_seconds':report['CPU_seconds'],'wall_seconds':report['wall_seconds']},sort_keys=True))
