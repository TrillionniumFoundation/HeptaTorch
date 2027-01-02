#!/usr/bin/env python3
"""Shared literal construction and observations, not a numerical join model."""
import hashlib, json, math, os, resource, signal, struct, time
from pathlib import Path
LIMITS=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 with p.open('xb')as f:need(f.write(b)==len(b),'whole create-only output')
 need(p.read_bytes()==b,'whole output readback')
def differences(a,b,path=''):
 if type(a)is not type(b):return[dict(path=path,actual=a,expected=b,reason='type')]
 if isinstance(a,dict):
  out=[]
  if a.keys()!=b.keys():out.append(dict(path=path,actual_keys=sorted(a),expected_keys=sorted(b)))
  for k in sorted(a.keys()&b.keys()):out.extend(differences(a[k],b[k],path+'/'+str(k)))
  return out
 if isinstance(a,list):
  if len(a)!=len(b):return[dict(path=path,actual=a,expected=b,reason='length')]
  return[y for i,(x,z)in enumerate(zip(a,b))for y in differences(x,z,path+'/'+str(i))]
 return[]if a==b else[dict(path=path,actual=a,expected=b)]
def seed_bits(shape):
 return[struct.unpack('<I',struct.pack('<f',(i%7-3)*0.25))[0]for i in range(math.prod(shape))]
def apply_views(x,views):
 for v in views:
  if v[0]=='transpose':x=x.transpose(v[1],v[2])
  elif v[0]=='narrow':x=x.narrow(v[1],v[2],v[3])
  else:raise AssertionError('undeclared view')
 return x
def configure():
 resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));os.nice(max(0,19-os.nice(0)))
 def expired(*args):raise TimeoutError('original complete-cohort120 wall bound')
 signal.signal(signal.SIGALRM,expired);signal.setitimer(signal.ITIMER_REAL,120)
 return(time.monotonic(),time.process_time(),resource.getrusage(resource.RUSAGE_CHILDREN))
def finish_report(r,start):
 signal.setitimer(signal.ITIMER_REAL,0);wall,cpu,child=start;now=resource.getrusage(resource.RUSAGE_CHILDREN)
 r['CPU_seconds']=time.process_time()-cpu;r['wall_seconds']=time.monotonic()-wall;r['reaped_child_CPU_seconds']=now.ru_utime+now.ru_stime-child.ru_utime-child.ru_stime
 r['observed_aggregate_CPU_seconds']=r['CPU_seconds']+r['reaped_child_CPU_seconds'];r['configured_CPU']=list(resource.getrlimit(resource.RLIMIT_CPU));r['configured_AS']=list(resource.getrlimit(resource.RLIMIT_AS));r['nice']=os.nice(0)
 r['observed_original_resource_bounds']=r['observed_aggregate_CPU_seconds']<=90 and r['wall_seconds']<=120 and r['configured_CPU']==[90,90]and r['configured_AS']==[2147483648,2147483648]and r['nice']==19
 if not r['observed_original_resource_bounds']:r['semantic_status_before_resource_check']=r['status'];r['status']='FAIL_OBSERVED_ORIGINAL_RESOURCE_BOUND'
def physical(p):
 s=p.stat();return[str(getattr(s,k))for k in('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')]
def binding(p,want=None):
 before=physical(p);b=p.read_bytes();need(before==physical(p),'stable full input');v=pin(b)
 if want is not None:need(v==want,'whole input pin '+str(p))
 return dict(path=str(p),content=v,physical_decimal_strings=before)
def reference_snapshot(t):
 if t is None:return None
 import torch
 raw=bytes(t.detach().contiguous().reshape(-1).view(torch.uint8).tolist())
 need(t.dtype==torch.float32 and len(raw)==4*t.numel(),'whole F32 snapshot')
 return dict(dtype=0,shape=list(t.shape),strides=list(t.stride()),count=t.numel(),version=t._version,logical_bits=list(struct.unpack('<'+'I'*t.numel(),raw)),requires_grad=t.requires_grad,is_leaf=t.is_leaf,storage_nbytes=t.untyped_storage().nbytes(),storage_offset=t.storage_offset())
def native_snapshot(t):
 if t is None:return None
 m=t.metadata();raw=t.to_bytes();need(m.dtype.value==0 and len(raw)==4*m.numel,'whole native F32 snapshot')
 return dict(dtype=0,shape=list(m.shape),strides=list(m.strides),count=m.numel,version=m.version,logical_bits=list(struct.unpack('<'+'I'*m.numel,raw)),requires_grad=m.requires_grad,is_leaf=m.is_leaf,storage_nbytes=m.storage_bytes,storage_offset=m.storage_offset_bytes//4)
