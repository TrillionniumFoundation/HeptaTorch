from pathlib import Path
import ast,gzip,hashlib,importlib.util,json,os,shutil,stat,sys,traceback
raw=sys.stdin.buffer.read();C=json.loads(raw);os.umask(0o022)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(path):
 p=Path(path);a=p.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink()
 b=p.read_bytes();z=p.lstat();assert len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns'));return b
def save(path,v):
 with Path(path).open('x') as f:f.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
def contained(base,name):
 r=Path(name);assert not r.is_absolute() and '..' not in r.parts;return base/r
assert sys.argv==['-c'] and sys.orig_argv[-1]==C['driver_code']
R=Path(C['root']);R.mkdir(exist_ok=False);repo=Path(C['repository']);repo.mkdir()
(R/'request.json').write_bytes(raw);(R/'driver.py').write_text(C['driver_code'])
inputs={str(R/'request.json'):pin(raw),str(R/'driver.py'):pin(read(R/'driver.py'))}
result=dict(schema='heptatorch.combined3397.shared-observer-supervisor.r148.v1',status='FAIL_RETAINED',
 native_application_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
try:
 assert shutil.disk_usage(R).free>=1073741824 and len(C['helpers'])==174
 source=Path(C['original_helper_repository']);inventory={}
 for name,want in C['helpers'].items():
  origin=contained(source,name);data=read(origin);assert pin(data)==want;inputs[str(origin)]=want
  path=contained(repo,name);path.parent.mkdir(parents=True,exist_ok=True)
  with path.open('xb') as f:f.write(data)
  path.chmod(0o644);inputs[str(path)]=want;inventory[name]=want
 for name,row in C['files'].items():
  data=row['text'].encode();assert pin(data)==row['pin']
  relative=C['namespace']+'/'+name;assert relative not in inventory
  path=contained(repo,relative);path.parent.mkdir(parents=True,exist_ok=True)
  with path.open('xb') as f:f.write(data)
  path.chmod(0o644);inputs[str(path)]=row['pin'];inventory[relative]=row['pin']
 actual={p.relative_to(repo).as_posix():pin(read(p)) for p in sorted(repo.rglob('*')) if p.is_file()}
 assert actual==inventory and len(actual)==174+len(C['files'])
 for p in repo.rglob('*.py'):ast.parse(read(p))
 save(R/'source-index.json',inventory)
 sup=Path(C['supervisor']);assert pin(read(sup))==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523');inputs[str(sup)]=pin(read(sup))
 spec=importlib.util.spec_from_file_location('shared3397_original_resource_supervisor',sup);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
 entry=repo/C['namespace']/'observe.py';logs=R/'process';logs.mkdir()
 argv=[sys.executable,'-I','-S','-B',str(entry),'--paired',C['paired'],'--output',C['observed_output'],'--source-lock-sha256',C['source_lock']['sha256']]
 save(logs/'request.json',dict(argv=argv,cwd=str(repo),timeout_seconds=1800))
 terminal=P.execute(argv,logs,1800,cwd=repo,mirror_stderr=True);save(logs/'terminal.json',terminal);result['process']=terminal
 for channel in ('stdout','stderr'):assert pin(read(logs/('runner.'+channel)))==dict(bytes=terminal[channel+'_bytes'],sha256=terminal[channel+'_sha256'])
 assert terminal['started'] and terminal['exit_code']==0 and terminal['stdout_EOF'] and terminal['stderr_EOF'] and terminal['stderr_bytes']==0
 assert not any(terminal.get(k) for k in ('timed_out','error','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup'))
 observed=Path(C['observed_output']);profile=json.loads(read(observed/'execution-lock.json'));proof=json.loads(read(observed/'complete-cold-readback.json'));report=json.loads(read(observed/'report.json'))
 assert report['status']==profile['status']=='PASS_OBSERVED_COMPLETE_PAIR'
 assert proof['status']=='PASS_COMPLETE_ACTUAL_PAIR_READBACK' and proof['all_original_source_products_modes_and_processes_read']
 assert profile['functions']==3397 and profile['units']==29 and profile['products']==94
 assert profile['source']==dict(bytes=11126583,sha256='dd5b20e3d5f43402fd264d8d754c30267640ea8448a54a83a2012e2ad5ddeb4a')
 assert profile['native']==dict(bytes=12533760,sha256='e60c66ed129c5d8b5ed6956af5c8ea4343a1461491ca8591158f1bf06e043d98')
 assert all(pin(read(p))==w for p,w in inputs.items())
 bundle=[]
 for name,path in [('observed/complete-cold-readback.json',observed/'complete-cold-readback.json'),('observed/execution-lock.json',observed/'execution-lock.json'),('observed/report.json',observed/'report.json'),('source-index.json',R/'source-index.json'),('process/request.json',logs/'request.json'),('process/terminal.json',logs/'terminal.json'),('process/runner.stdout',logs/'runner.stdout'),('process/runner.stderr',logs/'runner.stderr')]:
  data=read(path);bundle.append(dict(name=name,path=str(path),pin=pin(data),text=data.decode()))
 payload=(json.dumps(bundle,sort_keys=True,indent=2,allow_nan=False)+'\n').encode();packed=gzip.compress(payload,mtime=0);assert gzip.decompress(packed)==payload
 (R/'complete-readback.json.gz').write_bytes(packed)
 result.update(status='PASS_COMPLETE_SHARED3397_OBSERVER_ONLY',source=profile['source'],native=profile['native'],profile=pin(read(observed/'execution-lock.json')),complete_readback=pin(read(observed/'complete-cold-readback.json')),source_index=pin(read(R/'source-index.json')),inputs=inputs,all_complete_inputs_unchanged=True,original_helpers_copied=174,complete_observer_sources=len(C['files']),readback_transport=dict(path=str(R/'complete-readback.json.gz'),gzip=pin(packed),payload=pin(payload)))
except BaseException:result['error']=traceback.format_exc()
save(R/'report.json',result);print(json.dumps({k:result.get(k) for k in ('status','source','native','profile','original_helpers_copied','complete_observer_sources','error')}),flush=True)
raise SystemExit(int(result['status']!='PASS_COMPLETE_SHARED3397_OBSERVER_ONLY'))
