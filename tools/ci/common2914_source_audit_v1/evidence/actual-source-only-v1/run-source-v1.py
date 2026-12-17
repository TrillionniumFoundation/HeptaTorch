import hashlib,importlib.util,json,sys,traceback
from pathlib import Path
BASE=Path('/tmp/HeptaTorch-2914-source-audit-v1')
ROOT=BASE/'HeptaTorch'
def pin(p):
 p=Path(p);data=p.read_bytes();return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
def save(p,x):Path(p).write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
manifest=json.loads((BASE/'restoration-manifest.json').read_bytes())
before={p:pin(ROOT/p) for p in manifest['files']}
assert all(before[p]=={k:v for k,v in row.items() if k in ('bytes','sha256')} for p,row in manifest['files'].items())
spec=importlib.util.spec_from_file_location('original_process',ROOT/'tools/current_runtime/combined_matmul2806_v1/leaf/process.py')
process=importlib.util.module_from_spec(spec);spec.loader.exec_module(process)
run=BASE/'actual-source-v1';run.mkdir(exist_ok=False)
phases=[]
try:
 for name,script,args in [
  ('source2908','typed_training2908_v1/compose.py',['--output',str(run/'source2908')]),
  ('source2909','lowrank_half_leaf_strides2909_v1/compose.py',['--parent',str(run/'source2908/aggregate.hepta'),'--output',str(run/'source2909')]),
  ('source2914','lowrank_half_retained_layout2914_v1/compose.py',['--parent',str(run/'source2909/aggregate.hepta'),'--output',str(run/'source2914')])]:
  out=run/(name+'-process');out.mkdir()
  argv=[sys.executable,'-I','-S','-B',str(ROOT/'tools/current_runtime'/script),*args]
  request=dict(argv=argv,cwd=str(ROOT),timeout_seconds=300,source=pin(ROOT/'tools/current_runtime'/script))
  save(out/'request.json',request)
  r=process.execute(argv,out,300,cwd=ROOT,mirror_stderr=False)
  phases.append(dict(name=name,request=request,process=r))
  assert r['started'] is True and r['exit_code']==0 and r['stdout_EOF'] and r['stderr_EOF'] and r['stderr_bytes']==0 and r['forced_cleanup'] is False and not r.get('cleanup_errors') and not r.get('running_descendants_after_cleanup'),name
  print(json.dumps(dict(stage=name,status='PASS_COMPLETE_SOURCE_PROCESS',duration=r.get('elapsed_seconds')),sort_keys=True),flush=True)
 after={p:pin(ROOT/p) for p in manifest['files']}
 assert before==after
 expected=[(2908,9487277,'e7fe1fbab404ddd98d02d3d3e8571612665be896443d4c2f8ec3644438b2ae02'),(2909,9490088,'950051d1ef70821d56a4707aed7b13bfa17e0291189f69321ffb1cdc0063c031'),(2914,9503602,'78fcc927f4f2cd40cf4244fc085511f8648797c6a3386a8459b68bb47b46539e')]
 originals={}
 for count,size,digest in expected:
  d=run/('source'+str(count));p=pin(d/'aggregate.hepta');report=json.loads((d/'source-admission.json').read_bytes())
  assert p==dict(bytes=size,sha256=digest) and report['functions']==count and report['complete_parent_inverse'] is True
  originals[str(count)]=dict(source=p,source_report=pin(d/'source-admission.json'),source_path=str(d/'aggregate.hepta'))
 body=(run/'source2914/aggregate.hepta').read_text()
 result=dict(schema='heptatorch.independent2914.actual-source-reconstruction.v1',status='PASS_ORIGINAL_THREE_COMPOSERS_AND_FULL_SOURCE_INVERSES',git_ref=manifest['git_ref'],inputs=before,all_inputs_unchanged=True,phases=phases,outputs=originals,opcode60028_literal_present='60028' in body,inplace_not_function_present='inplace_not' in body,native_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
 save(run/'report.json',result)
 print(json.dumps(dict(status=result['status'],source2914=originals['2914'],report=pin(run/'report.json')),sort_keys=True),flush=True)
except BaseException as e:
 save(run/'failure.json',dict(status='FAIL_SOURCE_RECONSTRUCTION',error=repr(e),traceback=traceback.format_exc(),phases=phases,native_executed=False,Torch_executed=False))
 raise
