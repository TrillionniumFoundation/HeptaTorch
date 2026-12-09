import json,hashlib,importlib.util,sys,fcntl
from pathlib import Path
b=Path('/home/qq/heptatorch-cbbf7222-20261208');r=b/'canonical972-original35-v1/candidate';build=b/'canonical972-integrated-build-v1/native';out=b/'canonical972-f64-view-c7-v1';job=b/'canonical972-f64-view-execution-c7-v1';job.mkdir(exist_ok=False)
def module(path,name):
 s=importlib.util.spec_from_file_location(name,path);v=importlib.util.module_from_spec(s);s.loader.exec_module(v);return v
supervisor=module(r/'tests/current_runtime_process.py','original_f64_process_supervisor')
digest='15d1b7a0142e4805fb05625c4b8cac94911745642c94d4f9de0bc35b5e9b9768'
assert hashlib.sha256((build/'build.json').read_bytes()).hexdigest()==digest
core=[sys.executable,'-I','-S','-B']
def stage(name,argv,timeout):
 p=job/name;p.mkdir();print(json.dumps({'stage':name,'status':'RUNNING','argv':argv}),flush=True)
 receipt=supervisor.execute(argv,p,timeout,cwd=r,mirror_stderr=False)
 (p/'process.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
 assert receipt['started'] and receipt['exit_code']==0 and receipt['stdout_EOF'] and receipt['stderr_EOF'] and receipt['stderr_bytes']==0 and not receipt.get('timed_out') and not receipt.get('forced_cleanup') and not receipt.get('cleanup_errors') and not receipt.get('running_descendants_after_cleanup'),receipt
 print(json.dumps({'stage':name,'status':'SUCCEEDED','exit_code':receipt['exit_code'],'stdout_bytes':receipt['stdout_bytes'],'stderr_bytes':receipt['stderr_bytes']}),flush=True)
print(json.dumps({'stage':'waiting_for_oracle_lock','original_cases':1124,'original_native_sessions':1175}),flush=True)
with (b/'oracle.lock').open('a+b') as held:
 fcntl.flock(held.fileno(),fcntl.LOCK_EX)
 stage('strict2-controls-reference',core+[str(r/'tests/f64_half_controls/run.py'),'--torch-python',str(b/'strict-oracle-v1/bin/python'),'--output',str(b/'canonical972-f64-half-reference-c7-v1')],600)
 stage('native',core+[str(r/'tests/f64_view/run.py'),'--build-directory',str(build),'--expected-build-sha256',digest,'--torch-python',str(b/'strict-oracle-v1/bin/python'),'--output',str(out)],3600)
stage('physical-readback',core+[str(r/'tests/f64_view/qualify.py'),'--build-directory',str(build),'--expected-build-sha256',digest,'--directory',str(out),'--output',str(out/'physical-qualification.json')],3600)
print(json.dumps({'status':'COMPLETED_ACTUAL_F64_RUN_AND_INDEPENDENT_READBACK','report_sha256':hashlib.sha256((out/'report.json').read_bytes()).hexdigest(),'physical_sha256':hashlib.sha256((out/'physical-qualification.json').read_bytes()).hexdigest()}),flush=True)