#!/usr/bin/env python3
import hashlib,importlib.util,json,pathlib,sys
W=pathlib.Path(__file__).resolve().parent;R=W/'repository';H=R/'tests/training_rankn3271_shared_v1';O=W/'actual-source-v4'
O.mkdir(exist_ok=False)
supervisor=R/'tests/current_runtime_process.py';raw=supervisor.read_bytes()
spec=importlib.util.spec_from_file_location('shared3271_original_source_supervisor',supervisor);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
def save(p,v):
 with p.open('x') as f:f.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
py=[sys.executable,'-I','-S','-B']
help_source="import sys,argparse;sys.path.insert(0,"+repr(str(H))+");import binding;binding.arguments(argparse.ArgumentParser(allow_abbrev=False)).parse_args()"
plan=[('source',py+[str(H/'check.py'),'--output',str(O/'source-check.json')]),('check-help',py+[str(H/'check.py'),'--help']),('binding-arguments-help',py+['-c',help_source,'--help'])]
records=[]
for label,argv in plan:
 (O/label).mkdir(exist_ok=False)
 receipt=m.execute(argv,O/label,120,cwd=R)
 records.append(dict(label=label,process=receipt))
 assert receipt['exit_code']==0 and receipt['stdout_EOF'] and receipt['stderr_EOF'] and receipt['stderr_bytes']==0,receipt
 assert not any(receipt.get(k) for k in ('timed_out','error','execution_error','forced_cleanup','cleanup_errors','running_descendants_after_cleanup')),receipt
assert supervisor.read_bytes()==raw
save(O/'processes.json',dict(status='PASS_COMPLETE_SHARED_SOURCE_AND_ARGUMENTS',processes=records,supervisor=dict(path=str(supervisor),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),native_executed=False,Torch_executed=False))
print(json.dumps(dict(status='PASS_COMPLETE_SHARED_SOURCE_AND_ARGUMENTS',stages=len(records),native_executed=False,Torch_executed=False)))
