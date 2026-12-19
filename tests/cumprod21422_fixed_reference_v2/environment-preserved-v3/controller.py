from pathlib import Path
import fcntl,hashlib,importlib.util,json,os,stat,sys,traceback
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def encode(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(p,b):
 if not isinstance(b,bytes):b=encode(b)
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644);need(p.read_bytes()==b,'complete newly written record')
def read(p,want=None):
 p=Path(p);s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1,'ordinary independent whole source')
 b=p.read_bytes();need(ident(s)==ident(p.lstat())and len(b)==s.st_size,'stable complete source')
 if want is not None:need(pin(b)=={k:want[k]for k in('bytes','sha256')},'whole source identity '+str(p))
 return b,ident(s)
def module(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);sys.modules[n]=m;s.loader.exec_module(m);return m
raw=sys.stdin.buffer.read()
need(pin(raw)==dict(bytes=18031,sha256='7b3c05408c7ad8b836bcf3f0c73bdd1e68910c17e7acc894e62a9ca32c6882a3'),'entire original-population fresh-reference request')
c=json.loads(raw);need(c['schema']=='heptatorch.cumprod21422.original-observer-fresh-reference.v1'and len(c['files'])==47,'all47 original source and fixed-resource inputs')
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and sys.version_info[:2]==(3,12),'original isolated coordinator')
need(c['original_reference_timeout_seconds']==1800 and c['original_reference_cpu_quota_percent']==100 and c['original_reference_memory_max_bytes']==4294967296,'unchanged original reference budgets')
for k,v in c['original_environment'].items():need(os.environ.get(k)==v,'original actual reference environment')
os.umask(0o022);R=Path(c['output_root']);R.mkdir(exist_ok=False);save(R/'input-contract.json',raw);repo=R/'candidate';repo.mkdir();inputs={};copied=[];phases=[]
try:
 for row in c['files']:
  rel=Path(row['path']);need(not rel.is_absolute()and rel.parts and'..'not in rel.parts and'\\'not in row['path'],'closed original source path')
  b,old=read(row['source_path'],row);target=repo/rel;save(target,b);mode=stat.S_IMODE(old[2]);target.chmod(mode);new_b,new=read(target,row)
  need(old[:2]!=new[:2]and new_b==b and stat.S_IMODE(new[2])==mode,'independent complete exact-mode source copy')
  inputs[row['source_path']]=dict(**pin(b),physical=old);copied.append(dict(path=row['path'],source_path=row['source_path'],**pin(b),mode=mode,source_physical=old,candidate_physical=new))
 need(len({r['path']for r in copied})==47 and {p.relative_to(repo).as_posix()for p in repo.rglob('*')if p.is_file()}=={r['path']for r in copied},'complete47 input namespace')
 py,py_id=read(c['torch_python'],c['torch_python_identity']);inputs[c['torch_python']]=dict(**pin(py),physical=py_id)
 save(R/'source-copy.json',dict(status='PASS_COMPLETE47_ORIGINAL_SOURCE_AND_REFERENCE_RESOURCE_COPIES',files=copied,original_observer_bytes_unchanged=True,original_case_generator_bytes_unchanged=True,original_custody_bytes_unchanged=True,actual_python=dict(**pin(py),physical=py_id),historical_python=c['historical_python_identity'],historical_reference_restored=False))
 p=repo/'tests/current_runtime_process.py';read(p,dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'));P=module(p,'cumprod21422_original_process')
 def phase(name,argv,timeout):
  control=R/(name+'-control');control.mkdir();save(control/'request-intent.json',dict(argv=argv,cwd=str(repo),timeout_seconds=timeout,reference_environment=c['original_environment']))
  t=P.execute(argv,control,timeout,cwd=repo,mirror_stderr=False);save(control/'terminal.json',t);phases.append(dict(name=name,terminal=t))
  print(json.dumps(dict(phase=name,exit_code=t.get('exit_code'),seconds=t.get('elapsed_seconds')),sort_keys=True),flush=True)
  need(t['started']and t['exit_code']==0 and t['stdout_EOF']and t['stderr_EOF']and t['stderr_bytes']==0 and not any(t.get(k)for k in('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')),'entire original reference phase '+name)
  return t
 with Path(c['oracle_lock']).open('a+b')as lock:
  fcntl.flock(lock,fcntl.LOCK_EX)
  phase('original-installed-preparation',[c['torch_python'],'-I','-B',str(repo/'tests/pinned_reference_custody.py'),'--prepare-installed','--repository',str(repo)],900)
 prep=json.loads((R/'original-installed-preparation-control/runner.stdout').read_bytes())
 need(prep['installed_members']==12567 and prep['installed_bytes']==751277549 and prep['official_wheel_sha256']=='0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3'and not prep['Torch_executed']and not prep['native_executed'],'all original immutable installation entities')
 save(R/'reference-environment.py',"from pathlib import Path\nimport os,sys\nif not (__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):raise ValueError('isolated pre-import environment bridge')\nif sys.argv[1]!='/tmp/HeptaTorch-original35-ai395-original-oracle-prefix-v1/oracle/bin/python3.12':raise ValueError('exact explicitly bound reference interpreter')\nenv=dict(PATH=os.defpath,LANG='C.UTF-8',LC_ALL='C.UTF-8',ATEN_CPU_CAPABILITY='avx2',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')\nos.execve(sys.argv[1],sys.argv[1:],env)\n".encode())
 need(pin((R/'reference-environment.py').read_bytes())=={k:c['reference_environment_bridge'][k]for k in('bytes','sha256')},'whole explicit original environment bridge')
 q=repo/'tools/current_runtime/rankn_i64_cumprod_reference_v1';read(q/'reference.py',c['original_observer']);read(q/'reference-contract.json',c['original_contract'])
 phase('original21422-reference',[sys.executable,'-I','-S','-B',str(R/'reference-environment.py'),c['torch_python'],'-I','-B',str(q/'reference.py'),'--output',str(R/'reference'),'--oracle-lock',c['oracle_lock'],'--expected-contract-sha256',c['original_contract']['sha256']],1800)
 report_raw,_=read(R/'reference/report.json');r=json.loads(report_raw)
 need(r['status']=='PASS_FIXED_REFERENCE_ONLY'and r['cases']==21422 and r['cases_sha256']==c['original_case_digest']and r['source_contract_sha256']==c['original_contract']['sha256']and r['counts']['success']==14758 and r['counts']['rejected']==6664 and r['counts']['observed']==21422,'complete unchanged reference population')
 need(r['custody']['installed_before_members']==r['custody']['installed_after_members']==12567 and len(r['custody']['original_eleven_checks'])==11 and all(v is True for v in r['custody']['original_eleven_checks'].values()),'every original custody predicate')
 observations,_=read(R/'reference/observations.jsonl',r['observations']);need(pin(observations)==c['original_observations'],'whole original124717557-byte expected observation body reproduced')
 for name,row in inputs.items():
  b,i=read(name,row);need(i==row['physical'],'all original source/reference resources physically unchanged')
 for row in copied:
  b,i=read(repo/row['path'],row);need(i==row['candidate_physical'],'all complete copied inputs physically unchanged')
 need(not any(n=='torch'or n.startswith('torch.')for n in sys.modules),'coordinator executes no Torch')
 result=dict(status='PASS_COMPLETE21422_FRESH_FIXED_REFERENCE_AND_EXACT_HISTORICAL_OBSERVATION_BODY',reference_report=pin(report_raw),observations=pin(observations),cases=21422,geometries=1666,success=14758,rejected=6664,installed_members_before=12567,installed_members_after=12567,original_eleven_checks=r['custody']['original_eleven_checks'],source_contract=c['original_contract'],original_observer_unchanged=True,original_reference_timeout_seconds=1800,original_reference_cpu_quota_percent=100,original_reference_memory_max_bytes=4294967296,new_reference_python=c['torch_python_identity'],historical_reference_authority_recreated=False,all_inputs_unchanged=True,phases=phases,native_executed=False,numerical_native_qualification_granted=False,full_PyTorch_rewrite_complete=False)
 save(R/'report.json',result);print(json.dumps({k:result[k]for k in('status','reference_report','observations','cases','success','rejected')},sort_keys=True),flush=True)
except BaseException:
 save(R/'failure.json',dict(status='FAIL_COMPLETE21422_FRESH_REFERENCE',error=traceback.format_exc(),phases=phases));raise
