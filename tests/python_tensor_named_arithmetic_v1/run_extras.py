"""Two frozen exact-integer matmul cases and declared-default API controls."""
import argparse,hashlib,importlib.util,json,math,os,stat,struct,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def ph(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not p.is_symlink()
 return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def snapshot(paths):
 rows=[]
 for p in paths:
  before=ph(p);b=p.read_bytes();assert ph(p)==before;rows.append({'path':str(p),'physical':before,**pin(b)})
 return rows
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
def forbid_torch(event,args):
 if event=='import' and (args[0]=='torch' or args[0].startswith('torch.')):raise RuntimeError('native-only focused verification')
def observe(t):
 m=t.metadata();raw=t.to_bytes()
 return {'shape':list(m.shape),'strides':list(m.strides),'dtype':m.dtype.name,'requires_grad':m.requires_grad,'is_leaf':m.is_leaf,'storage_id':m.storage_id,'storage_offset_bytes':m.storage_offset_bytes,'words':raw.hex(),'values':list(struct.unpack('<'+str(len(raw)//m.dtype.itemsize)+m.dtype.format,raw))}
def terminal(directory,image):
 t=json.loads((directory/'transport.json').read_bytes())
 assert t['exit_code']==0 and t['clean_eof'] and t['process_stopped'] and not t['cleanup_errors'] and t['error'] is None
 assert t['binary_before']==t['binary_after']==image
 return {'exit_code':0,'clean_eof':True,'frames':t['completed_frames']}
def exact(o,shape,values,*,gradient=False):
 assert o['dtype']=='float64' and o['shape']==shape and len(o['values'])==len(values)
 assert all(math.isfinite(v) and v==wanted for v,wanted in zip(o['values'],values))
 if gradient:assert not o['requires_grad'] and o['is_leaf']
def cases(ht,binary,out,image,selection,fixture,expectations,oracle):
 rows=[];terminals=[]
 for index,name in enumerate(selection['matmul_ids']):
  c=next(x for x in fixture['cases'] if x['name']==name);expected=next(x for x in expectations if x['id']==name)
  shape,values,ga,gb=oracle.independent(c['a'],c['b'],c['av'],c['bv'],c['seed'])
  assert expected=={'id':name,'shape':shape,'values':values,'input_gradient':ga,'other_gradient':gb,'output_gradient':c['seed']}
  directory=out/'matmul'/name;row={'id':name,'status':'PASS','reference':'unchanged exact-integer coordinate/Jacobian helpers'}
  with ht.TensorSession(binary,expected_sha256=image['sha256'],trace_directory=directory) as session:
   try:
    def literal(shape,values,requires):return session.from_bytes(struct.pack('<'+str(len(values))+'d',*values),shape,dtype=ht.float64,requires_grad=bool(requires))
    a=literal(c['a'],c['av'],c['ra']);b=literal(c['b'],c['bv'],c['rb']);before_a=observe(a);before_b=observe(b)
    y=a.matmul(b) if index==0 else a.matmul(other=b);o=observe(y);row['output']=o
    exact(o,shape,values);assert o['requires_grad'] and not o['is_leaf'];y.retain_grad()
    if c['implicit']:y.backward()
    else:
     seed=literal(shape,c['seed'],False);seed_before=observe(seed);y.backward(seed);assert observe(seed)==seed_before
    for label,tensor,eshape,expected_values in [('input_gradient',a,c['a'],ga),('other_gradient',b,c['b'],gb),('output_gradient',y,shape,c['seed'])]:
     grad=tensor.grad;assert grad is not None;g=observe(grad);row[label]=g;exact(g,eshape,expected_values,gradient=True)
    assert observe(a)==before_a and observe(b)==before_b;row['inputs_and_seed_unchanged']=True
   except Exception as error:row.update(status='FAIL',exception=type(error).__name__,message=str(error),traceback=traceback.format_exc())
   try:assert session.audit();row['audit']=True
   except Exception as error:row.update(status='FAIL',audit=False,audit_exception=str(error))
  terminals.append({'id':name,**terminal(directory,image)});save(directory/'observation.json',enc(row));rows.append(row)
 controls=[];directory=out/'controls'
 with ht.TensorSession(binary,expected_sha256=image['sha256'],trace_directory=directory) as session:
  a=session.tensor([1.,2.]);before=observe(a);probes=[]
  for name in ['add','sub','mul','div','matmul']:
   method=getattr(a,name)
   probes.extend([(name+'_missing',lambda m=method:m()),(name+'_extra_positional',lambda m=method:m(a,a)),(name+'_list',lambda m=method:m([1,2])),(name+'_bad_self',lambda n=name:getattr(ht.Tensor,n)(object(),a)),(name+'_out',lambda m=method:m(a,out=None)),(name+'_dtype',lambda m=method:m(a,dtype=ht.float64))])
  probes.extend([('add_alpha',lambda:a.add(a,alpha=1)),('sub_alpha',lambda:a.sub(a,alpha=1)),('div_rounding_none',lambda:a.div(a,rounding_mode=None)),('div_rounding_trunc',lambda:a.div(a,rounding_mode='trunc')),('div_rounding_floor',lambda:a.div(a,rounding_mode='floor')),('matmul_scalar',lambda:a.matmul(2))])
  assert len(probes)==36
  for name,call in probes:
   frames=session.native._attempted;row={'id':name,'status':'FAIL','frames_before':frames}
   try:call();row['message']='call unexpectedly returned'
   except Exception as error:row.update(exception=type(error).__name__,message=str(error),status='PASS' if type(error) is TypeError else 'FAIL')
   row['frames_after']=session.native._attempted;row['no_native_frame']=row['frames_after']==frames
   if not row['no_native_frame']:row['status']='FAIL'
   controls.append(row)
  assert observe(a)==before and session.audit()
 terminals.append({'id':'parameter-controls',**terminal(directory,image)})
 save(out/'matmul-result.json',enc(rows));save(out/'controls-result.json',enc(controls))
 return rows,controls,terminals
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for name in ['bindings','binary','output']:ap.add_argument('--'+name,type=Path,required=True)
 a=ap.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 sys.addaudithook(forbid_torch);out=a.output.resolve();out.mkdir(parents=True,exist_ok=False);binary=a.binary.resolve();bindings=a.bindings.resolve()
 profile=json.loads((HERE/'profile.json').read_bytes());image=profile['image'];assert pin(binary.read_bytes())==image
 paths=[Path(__file__).resolve(),HERE/'profile.json',HERE/'matmul_oracle.py',HERE/'inputs/selection.json',HERE/'inputs/matmul48-cases.json',HERE/'inputs/matmul-selected-expectations.json',binary,*sorted((bindings/'heptatorch').glob('*.py'))]
 before=snapshot(paths);save(out/'inputs-before.json',enc(before))
 for p in (bindings/'heptatorch').glob('*.py'):assert pin(p.read_bytes())==profile['bindings'][p.name]
 assert len(list((bindings/'heptatorch').glob('*.py')))==11
 for p in paths:
  if p!=binary:save(out/'executed-source'/('bindings' if p.parent==bindings/'heptatorch' else 'inputs')/p.name,p.read_bytes())
 sys.path.insert(0,str(bindings));import heptatorch as ht
 assert Path(ht.__file__).resolve()==bindings/'heptatorch/__init__.py'
 spec=importlib.util.spec_from_file_location('fixed_matmul_coordinate_oracle',HERE/'matmul_oracle.py');oracle=importlib.util.module_from_spec(spec);spec.loader.exec_module(oracle)
 selection=json.loads((HERE/'inputs/selection.json').read_bytes());fixture=json.loads((HERE/'inputs/matmul48-cases.json').read_bytes());expectations=json.loads((HERE/'inputs/matmul-selected-expectations.json').read_bytes())
 rows,controls,terminals=cases(ht,binary,out,image,selection,fixture,expectations,oracle)
 after=snapshot(paths);save(out/'inputs-after.json',enc(after));assert before==after
 failures=[x['id'] for x in rows+controls if x['status']!='PASS']
 report={'status':'FAIL' if failures else 'PASS','matmul_cases':len(rows),'passed_matmul':sum(x['status']=='PASS' for x in rows),'parameter_controls':len(controls),'passed_controls':sum(x['status']=='PASS' for x in controls),'failures':failures,'sessions':len(terminals),'frames':sum(x['frames'] for x in terminals),'terminals':terminals,'image':image,'all_inputs_physically_unchanged':True,'Torch_executed':False,'matmul_reference':'existing exact integer coordinate/Jacobian oracle; no new Torch observation','source33_qualified':False,'default_promoted':False}
 save(out/'report.json',enc(report));print(json.dumps({k:v for k,v in report.items() if k!='terminals'},sort_keys=True));return int(bool(failures))
if __name__=='__main__':raise SystemExit(main())
