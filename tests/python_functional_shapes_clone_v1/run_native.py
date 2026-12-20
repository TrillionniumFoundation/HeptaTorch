"""Execute the fixed shape-function matrix through real owned HIA processes."""
import argparse,hashlib,json,math,os,stat,struct,sys,time,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import cases
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def phy(p):
 s=p.lstat();return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 a=phy(p);assert stat.S_ISREG(a[2])and a[3]==1;b=p.read_bytes();assert a==phy(p);return b
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
def snap(paths):return[dict(path=str(p),physical=phy(p),mode=stat.S_IMODE(p.lstat().st_mode),**pin(read(p)))for p in paths]
def no_torch(event,args):
 if event=='import'and(args[0]=='torch'or args[0].startswith('torch.')):raise RuntimeError('native runner forbids Torch')
def main():
 a=argparse.ArgumentParser();a.add_argument('--binary',type=Path,required=True);a.add_argument('--bindings',type=Path,required=True);a.add_argument('--output',type=Path,required=True)
 p=a.parse_args();out=p.output.resolve();out.mkdir(parents=True,exist_ok=False);binary=p.binary.resolve();bindings=p.bindings.resolve();at=time.monotonic()
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 sys.addaudithook(no_torch);inputs=[binary,ROOT/'cases.py',Path(__file__).resolve(),*sorted((bindings/'heptatorch').glob('*.py'))]
 before=snap(inputs);save(out/'inputs-before.json',enc(before))
 for f in inputs[1:]:save(out/'executed-source'/('bindings/'+f.name if f.parent==bindings/'heptatorch'else f.name),read(f))
 image=pin(read(binary));assert image==dict(bytes=13815808,sha256='b8c3ff762d47bb62ea0c4240f0bb5de10b9e1bae6aff9acbbf2fd3b1ad5b6933')
 sys.path.insert(0,str(bindings));import heptatorch as ht
 assert Path(ht.__file__).resolve()==bindings/'heptatorch/__init__.py'
 exported={name:callable(getattr(ht,name,None))and name in ht.__all__ for name in cases.FUNCTIONS}
 save(out/'public-exports.json',enc(exported))
 if not all(exported.values()):
  save(out/'report.json',enc(dict(status='MISSING_PUBLIC_FUNCTIONS',exported=exported,native_executed=False)));return 2
 formats={'float32':'f','float64':'d','int64':'q','bool':'?'}
 def literal(session,dtype,shape,gradient=False):
  values=cases.values(dtype,shape);raw=struct.pack('<'+str(len(values))+formats[dtype],*values)
  return session.from_bytes(raw,shape,dtype=getattr(ht,dtype),requires_grad=gradient)
 def describe(y,x,root,dtype):
  m=y.metadata();xm=x.metadata();rm=root.metadata()
  return dict(shape=list(m.shape),strides=list(m.strides),dtype=m.dtype.name,words=y.to_bytes().hex(),
   offset=m.storage_offset_bytes//m.dtype.itemsize,requires_grad=m.requires_grad,is_leaf=m.is_leaf,
   shares_input=m.storage_id==xm.storage_id,shares_root=m.storage_id==rm.storage_id)
 rows=[];terminals=[]
 for spec in cases.cases():
  case_dir=out/'cases'/spec['id']
  with ht.TensorSession(binary,expected_sha256=image['sha256'],trace_directory=case_dir)as session:
   try:
    root=literal(session,spec['dtype'],spec['shape'],spec.get('gradient',False))
    x=root.transpose(0,1)if spec.get('prepare_transpose')else root
    y=cases.apply(ht,x,spec);row=dict(id=spec['id'],status='PASS',output=describe(y,x,root,spec['dtype']))
    if spec.get('require_identity'):row['same_object']=y is x
    if spec.get('gradient'):
     seed=cases.seed_values(y.numel());raw=struct.pack('<'+str(len(seed))+formats[spec['dtype']],*seed)
     y.backward(session.from_bytes(raw,y.shape,dtype=getattr(ht,spec['dtype'])))
     gradient=root.grad;assert gradient is not None;row['gradient']=dict(shape=list(gradient.shape),words=gradient.to_bytes().hex())
    assert session.audit()
   except Exception as error:
    row=dict(id=spec['id'],status='ERROR',exception=type(error).__name__,message=str(error),traceback=traceback.format_exc())
  terminal=json.loads(read(case_dir/'transport.json'))
  assert terminal['exit_code']==0 and terminal['clean_eof']and terminal['process_stopped']and not terminal['cleanup_errors']
  assert terminal['binary_before']==terminal['binary_after']==image
  rows.append(row);terminals.append(dict(id=spec['id'],frames=terminal['completed_frames'],exit_code=0,clean_eof=True));save(case_dir/'observation.json',enc(row))
 save(out/'cases-result.json',enc(rows))
 probes=[]
 for original in cases.probes():
  spec=dict(original,kwargs=dict(original['kwargs']))
  for key,value in spec['kwargs'].items():
   if value=='RANGE':spec['kwargs'][key]=range(6)if spec['op']=='reshape'else range(2)
  case_dir=out/'probes'/spec['id']
  with ht.TensorSession(binary,expected_sha256=image['sha256'],trace_directory=case_dir)as session:
   x=object()if spec.get('bad_input')else literal(session,'float32',spec['shape'])
   try:
    y=cases.apply(ht,x,spec);row=dict(id=spec['id'],status='RETURNED',output=describe(y,x,x,'float32'))
   except Exception as error:row=dict(id=spec['id'],status='RAISED',exception=type(error).__name__,message=str(error))
   assert session.audit()
  terminal=json.loads(read(case_dir/'transport.json'));assert terminal['exit_code']==0 and terminal['clean_eof']and terminal['process_stopped']and not terminal['cleanup_errors']
  assert terminal['binary_before']==terminal['binary_after']==image
  probes.append(row);terminals.append(dict(id=spec['id'],frames=terminal['completed_frames'],exit_code=0,clean_eof=True));save(case_dir/'observation.json',enc(row))
 save(out/'probes-result.json',enc(probes));after=snap(inputs);save(out/'inputs-after.json',enc(after));assert before==after
 report=dict(status='COMPLETE_ACTUAL_NATIVE_FUNCTIONAL_SHAPE_OBSERVATIONS',cases=len(rows),
  case_errors=sum(r['status']!='PASS'for r in rows),probes=len(probes),sessions=len(terminals),frames=sum(t['frames']for t in terminals),
  terminals=terminals,native=image,all_inputs_physically_unchanged=True,torch_imported=False,
  source33_admitted=False,original35_qualified=False,default_promoted=False,elapsed_seconds=time.monotonic()-at)
 save(out/'report.json',enc(report));print(json.dumps({k:v for k,v in report.items()if k!='terminals'},sort_keys=True),flush=True)
 return int(report['case_errors']>0)
if __name__=='__main__':raise SystemExit(main())
