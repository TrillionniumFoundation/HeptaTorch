import hashlib,importlib.util,json,sys
from pathlib import Path
B=Path('/workspace/scratch/d5c0a953b5f8/typed-inplace-integration-v1')
R=B/'repository'
P=R/'tools/current_runtime/typed_training_half_elementary_v1'
parent=B/'f64elementary-source-v1/aggregate.hepta'
sp=R/'tools/current_runtime/combined_matmul2806_v1/leaf/process.py'
raw=sp.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'
spec=importlib.util.spec_from_file_location('typed_half2975_complete_original_supervisor',sp)
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
phases=[('freeze',P/'freeze_lock.py',['--parent',str(parent),'--repository',str(R)]),
('source',P/'compose.py',['--parent',str(parent),'--repository',str(R),'--output',str(B/'half-elementary-source-v1')])]
results=[]
for name,script,remaining in phases:
 out=B/('half-elementary-'+name+'-process-v1');out.mkdir(exist_ok=False)
 argv=[sys.executable,'-I','-S','-B',str(script),*remaining]
 request=dict(argv=argv,cwd=str(R),timeout_seconds=240,
  supervisor=dict(path=str(sp),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),
  source_only=True,native_executed=False)
 (out/'request.json').write_text(json.dumps(request,sort_keys=True,indent=2)+'\n')
 receipt=m.execute(argv,out,240,cwd=R,mirror_stderr=True)
 print(json.dumps(dict(phase=name,receipt=receipt),sort_keys=True),flush=True)
 results.append(receipt)
 assert receipt['exit_code']==0 and receipt['stdout_EOF'] and receipt['stderr_EOF'] and receipt['stderr_bytes']==0
 assert not receipt['forced_cleanup'] and not receipt['cleanup_errors'] and not receipt['running_descendants_after_cleanup']
print(json.dumps(dict(status='PASS_COMPLETE_ORIGINAL_SOURCE_GATE_AND_FREEZE',phases=len(results),native_executed=False),sort_keys=True))
