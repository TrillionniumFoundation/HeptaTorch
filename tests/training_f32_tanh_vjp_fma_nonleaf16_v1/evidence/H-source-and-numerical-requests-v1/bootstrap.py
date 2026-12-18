import hashlib,importlib.util,json,os,stat,sys,traceback,urllib.request
from pathlib import Path
os.umask(0o022)
payload=json.loads(sys.stdin.read())
R=Path(payload['root']);R.mkdir(parents=True,exist_ok=False)
repo=R/'repository';repo.mkdir()
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'ordinary complete input')
 b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable full input');return b
def save(p,value):
 with Path(p).open('x') as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')
result=dict(schema='heptatorch.training-f32-tanh-vjp-fma.nonleaf16.H-source-bootstrap.v1',status='FAIL_SOURCE_PREPARATION_RETAINED',native_executed=False,Torch_executed=False,numerical_qualification=False)
saved={}
originals={}
try:
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated source bootstrap')
 need(payload['schema']=='heptatorch.training-f32-tanh-vjp-fma.nonleaf16.H-source-input.v1','source input schema')
 save(R/'request.json',payload)
 for name,row in payload['files'].items():
  rel=Path(name);need(not rel.is_absolute() and '..' not in rel.parts,'contained source path')
  need(isinstance(row['bytes'],int) and 0<=row['bytes']<=2097152 and len(row['sha256'])==64,
       'complete pinned source identity')
  need(sum(key in row for key in ('content','copy_from','ref'))==1,
       'one explicit immutable-content, actual-physical-file or public-Git source')
  if 'content' in row:
   need(isinstance(row['content'],str),'literal complete UTF-8 source')
   raw=row['content'].encode()
  elif 'copy_from' in row:
   source=Path(row['copy_from'])
   need(source.is_absolute(),'real absolute physical source')
   raw=read(source)
   want=pin(raw)
   need(originals.setdefault(str(source),want)==want,'unchanged repeated physical source')
  else:
   need(len(row['ref'])==40,'fixed immutable Git source')
   url='https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/'+row['ref']+'/'+name
   with urllib.request.urlopen(url,timeout=60) as f:
    need(f.status==200,'exact public immutable Git response')
    raw=f.read(row['bytes']+1)
  need(pin(raw)=={k:row[k] for k in ('bytes','sha256')},'every complete fixed source '+name)
  target=repo/rel;target.parent.mkdir(parents=True,exist_ok=True)
  with target.open('xb') as f:f.write(raw)
  target.chmod(0o644);need(read(target)==raw,'whole created source readback')
  saved[str(target)]=pin(raw)
 save(R/'materialization.json',dict(status='PASS_COMPLETE_SOURCE_CREATE_AND_READBACK',files=saved,complete_sources=len(saved)))
 process_path=Path(payload['process'])
 process_raw=read(process_path)
 need(pin(process_raw)==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'whole original process helper')
 spec=importlib.util.spec_from_file_location('tanh_fma3395_original16_source_process',process_path);P=importlib.util.module_from_spec(spec);sys.modules[spec.name]=P;spec.loader.exec_module(P)
 control=R/'control';control.mkdir()
 script=repo/'tests/training_f32_tanh_vjp_fma_nonleaf16_v1/source_check.py'
 argv=[sys.executable,'-I','-S','-B',str(script),'--output',str(R/'source-check')]
 save(control/'intent.json',dict(argv=argv,cwd=str(repo),timeout_seconds=600))
 t=P.execute(argv,control,600,cwd=repo,mirror_stderr=False);save(control/'terminal.json',t)
 need(t['exit_code']==0 and t['stdout_EOF'] and t['stderr_EOF'] and t['stderr_bytes']==0 and not any(t.get(k) for k in ('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')),'whole actual source-check termination')
 for channel in ('stdout','stderr'):
  need(pin(read(control/('runner.'+channel)))==dict(bytes=t[channel+'_bytes'],sha256=t[channel+'_sha256']),'every complete source-check stream')
 check_raw=read(R/'source-check/report.json');check=json.loads(check_raw)
 need(check['status']=='PASS_COMPLETE_SOURCE_INVERSES_AND_ORIGINAL_POPULATION_ONLY' and check['all_inputs_unchanged'] and check['literal_cases']==16 and len(check['comparison_fields'])==14 and check['planned_tensor_snapshots']==192 and check['planned_field_comparisons']==2688,'complete original16 source-only admission')
 need(check['original_native_sources']==31 and check['original_reference_sources']==22 and not check['new_native_executed'] and not check['new_Torch_executed'] and not check['current_numerical_qualification'],'source proof does not claim numeric execution')
 need(all(pin(read(path))==want for path,want in saved.items()) and
      all(pin(read(path))==want for path,want in originals.items()) and
      read(process_path)==process_raw,'every whole bootstrap and actual physical source input unchanged')
 result.update(status='PASS_COMPLETE_ORIGINAL16_SOURCE_PREPARATION_ONLY',complete_physical_source_inputs=originals,source_inputs=len(saved),source_check=pin(check_raw),source_report=check,actual_process=t,all_inputs_unchanged=True)
except BaseException:
 result['error']=traceback.format_exc()
save(R/'report.json',result)
print(json.dumps({k:result.get(k) for k in ('status','source_inputs','source_check','error')},sort_keys=True),flush=True)
raise SystemExit(int(result['status']!='PASS_COMPLETE_ORIGINAL16_SOURCE_PREPARATION_ONLY'))
