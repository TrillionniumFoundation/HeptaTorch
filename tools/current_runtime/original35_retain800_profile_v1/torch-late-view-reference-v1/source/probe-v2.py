import hashlib,importlib.metadata,json,os,pathlib,sys,traceback,warnings
def pin(path):
 p=pathlib.Path(path);raw=p.read_bytes();s=p.stat()
 return dict(path=str(p),resolved_path=str(p.resolve()),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),mode=s.st_mode,device=s.st_dev,inode=s.st_ino,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
out=pathlib.Path(sys.argv[1])
report=dict(schema='heptatorch-new-independent-torch-direct-root-late-view-reference-v2',argv=sys.argv,python=dict(executable=sys.executable,version=sys.version,pin=pin(sys.executable)),sys_path=sys.path[:],expected_semantics_supplied=False,installed_packages_changed=False,cases=[])
try:
 import torch
 torch.set_num_threads(1)
 dist=importlib.metadata.distribution('torch')
 direct=[]
 for f in dist.files or []:
  if f.name in ('direct_url.json','METADATA','WHEEL'):
   p=pathlib.Path(dist.locate_file(f));direct.append(dict(pin=pin(p),text=p.read_text()))
 report['torch']=dict(version=torch.__version__,git_version=torch.version.git_version,debug=torch.version.debug,cuda=torch.version.cuda,module=pin(torch.__file__),native_extension=pin(torch._C.__file__),distribution_metadata=direct,num_threads=torch.get_num_threads())
 def state(t):
  return dict(requires_grad=t.requires_grad,is_leaf=t.is_leaf,grad_fn=None if t.grad_fn is None else type(t.grad_fn).__name__,version=t._version,shape=list(t.shape),stride=list(t.stride()),storage_offset=t.storage_offset(),values=t.detach().tolist(),base=None if t._base is None else dict(requires_grad=t._base.requires_grad,is_leaf=t._base.is_leaf,grad_fn=None if t._base.grad_fn is None else type(t._base.grad_fn).__name__,version=t._base._version,shape=list(t._base.shape)))
 def grad(t):
  return None if t.grad is None else t.grad.detach().tolist()
 def case(geometry,mutate,kind,base_values):
  row=dict(geometry=geometry,mutate_before_enable=mutate,kind=kind,base_construction='direct_2D_tensor',base_values=base_values,steps=[],error=None,warnings=[])
  with warnings.catch_warnings(record=True) as ws:
   warnings.simplefilter('always')
   stage='base_create'
   try:
    x=torch.tensor(base_values,dtype=torch.float64)
    row['steps'].append(dict(stage=stage,x=state(x),x_grad=grad(x)))
    stage='view_create'
    if geometry=='as_strided_slice':v=x.as_strided((2,),(2,),1)
    elif geometry=='transpose':v=x.transpose(0,1)
    elif geometry=='as_strided_transpose_layout':v=x.as_strided((3,2),(1,3),0)
    else:raise ValueError(geometry)
    row['steps'].append(dict(stage=stage,x=state(x),v=state(v),x_grad=grad(x),v_grad=grad(v)))
    if mutate:
     stage='fill_before_enable';x.fill_(8)
     row['steps'].append(dict(stage=stage,x=state(x),v=state(v),x_grad=grad(x),v_grad=grad(v)))
    stage='base_requires_grad_enable';x.requires_grad_(True)
    row['steps'].append(dict(stage=stage,x=state(x),v=state(v),x_grad=grad(x),v_grad=grad(v)))
    if kind=='weighted_retain_two_backward':
     stage='view_retain_grad';v.retain_grad()
     row['steps'].append(dict(stage=stage,x=state(x),v=state(v),retains_grad=v.retains_grad,x_grad=grad(x),v_grad=grad(v)))
    stage='multiply';y=v*v
    row['steps'].append(dict(stage=stage,x=state(x),v=state(v),y=state(y)))
    if kind=='sum_backward':
     stage='sum';z=y.sum();row['steps'].append(dict(stage=stage,z=state(z)))
     stage='backward';z.backward()
     row['steps'].append(dict(stage=stage,x=state(x),v=state(v),x_grad=grad(x),v_grad=grad(v)))
    else:
     seed=torch.arange(1,y.numel()+1,dtype=torch.float64).reshape(y.shape);row['seed']=seed.tolist()
     count=2 if kind=='weighted_retain_two_backward' else 1
     for i in range(count):
      stage='backward_'+str(i+1);y.backward(seed,retain_graph=kind=='weighted_retain_two_backward')
      row['steps'].append(dict(stage=stage,x=state(x),v=state(v),x_grad=grad(x),v_grad=grad(v)))
    row['outcome']='completed'
   except Exception as e:
    row['outcome']='raised';row['error']=dict(stage=stage,type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
   row['final_observed_state']=dict(x=state(x),v=state(v),x_grad=grad(x),v_grad=grad(v))
   row['warnings']=[dict(category=w.category.__name__,message=str(w.message),filename=w.filename,lineno=w.lineno) for w in ws]
  return row
 for base_values in ([[1.,2.,3.],[4.,5.,6.]],[[2.,3.,4.],[5.,6.,7.]]):
  for mutate in (False,True):report['cases'].append(case('as_strided_slice',mutate,'sum_backward',base_values))
  for geometry in ('as_strided_slice','transpose','as_strided_transpose_layout'):
   for mutate in (False,True):
    for kind in ('weighted_backward','weighted_retain_two_backward'):report['cases'].append(case(geometry,mutate,kind,base_values))
 report['import_outcome']='available'
except Exception as e:
 report['import_outcome']='unavailable';report['import_error']=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
raw=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode();out.write_bytes(raw)
print(json.dumps(dict(report=dict(path=str(out),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),import_outcome=report['import_outcome'],cases=len(report['cases']),completed=sum(c['outcome']=='completed' for c in report['cases']),raised=sum(c['outcome']=='raised' for c in report['cases'])),sort_keys=True))
