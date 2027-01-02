#!/usr/bin/env python3
"""Restore exactly the frozen sixteen client files; no import or native execution."""
import hashlib,json,os,pathlib,resource,signal,time
B=pathlib.Path('/workspace/library-files/heptatorch-execution-cp175')
D=B/'owner/optimizer-scheduler-v1/polynomial-lr-v1/client-restored-v2'
P=B/'root-240d-recovery-v3/installed/client/heptatorch'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def read(p,w):
 a=p.stat();b=p.read_bytes();assert p.stat()==a and pin(b)==w
 return b,dict(path=str(p),content=pin(b),physical=[str(getattr(a,k))for k in ['st_dev','st_ino','st_mode','st_uid','st_gid','st_nlink','st_size','st_mtime_ns','st_ctime_ns']])
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);s,c=time.monotonic(),time.process_time()
 mr=(D/'frozen/MANIFEST.json').read_bytes();assert pin(mr)==dict(bytes=3088,sha256='ca4f34b64ae041840ff3544a408d25eb12bc57082e97671e3e62051ec469db2b',git_blob_sha='e84818087b8b69a88e7288a6d5f1d5c921c12113')
 m=json.loads(mr);assert len(m)==16 and 'optim/lr_scheduler.py'in m
 out=D/'client/heptatorch';assert not out.exists();out.mkdir(parents=True)
 rows=[];sources=[]
 for n,w in sorted(m.items()):
  assert not pathlib.PurePosixPath(n).is_absolute()and'..'not in pathlib.PurePosixPath(n).parts
  source=D/'frozen/lr_scheduler.py'if n=='optim/lr_scheduler.py'else P/n
  b,row=read(source,w);sources.append(row);t=out/n;t.parent.mkdir(parents=True,exist_ok=True)
  with t.open('xb')as f:assert f.write(b)==len(b)
  got,target=read(t,w);assert got==b;rows.append(dict(name=n,source=row,target=target))
 assert {p.relative_to(out).as_posix()for p in out.rglob('*')if p.is_file()}==set(m)
 for row in sources:assert read(pathlib.Path(row['path']),row['content'])[1]==row
 with(D/'MANIFEST.json').open('xb')as f:f.write(mr)
 assert(D/'MANIFEST.json').read_bytes()==mr
 r=dict(schema='heptatorch.polynomiallr.frozen-client16-restoration.v2',status='PASS_COMPLETE_FROZEN_CLIENT16_NEW_PHYSICAL_IDENTITY',rows=rows,manifest=pin(mr),all_inputs_after_equal=True,client_files=16,native_VM_Torch_executed=False,CPU_seconds=time.process_time()-c,wall_seconds=time.monotonic()-s,limits=dict(CPU=10,wall=15,AS=268435456))
 assert r['CPU_seconds']<=10 and r['wall_seconds']<=15
 with(D/'REPORT.json').open('xb')as f:f.write(enc(r))
 print(json.dumps({k:r[k]for k in ['status','client_files','CPU_seconds','wall_seconds','manifest']}),flush=True)
if __name__=='__main__':main()
