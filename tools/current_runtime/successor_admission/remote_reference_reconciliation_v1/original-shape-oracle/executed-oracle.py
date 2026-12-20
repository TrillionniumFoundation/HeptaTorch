import hashlib,json,os,stat,struct,sys,time,traceback
from pathlib import Path
R=Path('/home/qq/.cache/heptatorch-h-root-6318307b-v1/functional-shape-api-v1')
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def phy(p):
 s=p.lstat();return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 a=phy(p);assert stat.S_ISREG(a[2])and a[3]==1;b=p.read_bytes();assert phy(p)==a;return b
def put(name,b):
 p=R/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
def snap(paths):return[dict(path=str(p),physical=phy(p),**pin(read(p)))for p in paths]
R.mkdir(parents=True,exist_ok=False)
source=sys.orig_argv[sys.orig_argv.index('-c')+1];put('executed-oracle.py',source.encode())
stdin=sys.stdin.buffer.read();put('request-input.json',stdin);request=json.loads(stdin);put('cases.py',request['cases_source'].encode())
sys.path.insert(0,str(R));import cases
interpreter=Path(sys.executable).resolve();ib=snap([interpreter]);put('interpreter-before.json',enc(ib))
assert ib[0]['sha256']=='56806810ad6a207b93255214d1670999f117a6f1f402f1210f728c1093dc3574'
at=time.monotonic()
import torch
assert torch.__version__=='2.15.0+cpu'and torch.version.git_version=='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e'
paths=[interpreter,Path(torch.__file__).resolve(),Path(torch._C.__file__).resolve(),R/'cases.py',R/'executed-oracle.py',R/'request-input.json']
before=snap(paths);put('inputs-before.json',enc(before))
assert before[1]['sha256']=='7ed81103f3d256de131b886e67be458b3205784e3b4af9c495041282391e19db'
assert before[2]['sha256']=='b09d26e7781dffdf26001f7f89d85fc1e7866c9d241cde7ecc5277e11950d6e0'
formats={'float32':'f','float64':'d','int64':'q','bool':'?'}
def words(t,dtype):
 vals=t.detach().reshape(-1).tolist();return struct.pack('<'+str(len(vals))+formats[dtype],*vals).hex()
def make(dtype,shape,gradient=False):
 return torch.tensor(cases.values(dtype,shape),dtype=getattr(torch,dtype)).reshape(shape).detach().requires_grad_(gradient)
def describe(y,x,root,dtype):
 return dict(shape=list(y.shape),strides=list(y.stride()),dtype=dtype,words=words(y,dtype),
  offset=y.storage_offset(),requires_grad=y.requires_grad,is_leaf=y.is_leaf,
  shares_input=y.untyped_storage()._cdata==x.untyped_storage()._cdata,
  shares_root=y.untyped_storage()._cdata==root.untyped_storage()._cdata)
results=[]
for spec in cases.cases():
 try:
  root=make(spec['dtype'],spec['shape'],spec.get('gradient',False));x=root.transpose(0,1)if spec.get('prepare_transpose')else root
  y=cases.apply(torch,x,spec);row=dict(id=spec['id'],status='PASS',output=describe(y,x,root,spec['dtype']))
  if spec.get('require_identity'):row['same_object']=y is x
  if spec.get('gradient'):
   seed=torch.tensor(cases.seed_values(y.numel()),dtype=getattr(torch,spec['dtype'])).reshape(y.shape)
   y.backward(seed);row['gradient']=dict(shape=list(root.grad.shape),words=words(root.grad,spec['dtype']))
  results.append(row)
 except Exception as e:results.append(dict(id=spec['id'],status='ERROR',exception=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
put('cases-result.json',enc(results));observed=[]
for original in cases.probes():
 spec=dict(original,kwargs=dict(original['kwargs']))
 for key,value in spec['kwargs'].items():
  if value=='RANGE':spec['kwargs'][key]=range(6)if spec['op']=='reshape'else range(2)
 x=object()if spec.get('bad_input')else make('float32',spec['shape'])
 try:
  y=cases.apply(torch,x,spec);observed.append(dict(id=spec['id'],status='RETURNED',output=describe(y,x,x,'float32')))
 except Exception as e:observed.append(dict(id=spec['id'],status='RAISED',exception=type(e).__name__,message=str(e)))
put('probes-result.json',enc(observed));after=snap(paths);put('inputs-after.json',enc(after));assert before==after and ib==snap([interpreter])
report=dict(status='COMPLETE_ACTUAL_TORCH_FUNCTIONAL_SHAPE_OBSERVATIONS',cases=len(results),
 case_errors=sum(r['status']!='PASS'for r in results),torch_version=torch.__version__,torch_git_version=torch.version.git_version,
 cuda=torch.version.cuda,selected_inputs_physically_unchanged=True,complete_installed_distribution_qualified=False,
 elapsed_seconds=time.monotonic()-at,cases_result=pin(read(R/'cases-result.json')),
 probes_result=pin(read(R/'probes-result.json')),interpreter=ib[0],module=before[1],extension_loader=before[2])
put('report.json',enc(report));print(json.dumps(report,sort_keys=True),flush=True)
