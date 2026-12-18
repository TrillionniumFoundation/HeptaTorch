from pathlib import Path
import hashlib,importlib.util,json,os,stat,sys
R=Path('/tmp/heptatorch-root-portable3335-recovery-r141-v1');os.umask(0o022)
C=json.loads((R/'preparation/spec.json').read_bytes());D=R/'repository'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 a=p.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink()
 b=p.read_bytes();z=p.lstat();assert all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns'))
 return b
def save(p,x):
 with p.open('x') as f:f.write(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def check():
 for rel,want in C['files'].items():
  p=D/rel;assert stat.S_IMODE(p.stat().st_mode)==want['mode'];assert pin(read(p))=={k:want[k] for k in ('bytes','sha256')},rel
check();print(json.dumps(dict(status='COMPLETE_761_SOURCE_INPUTS_MATCH',files=len(C['files']))),flush=True)
sup=D/'tools/current_runtime/unified_profiles_r126_v1/process.py'
assert pin(read(sup))==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
sp=importlib.util.spec_from_file_location('original_local_recovery_supervisor',sup);P=importlib.util.module_from_spec(sp);sp.loader.exec_module(P)
logs=R/'processes'/'source3335';logs.mkdir(parents=True,exist_ok=False)
argv=[sys.executable,'-I','-S','-B',str(D/'tools/current_runtime/portable3335_r138_v1/compose.py'),'--output',str(R/'source3335')]
save(logs/'request.json',dict(argv=argv,cwd=str(D),timeout_seconds=2400))
t=P.execute(argv,logs,2400,cwd=D,mirror_stderr=True);save(logs/'terminal.json',t)
for ch in ('stdout','stderr'):assert pin(read(logs/('runner.'+ch)))==dict(bytes=t[ch+'_bytes'],sha256=t[ch+'_sha256'])
assert t['exit_code']==0 and t['stderr_bytes']==0 and t['stdout_EOF'] and t['stderr_EOF'] and not any(t.get(k) for k in ('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup'))
a=read(R/'source3335/source-admission.json');report=json.loads(a)
assert report['status']=='PASS_COMPLETE_CHECKOUT_SOURCE' and report['source_from_complete_checkout_only'] and report['functions']==3335 and report['units']==29 and report['all_inputs_unchanged']
assert pin(read(R/'source3335/aggregate.hepta'))==report['source']==C['expected']['source']
check()
res=dict(schema='heptatorch.local3335.complete-source-recovery.r141.v1',status='PASS_COMPLETE_LOCAL_SOURCE',source=report['source'],functions=3335,inputs=761,all_inputs_unchanged=True,source_admission=pin(a),terminal=t,original_composer_unchanged=True,native_executed=False,numerical_qualification_transferred=False)
save(R/'report.json',res);print(json.dumps({k:res[k] for k in ('status','source','functions','inputs')}),flush=True)
