from pathlib import Path
import ast,gzip,hashlib,importlib.util,json,os,stat,sys,traceback
raw=sys.stdin.buffer.read();C=json.loads(raw);os.umask(0o022)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(path):
 p=Path(path);a=p.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink()
 b=p.read_bytes();z=p.lstat();assert len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns'));return b
def save(path,v):
 with Path(path).open('x') as f:f.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
assert sys.argv==['-c'] and sys.orig_argv[-1]==C['driver_code']
R=Path(C['root']);R.mkdir(exist_ok=False);repo=Path(C['repository']);base=repo/C['namespace']
(R/'request.json').write_bytes(raw);(R/'driver.py').write_text(C['driver_code'])
result=dict(schema='heptatorch.combined3397.shared-binding-source-controls.r148.v1',status='FAIL_RETAINED',native_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
inputs={str(R/'request.json'):pin(raw),str(R/'driver.py'):pin(read(R/'driver.py'))}
try:
 index_raw=read(C['existing_index']);assert pin(index_raw)==C['existing_index_pin'];inputs[C['existing_index']]=pin(index_raw);expected=json.loads(index_raw)
 assert len(expected)==225
 actual={p.relative_to(repo).as_posix():pin(read(p)) for p in sorted(repo.rglob('*')) if p.is_file()}
 assert actual==expected
 for name,row in C['files'].items():
  rel=Path(name);assert not rel.is_absolute() and '..' not in rel.parts
  data=row['text'].encode();assert pin(data)==row['pin'];path=base/rel
  with path.open('xb') as f:f.write(data)
  path.chmod(0o644);expected[C['namespace']+'/'+name]=row['pin']
 assert len(expected)==246
 actual={p.relative_to(repo).as_posix():pin(read(p)) for p in sorted(repo.rglob('*')) if p.is_file()}
 assert actual==expected;inputs.update({str(repo/name):w for name,w in expected.items()})
 for path in base.glob('*.py'):ast.parse(read(path))
 sup=Path(C['supervisor']);assert pin(read(sup))==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523');inputs[str(sup)]=pin(read(sup))
 sp=importlib.util.spec_from_file_location('shared3397_original_source_control_process',sup);P=importlib.util.module_from_spec(sp);sp.loader.exec_module(P)
 logs=R/'process';logs.mkdir();argv=[sys.executable,'-I','-S','-B',str(base/'check.py'),'--output',str(R/'source-check.json')]
 save(logs/'request.json',dict(argv=argv,cwd=str(repo),timeout_seconds=1800))
 t=P.execute(argv,logs,1800,cwd=repo,mirror_stderr=True);save(logs/'terminal.json',t);result['process']=t
 for ch in ('stdout','stderr'):assert pin(read(logs/('runner.'+ch)))==dict(bytes=t[ch+'_bytes'],sha256=t[ch+'_sha256'])
 assert t['started'] and t['exit_code']==0 and t['stdout_EOF'] and t['stderr_EOF'] and t['stderr_bytes']==0
 assert not any(t.get(k) for k in ('timed_out','error','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup'))
 check=json.loads(read(R/'source-check.json'))
 assert check['status']=='PASS_COMPLETE_SHARED_SOURCE_ONLY' and check['files']==246 and check['all_complete_inputs_unchanged']
 assert check['rejected_profile_controls']==['source','native','paired','status','units','products','scope','proof']
 assert not any(check[k] for k in ('current_physical_cold_admission_executed','native_executed','Torch_executed','numerical_qualification_transferred'))
 assert all(pin(read(p))==w for p,w in inputs.items())
 save(R/'source-index.json',expected)
 bundle=[]
 for name,path in [('source-check.json',R/'source-check.json'),('source-index.json',R/'source-index.json'),('process/request.json',logs/'request.json'),('process/terminal.json',logs/'terminal.json'),('process/runner.stdout',logs/'runner.stdout'),('process/runner.stderr',logs/'runner.stderr')]:
  data=read(path);bundle.append(dict(name=name,path=str(path),pin=pin(data),text=data.decode()))
 payload=(json.dumps(bundle,sort_keys=True,indent=2,allow_nan=False)+'\n').encode();packed=gzip.compress(payload,mtime=0);assert gzip.decompress(packed)==payload
 (R/'complete-readback.json.gz').write_bytes(packed)
 result.update(status='PASS_COMPLETE_SHARED3397_BINDING_AND_ORIGINAL8_CONTROLS',files=246,original_helpers=174,source=check['source'],rejected_profile_controls=check['rejected_profile_controls'],source_check=pin(read(R/'source-check.json')),source_index=pin(read(R/'source-index.json')),all_complete_inputs_unchanged=True,inputs=inputs,readback_transport=dict(path=str(R/'complete-readback.json.gz'),gzip=pin(packed),payload=pin(payload)))
except BaseException:result['error']=traceback.format_exc()
save(R/'report.json',result);print(json.dumps({k:result.get(k) for k in ('status','source','files','original_helpers','rejected_profile_controls','source_check','source_index','error')}),flush=True)
raise SystemExit(int(result['status']!='PASS_COMPLETE_SHARED3397_BINDING_AND_ORIGINAL8_CONTROLS'))
