#!/usr/bin/env python3
"""Exact I/O and metadata observations; no sum or backward numerical implementation."""
import hashlib,json,os,resource,signal,time
LIMITS=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'whole create-only output');f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,'whole output readback')
def physical(p):
 s=p.lstat();return[str(getattr(s,k))for k in('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')]
def binding(p,want=None):
 need(not p.is_symlink()and p.is_file(),'regular input');before=physical(p);raw=p.read_bytes();need(before==physical(p),'stable complete input');got=pin(raw)
 if want is not None:need(got==want,'complete input identity '+str(p))
 return dict(path=str(p),content=got,physical_decimal_strings=before)
def differences(a,b,path='$'):
 if type(a)is not type(b):return[dict(path=path,reason='type',actual=a,expected=b)]
 if isinstance(a,dict):
  if a.keys()!=b.keys():return[dict(path=path,actual_keys=sorted(a),expected_keys=sorted(b))]
  return[y for k in a for y in differences(a[k],b[k],path+'.'+k)]
 if isinstance(a,list):
  if len(a)!=len(b):return[dict(path=path,actual_length=len(a),expected_length=len(b))]
  return[y for i,(x,z)in enumerate(zip(a,b))for y in differences(x,z,path+'['+str(i)+']')]
 return[]if a==b else[dict(path=path,actual=a,expected=b)]
def configure():
 resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));os.nice(max(0,19-os.nice(0)))
 def expired(*unused):raise TimeoutError('original120 worker wall bound')
 signal.signal(signal.SIGALRM,expired);signal.setitimer(signal.ITIMER_REAL,120)
 return time.monotonic(),time.process_time(),resource.getrusage(resource.RUSAGE_CHILDREN)
def finish(report,start):
 signal.setitimer(signal.ITIMER_REAL,0);wall,cpu,child=start;now=resource.getrusage(resource.RUSAGE_CHILDREN);report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-wall,reaped_native_CPU_seconds=now.ru_utime+now.ru_stime-child.ru_utime-child.ru_stime,configured_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),configured_AS=list(resource.getrlimit(resource.RLIMIT_AS)),nice=os.nice(0));report['aggregate_CPU_seconds']=report['CPU_seconds']+report['reaped_native_CPU_seconds'];report['observed_original_resource_bounds']=report['aggregate_CPU_seconds']<=90 and report['wall_seconds']<=120 and report['configured_CPU']==[90,90]and report['configured_AS']==[2147483648,2147483648]and report['nice']==19
 if not report['observed_original_resource_bounds']:report['semantic_status_before_resource_check']=report['status'];report['status']='FAIL_OBSERVED_ORIGINAL_RESOURCE_BOUND'
def guard(deadline):need(time.monotonic()<deadline,'original worker deadline')
def snapshot(torch,t,native,storage_base=None,retained=None):
 if t is None:return None
 if native:
  m=t.metadata();raw=t.to_bytes();width=m.dtype.itemsize;need(m.dtype.value in(0,4)and len(raw)==width*m.numel,'complete native floating values')
  if storage_base is None:
   need(m.storage_offset_bytes==0 and m.storage_bytes==len(raw),'whole independent compact storage')
   contiguous=True;stride=1
   if m.numel:
    for size,step in zip(reversed(m.shape),reversed(m.strides)):
     if size>1 and step!=stride:contiguous=False
     stride*=max(size,1)
   if contiguous:whole=raw
   else:
    need(retained is not None,'retain lawful whole-storage observation view')
    storage=t.as_strided((m.storage_bytes//width,),(1,),0);retained.append(storage);whole=storage.to_bytes()
  else:
   bm=storage_base.metadata();need(m.storage_id==bm.storage_id and bm.storage_offset_bytes==0 and bm.storage_bytes==bm.numel*width,'bound whole original Storage');whole=storage_base.to_bytes()
  need(len(whole)==m.storage_bytes,'whole native Storage read')
  return dict(dtype=m.dtype.value,rank=len(m.shape),shape=list(m.shape),strides=list(m.strides),count=m.numel,version=m.version,logical_hex=raw.hex(),storage_hex=whole.hex(),requires_grad=m.requires_grad,is_leaf=m.is_leaf,storage_nbytes=m.storage_bytes,storage_offset=m.storage_offset_bytes//width)
 flat=t.detach().contiguous().reshape(-1)
 if flat.numel()==1 and flat.stride(0)==0:
  width=flat.element_size();at=flat.storage_offset()*width;observed_storage=bytes(flat.untyped_storage());need(0<=at and at+width<=len(observed_storage),'whole size-one zero-stride storage window');raw=observed_storage[at:at+width]
 else:raw=bytes(flat.view(torch.uint8).tolist())
 whole=bytes(t.untyped_storage());need(t.dtype in(torch.float32,torch.float64)and len(raw)==t.numel()*t.element_size(),'complete fixed Torch floating values')
 if storage_base is not None:need(t.untyped_storage()._cdata==storage_base.untyped_storage()._cdata,'reference shares original storage')
 return dict(dtype=0 if t.dtype is torch.float32 else 4,rank=t.dim(),shape=list(t.shape),strides=list(t.stride()),count=t.numel(),version=t._version,logical_hex=raw.hex(),storage_hex=whole.hex(),requires_grad=t.requires_grad,is_leaf=t.is_leaf,storage_nbytes=t.untyped_storage().nbytes(),storage_offset=t.storage_offset())
