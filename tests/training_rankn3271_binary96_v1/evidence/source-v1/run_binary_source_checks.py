#!/usr/bin/env python3
import hashlib,importlib.util,json,pathlib,sys
W=pathlib.Path(__file__).resolve().parent;R=W/'repository';H=R/'tests/training_rankn3271_binary96_v1';O=W/'binary-actual-source-v1'
O.mkdir(exist_ok=False)
supervisor=R/'tests/current_runtime_process.py';raw=supervisor.read_bytes()
spec=importlib.util.spec_from_file_location('binary3271_original_source_supervisor',supervisor);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
py=[sys.executable,'-I','-S','-B'];plan=[('source',py+[str(H/'check.py'),'--output',str(O/'source-check.json')])]+[(n,py+[str(H/(n+'.py')),'--help']) for n in ('run','gate_stage')]
records=[]
for label,argv in plan:
 (O/label).mkdir(exist_ok=False);receipt=m.execute(argv,O/label,120,cwd=R);records.append(dict(label=label,process=receipt))
 assert receipt['exit_code']==0 and receipt['stdout_EOF'] and receipt['stderr_EOF'] and receipt['stderr_bytes']==0,receipt
 assert not any(receipt.get(k) for k in ('timed_out','error','execution_error','forced_cleanup','cleanup_errors','running_descendants_after_cleanup')),receipt
assert supervisor.read_bytes()==raw
with (O/'processes.json').open('x') as f:f.write(json.dumps(dict(status='PASS_COMPLETE_BINARY96_SOURCE_AND_ARGUMENTS',processes=records,supervisor=dict(path=str(supervisor),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),native_executed=False,Torch_executed=False),sort_keys=True,indent=2)+'\n')
print(json.dumps(dict(status='PASS_COMPLETE_BINARY96_SOURCE_AND_ARGUMENTS',stages=len(records),native_executed=False,Torch_executed=False)))
