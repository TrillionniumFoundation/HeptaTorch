import hashlib,json,os,stat,sys,time,traceback
from pathlib import Path
D=Path(sys.argv[1]);exe=Path(sys.executable)
def ident(p):
 s=p.stat();b=p.read_bytes()
 return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),mode=stat.S_IMODE(s.st_mode),physical=[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns])
def emit(p,x):
 with p.open('x')as f:json.dump(x,f,sort_keys=True,indent=2,allow_nan=False);f.write('\n');f.flush();os.fsync(f.fileno())
r=dict(schema='heptatorch.numeric-f64-reshape-reference.v1',strict_original35_qualification=False,native_executed=False,interpreter_before=ident(exe),cases=[])
try:
 assert sys.flags.isolated and sys.dont_write_bytecode
 assert r['interpreter_before']['sha256']=='56806810ad6a207b93255214d1670999f117a6f1f402f1210f728c1093dc3574'
 import torch
 r['torch']=dict(version=torch.__version__,git_version=torch.version.git_version,import_path=torch.__file__,extension_path=torch._C.__file__,module_before=ident(Path(torch.__file__)),extension_before=ident(Path(torch._C.__file__)))
 def observe(t):
  return dict(dtype=str(t.dtype),shape=list(t.shape),stride=list(t.stride()),storage_offset=t.storage_offset(),requires_grad=t.requires_grad,is_leaf=t.is_leaf,grad_fn=None if t.grad_fn is None else type(t.grad_fn).__name__,data=t.detach().tolist(),grad=None if t.grad is None else t.grad.detach().tolist()) if t.is_leaf else dict(dtype=str(t.dtype),shape=list(t.shape),stride=list(t.stride()),storage_offset=t.storage_offset(),requires_grad=t.requires_grad,is_leaf=t.is_leaf,grad_fn=None if t.grad_fn is None else type(t.grad_fn).__name__,data=t.detach().tolist())
 for name in ['reshape','flatten']:
  row=dict(name=name,input=[[1.,2.,3.],[4.,5.,6.]],seed=[1.,2.,3.,4.,5.,6.])
  try:
   x=torch.tensor(row['input'],dtype=torch.float64,requires_grad=True)
   y=x.reshape(6) if name=='reshape' else x.flatten()
   row.update(x_before=observe(x),y_before=observe(y),view_base_is_x=y._base is x,same_storage=x.untyped_storage().data_ptr()==y.untyped_storage().data_ptr(),input_is_root=x._base is None)
   y.backward(torch.tensor(row['seed'],dtype=torch.float64))
   row.update(x_after=observe(x),y_after=observe(y),expected_input_grad=[[1.,2.,3.],[4.,5.,6.]])
   row['matches_independent_gradient']=row['x_after']['grad']==row['expected_input_grad']
   row['status']='PASS' if row['matches_independent_gradient'] else 'FAIL'
  except BaseException as e:row.update(status='FAIL',exception_type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
  r['cases'].append(row)
 r['torch'].update(module_after=ident(Path(torch.__file__)),extension_after=ident(Path(torch._C.__file__)))
 r['status']='PASS' if len(r['cases'])==2 and all(v['status']=='PASS' for v in r['cases']) else 'FAIL'
except BaseException as e:r.update(status='FAIL',exception_type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
r['interpreter_after']=ident(exe);r['interpreter_unchanged']=r['interpreter_before']==r['interpreter_after']
emit(D/'report.json',r);print(json.dumps(r,sort_keys=True),flush=True)
raise SystemExit(0 if r['status']=='PASS' and r['interpreter_unchanged'] else 1)
