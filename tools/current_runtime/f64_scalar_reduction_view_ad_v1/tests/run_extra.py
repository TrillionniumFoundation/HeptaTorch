"""Independent analytic composition fixtures; no actual Torch observation."""
import argparse,importlib.util,json,math,sys,traceback
from pathlib import Path
W=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('checks',W/'check_tools.py')
R=importlib.util.module_from_spec(spec);spec.loader.exec_module(R)
CASES=[
 dict(name='mean-strided-input-view-release',mode='strided',op='mean',values=[1,2,3,4,5],seed=[9],shape=[1],grad=[3,0,3,0,3],rg=[9]),
 dict(name='sum-strided-input-view-release',mode='strided',op='sum',values=[1,2,3,4,5],seed=[9],shape=[1],grad=[9,0,9,0,9],rg=[9]),
 dict(name='mean-overlap-reduction-view-chain-release',mode='nested',op='mean',values=[1,2,3],seed=[6],shape=[1,1],grad=[2,2,2]),
 dict(name='mean-empty-view-retain',mode='empty',op='mean',values=[],seed=[7],shape=[1],grad=[],rg=[7]),
 dict(name='sum-empty-view-retain',mode='empty',op='sum',values=[],seed=[7],shape=[1],grad=[],rg=[7]),
 dict(name='mean-view-shared-binary-edges',mode='binary',op='mean',values=[1,2,3],seed=[2],shape=[1],grad=[4/3,4/3,4/3],rg=[4],vg=[4]),
]


def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 p.add_argument('--binary',type=Path);p.add_argument('--sha256')
 p.add_argument('--bindings',type=Path);p.add_argument('--output',type=Path,required=True)
 p.add_argument('--freeze',action='store_true');a=p.parse_args()
 if a.freeze:
  with a.output.open('xb') as f:f.write(R.encoded(dict(torch_executed=False,reference='Coordinate Jacobians of sum/mean and gather/scatter views',cases=CASES)))
  return 0
 assert a.binary and a.bindings and a.sha256
 a.output.mkdir(parents=True,exist_ok=False)
 files=[Path(__file__).resolve(),W/'check_tools.py',a.binary]+sorted((a.bindings/'heptatorch').glob('*.py'))
 before={str(f):R.pin(f) for f in files};assert before[str(a.binary)]['sha256']==a.sha256
 sys.path.insert(0,str(a.bindings));import heptatorch as ht
 assert Path(ht.__file__).resolve()==(a.bindings/'heptatorch/__init__.py').resolve()
 (a.output/'matrix.json').write_bytes(R.encoded(CASES));(a.output/'inputs-before.json').write_bytes(R.encoded(before))
 rows=[]
 for case in CASES:
  row=dict(name=case['name'],status='FAIL',checks=[],stage='create');directory=a.output/case['name']
  def check(condition,label):
   row['checks'].append(dict(label=label,passed=bool(condition)));assert condition,label
  def gradient(tensor,expected,label):
   g=tensor.grad;check(g is not None,label+'/present')
   R.equal_values(R.unpacked(g.to_bytes()),expected);check(True,label+'/values')
   check(g.metadata().dtype==ht.float64,label+'/dtype')
  try:
   with ht.TensorSession(a.binary,expected_sha256=a.sha256,trace_directory=directory) as s:
    try:
     x=s.from_bytes(R.packed(case['values']),(len(case['values']),),dtype=ht.float64,requires_grad=True)
     original=x.to_bytes();parent=x
     if case['mode']=='strided':parent=x.as_strided((3,),(2,),0)
     r=getattr(parent,case['op'])()
     if 'rg' in case:r.retain_grad()
     row['stage']='create-view'
     if case['mode']=='nested':
      v=r.as_strided((3,),(0,),0);z=v.mean();y=z.reshape((1,1))
      r.release();v.release();z.release()
     else:
      v=r.unsqueeze(0);y=v
      if case['mode']=='binary':v.retain_grad();y=v+v
     y.retain_grad()
     if case['mode']=='strided':parent.release()
     if case['mode']=='empty':
      value=R.unpacked(r.to_bytes())[0]
      check(math.isnan(value) if case['op']=='mean' else value==0,'empty-forward')
     check(s.audit(),'audit-before-backward')
     seed=s.from_bytes(R.packed(case['seed']),tuple(case['shape']),dtype=ht.float64)
     seed_raw=seed.to_bytes();seed_meta=seed.metadata();row['stage']='backward'
     y.backward(seed,retain_graph=True)
     gradient(x,case['grad'],'input-gradient');gradient(y,case['seed'],'retained-output-original-seed')
     if 'rg' in case:gradient(r,case['rg'],'retained-reduction')
     if 'vg' in case:gradient(v,case['vg'],'shared-view-two-edges')
     check(seed.to_bytes()==seed_raw and seed.metadata()==seed_meta,'seed-not-mutated')
     check(x.to_bytes()==original,'input-not-mutated');check(s.audit(),'audit-after-backward')
     row['stage']='complete';row['status']='PASS'
    except BaseException:
     row['error']=traceback.format_exc()
     try:row['audit_after_failure']=s.audit()
     except BaseException:row['audit_error']=traceback.format_exc()
  except BaseException:row['context_error']=traceback.format_exc()
  try:row['frames']=R.verify_transport(directory,before[str(a.binary)])
  except BaseException:row['transport_error']=traceback.format_exc();row['status']='FAIL'
  rows.append(row)
  with (a.output/'cases.jsonl').open('ab') as f:f.write(json.dumps(row,sort_keys=True).encode()+b'\n')
  print(json.dumps(dict(name=row['name'],status=row['status'])),flush=True)
 after={str(f):R.pin(f) for f in files};assert before==after
 report=dict(status='PASS' if all(r['status']=='PASS' for r in rows) else 'FAIL',passed=sum(r['status']=='PASS' for r in rows),total=len(rows),
             cases=rows,inputs_before=before,inputs_after=after,torch_executed=False,source33_qualified=False,default_qualified=False)
 (a.output/'report.json').write_bytes(R.encoded(report));return 0 if report['status']=='PASS' else 1


if __name__=='__main__':raise SystemExit(main())
