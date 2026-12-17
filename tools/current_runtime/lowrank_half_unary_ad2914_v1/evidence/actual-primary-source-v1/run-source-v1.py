import hashlib,importlib.util,json,sys
from pathlib import Path
B=Path('/workspace/scratch/d5c0a953b5f8/half-unary2914-v1')
R=Path('/tmp/HeptaTorch-2914-source-audit-v1/HeptaTorch')
sp=R/'tools/current_runtime/combined_matmul2806_v1/leaf/process.py'
raw=sp.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'
spec=importlib.util.spec_from_file_location('halfgraph_original_source_supervisor',sp)
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
out=B/'source-v1-process';out.mkdir(exist_ok=False)
script=B/'HeptaTorch/tools/current_runtime/lowrank_half_unary_ad2914_v1/compose.py'
argv=[sys.executable,'-I','-S','-B',str(script),'--parent','/workspace/scratch/d5c0a953b5f8/runtime-2914-source-audit-v1/parents/aggregate2914.hepta','--repository',str(R),'--output',str(B/'source-v1')]
request=dict(argv=argv,cwd=str(R),timeout_seconds=240,supervisor=dict(path=str(sp),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),source_only=True,native_executed=False)
(out/'request.json').write_text(json.dumps(request,sort_keys=True,indent=2)+'\n')
receipt=m.execute(argv,out,240,cwd=R,mirror_stderr=True)
print(json.dumps(receipt,sort_keys=True))
assert receipt['exit_code']==0 and receipt['stdout_EOF'] and receipt['stderr_EOF'] and receipt['stderr_bytes']==0
assert not receipt['forced_cleanup'] and not receipt['cleanup_errors'] and not receipt['running_descendants_after_cleanup']
