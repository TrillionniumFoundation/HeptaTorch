from pathlib import Path
import hashlib,importlib.util,json,os,stat,sys,traceback
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
C=json.loads(sys.stdin.read());os.umask(0o022)
assert sys.orig_argv[-1]==C['controller_code']
R=Path(C['root']);R.mkdir(exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink()
 raw=p.read_bytes();z=p.lstat()
 assert all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns'))
 return raw
def save(p,v):
 with p.open('x') as f:f.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
code=C.pop('controller_code');(R/'controller.py').write_text(code)
files=C.pop('package');save(R/'request.json',C);S=R/'source';S.mkdir()
for row in files:
 assert '/' not in row['name'] and row['name'] not in ('','..')
 raw=row['text'].encode();assert pin(raw)==row['pin'] and hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==row['blob']
 with (S/row['name']).open('xb') as f:f.write(raw)
 (S/row['name']).chmod(0o644)
assert len(files)==30 and pin(read(S/'source-index.json'))==C['source_index']
assert {p.name for p in S.iterdir()}==set(json.loads(read(S/'source-index.json'))['files'])|{'source-index.json'}
envraw=read(C['environment']);assert pin(envraw)==C['environment_pin']
env=json.loads(envraw);package=Path(env['root']).parent/'fixed_torch_ci_v2'
sup=package/'basis-process.py';supraw=read(sup)
assert pin(supraw)==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
sp=importlib.util.spec_from_file_location('original_double16_process_supervisor',sup);P=importlib.util.module_from_spec(sp);sp.loader.exec_module(P)
D=R/'process';D.mkdir()
argv=[sys.executable,'-I','-S','-B',str(S/'run.py'),'--environment',C['environment'],'--environment-sha256',C['environment_pin']['sha256'],'--source-manifest-sha256',C['source_index']['sha256'],'--output',str(R/'actual')]
intent=dict(argv=argv,cwd=str(R),timeout_seconds=2400);save(D/'request.json',intent)
result=dict(schema='heptatorch.double16.fixed-reference.r146.v1',status='FAIL',error=None,native_executed=False,numerically_qualified=False,full_pytorch_rewrite_complete=False)
try:
 t=P.execute(argv,D,2400,cwd=R,mirror_stderr=True);save(D/'terminal.json',t)
 for channel in ('stdout','stderr'):assert pin(read(D/('runner.'+channel)))==dict(bytes=t[channel+'_bytes'],sha256=t[channel+'_sha256'])
 assert t['exit_code']==0 and t['stderr_bytes']==0 and t['stdout_EOF'] and t['stderr_EOF'] and not any(t.get(k) for k in ('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup'))
 original_raw=read(R/'actual/report.json');original=json.loads(original_raw)
 assert original['status']=='PASS_COMPLETE_FIXED_TORCH16_RANKN_F32_CHAINS_AND_FULL_CUSTODY' and original['cases']==16 and original['all_inputs_unchanged'] and original['entire_before_after_custody_equal'] and original['lock_released_before_join']
 assert original['environment']==C['environment_pin'] and original['source_manifest']==C['source_index']
 reference_raw=read(R/'actual/actual-provenance/native-reference.json')
 assert pin(reference_raw)==original['actual_native_reference']
 for row in files:assert pin(read(S/row['name']))==row['pin']
 assert read(C['environment'])==envraw and read(sup)==supraw
 result.update(status='PASS_COMPLETE_FIXED_TORCH_DOUBLE16_AND_CUSTODY',actual_process=t,original_report=pin(original_raw),reference=pin(reference_raw),source_index=C['source_index'],cases=16,all_inputs_unchanged=True,Torch_executed=True)
except BaseException:result['error']=traceback.format_exc()
save(R/'report.json',result);print(json.dumps(result,sort_keys=True),flush=True)
raise SystemExit(int(result['status']!='PASS_COMPLETE_FIXED_TORCH_DOUBLE16_AND_CUSTODY'))
