#!/usr/bin/env python3
"""Execute the explicitly selected original live32 numerical continuation; retain every old failure."""
from pathlib import Path
import ast,hashlib,json,stat,sys,types,fcntl,math,traceback
B=Path('/home/qq/heptatorch-work/20261210-96be4b2d')
P=B/'default-runtime1445-integration-v1/complete206-prepared-generator-identity-v2/candidate'
OLD=B/'default-runtime1445-integration-v1/actual-original35-complete16365-after-F64-12426-v1/native/live32'
BUILD=B/'rankn152-singleton-copy1445-draft-v1/native-build-v1'
WORK=B/'default-runtime1445-live32-producer-owner-repair-v1'
Q=WORK/'source-v1';SOURCE_OUT=WORK/'source-admission-v1';OUT=WORK/'native32-selected-continuation-v1'
SOURCE='a888d4c66207dda86a25d742fce803eff28ac0c2c89932825113d881b76fab08'
IMAGE='d346f0159c5be0b326bbc4a8ef9143f21caf40df87a2e2a22adc022f6271a78c'
BUILD_SHA='1e162e9670cac5e1fd228959e5483ae89d49f693f432892602bdc7d2b8b28f78'
OLD_BUILDER='9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d'
BUILDER='6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead'
OLD_OWNERS='867a27b3a86634ea6a873909eb8bc16d5d8027c98c7cb9340376fba51312ec86'
OWNERS='eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e'
OUTER_OLD='b35782944e2e6109a1d6ff16eb05ee2ae22b27c114f727a5cb1cc7b1738cdabc'
OUTER_NEW='926a4e5fff14d89ef1d27c819255335cd5f9bf3b8d0553d385c0ef71c7a57a93'
READER='5167d530c3cdc69b2a49401801dd85f959fc4ebebf32c4cb156bd345f7064a0b'
PROCESS='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'
FAILED='b130e8500dcc91a386dfb9924434cd462a6048fd3c948c8f15e1cd841e32b6e8'
WATCH={}
def need(value,message):
 if not value:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def encode(value):return(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def read(path,pin=None,size=None):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,'regular single-link original')
 raw=path.read_bytes();b=path.lstat();fields=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(fields(a)==fields(b)and len(raw)==a.st_size and(pin is None or sha(raw)==pin)and(size is None or len(raw)==size),'complete stable original '+str(path))
 value=(raw,stat.S_IMODE(a.st_mode));need(str(path)not in WATCH or WATCH[str(path)]==value,'unchanged original bytes/mode');WATCH[str(path)]=value;return raw
def put(path,raw):
 with path.open('xb')as f:f.write(raw)
 path.chmod(0o600);need(path.read_bytes()==raw and stat.S_IMODE(path.stat().st_mode)==0o600,'complete create-only output')
 return dict(path=str(path),bytes=len(raw),sha256=sha(raw),mode=0o600)
def definitions(raw):
 lines=raw.splitlines(keepends=True)
 return {n.name:b''.join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
def change_two(before):
 out=before;edits=[]
 for label,old,new in [('actual cold producer',OLD_BUILDER,BUILDER),('actual compiled owners',OLD_OWNERS,OWNERS)]:
  a,b=old.encode(),new.encode();need(out.count(a)==1 and out.count(b)==0,'unique complete identity replacement '+label)
  out=out.replace(a,b,1);edits.append(dict(label=label,before=old,after=new,count=1))
 inverse=out
 for row in reversed(edits):
  a,b=row['before'].encode(),row['after'].encode();need(inverse.count(b)==1,'unique complete identity inverse');inverse=inverse.replace(b,a,1)
 need(inverse==before,'whole original outer inverse');a,b=definitions(before),definitions(out)
 need(a.keys()==b.keys()and [n for n in a if a[n]!=b[n]]==['inventory_edits'],'only inventory_edits body changed')
 return out,edits
def load(path,raw,name):
 module=types.ModuleType(name);module.__file__=str(path);exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),module.__dict__);return module
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12),'unchanged isolated Python3.12 controller')
 cfgraw=sys.stdin.buffer.read();cfg=json.loads(cfgraw)
 need(cfg['schema']=='heptatorch.default1445.live32.original-numerical-continuation.v1' and cfg['output']==str(OUT) and cfg['source_output']==str(SOURCE_OUT),'exact selected continuation namespace')
 need(not OUT.exists(),'one fresh numerical continuation output')
 def sdk(value):
  if value.get('structuredContent')is not None:return value['structuredContent']
  texts=[row['text']for row in value['content']if row['type']=='text'];need(len(texts)==1,'one complete original SDK JSON text');return json.loads(texts[0])
 source=cfg['source_authority'];request=source['exact_request']
 need(sha(json.dumps(request,sort_keys=True,separators=(',',':'),allow_nan=False).encode())=='23832d45b097ac2f42c3ad15eecda3bfd5b40c4233f8321db35e38f45c3722bd','exact previous SOURCE request')
 launch=sdk(source['process_start_SDK']);terminal=sdk(source['process_status_SDK']);page=sdk(source['process_read_SDK'])
 need(launch['job']['id']==terminal['job_id']==page['job_id']=='1a26eccbdb1-10ced-12e0c' and launch['job']['launch_state']=='launched' and launch['reused']is False,'exact original actual SOURCE job')
 need(terminal['state']=='succeeded'and terminal['exit_code']==0 and terminal['output_complete']and terminal['output_durable']and not terminal['cancelled']and not terminal['timed_out'],'actual complete SOURCE success')
 for kind in ('stdout','stderr'):
  stream=page[kind];raw=stream['text'].encode();need(bytes.fromhex(stream['bytes_hex'])==raw and stream['offset']==0 and stream['next_offset']==stream['size']==len(raw)==terminal['log_bytes'][kind]['stored']==terminal['log_bytes'][kind]['seen']and stream['eof']and terminal['log_synced'][kind]and not terminal['log_truncated'][kind]and terminal['log_errors'][kind]is None,'whole original SOURCE streams/hex/EOF')
 need(page['stderr']['text']=='','silent original SOURCE stderr')
 records=[json.loads(line)for line in page['stdout']['text'].splitlines()];need(len(records)==3,'complete original SOURCE stdout object census')
 expected=cfg['source_result'];source_result=json.loads(read(SOURCE_OUT/'report.json',expected['sha256'],expected['bytes']))
 need(records[-1]==source_result and source_result['status']=='PASS_SOURCE_PREPARATION_ONLY'and not any(source_result[k]for k in ('native_executed','Torch_executed','compiler_executed')),'same actual physical SOURCE result, no qualification transfer')
 for item in cfg['source_physical_files']:
  read(item['path'],item['sha256'],item['bytes'])
 inventory=json.loads(read(source_result['input_inventory']['path'],source_result['input_inventory']['sha256'],source_result['input_inventory']['bytes']))
 for path,row in inventory.items():
  value=read(path,row['sha256'],row['bytes']);need(stat.S_IMODE(Path(path).stat().st_mode)==row['mode'],'all original SOURCE input modes')
 need(cfg['fixed_source_count']==len(inventory),'same complete original SOURCE inventory')
 prior_raw=read(cfg['prior_failed_runner']['path'],cfg['prior_failed_runner']['sha256'],cfg['prior_failed_runner'].get('bytes'))
 prior_record=json.loads(prior_raw)
 if cfg['prior_failed_runner']['kind']=='complete-original35-qualification':
  need(prior_record['status']=='FAIL','actual original35 final FAILED retained')
  matches=[row for row in prior_record['suites']if row['name']=='live32'];need(len(matches)==1 and matches[0]==cfg['prior_actual_suite_row'],'whole original live32 suite failure and outer receipt')
  prior=matches[0]['runner']
 else:
  need(cfg['prior_failed_runner']['kind']=='whole-original-runner','fixed predecessor receipt role');prior=prior_record
 need(prior['exit_code']==1 and prior['timeout_seconds']==1800 and prior['elapsed_seconds']==cfg['prior_failed_elapsed_seconds'],'actual failed predecessor and original budget')
 need(1799==1800-math.ceil(prior['elapsed_seconds'])and 1799>0,'nonincreased cumulative original group budget')
 oracle=Path('/home/qq/heptatorch-work/20261209-4aeb/isolated-original35-1009-v1/oracle/bin/python');need(oracle.is_file(),'restored exact original oracle executable must exist before numerical execution')
 read(oracle.resolve(strict=True),'4a1fe4df3f608f79f79d2f18693ba4440eca4998cf9806b480e48c84a6fc5b6d',31062600)
 need(stat.S_IMODE(oracle.resolve(strict=True).stat().st_mode)==0o755,'original Python binary mode')
 process_path=P/'tests/current_runtime_process.py';process_raw=read(process_path,'36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523',9586)
 process=types.ModuleType('actual_original_selected_process_supervisor');process.__file__=str(process_path);exec(compile(process_raw,str(process_path),'exec',dont_inherit=True,optimize=0),process.__dict__)
 for item in cfg['production_inputs']:read(item['path'],item['sha256'],item['bytes'])
 expected_argv=['/home/qq/heptatorch-work/20261210-96be4b2d/native-activation-oracle-v1/python-base/bin/python3.12', '-I', '-S', '-B', '/home/qq/heptatorch-work/20261210-96be4b2d/default-runtime1445-live32-producer-owner-repair-v1/source-v1/current_runtime_live32.py', '--repository', '/home/qq/heptatorch-work/20261210-96be4b2d/default-runtime1445-integration-v1/complete206-prepared-generator-identity-v2/candidate', '--source-package', '/home/qq/heptatorch-work/20261210-96be4b2d/default-runtime1445-integration-v1/actual-original35-complete16365-after-F64-12426-v1/native/live32/source', '--build-directory', '/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton-copy1445-draft-v1/native-build-v1', '--expected-build-sha256', '1e162e9670cac5e1fd228959e5483ae89d49f693f432892602bdc7d2b8b28f78', '--torch-python', '/home/qq/heptatorch-work/20261209-4aeb/isolated-original35-1009-v1/oracle/bin/python', '--output', '/home/qq/heptatorch-work/20261210-96be4b2d/default-runtime1445-live32-producer-owner-repair-v1/native32-selected-continuation-v1/original']
 need(cfg['argv']==expected_argv,'exact original selected argv with only declared producer/output selection')
 OUT.mkdir();put(OUT/'continuation-config.json',cfgraw);put(OUT/'previous-SOURCE-authority.json',encode(source))
 execution=OUT/'execution';execution.mkdir()
 result=dict(schema='heptatorch.default1445.live32.original-numerical-continuation.v1',status='RUNNING',source_job='1a26eccbdb1-10ced-12e0c',source_sha256='a888d4c66207dda86a25d742fce803eff28ac0c2c89932825113d881b76fab08',native_sha256='d346f0159c5be0b326bbc4a8ef9143f21caf40df87a2e2a22adc022f6271a78c',original_failed_runner=cfg['prior_failed_runner'],original_budget_seconds=1800,prior_failed_elapsed_seconds=prior['elapsed_seconds'],remaining_budget_seconds=1799,numerical_case_denominator=32,other_original35_groups_restarted=False,source_PASS_transferred_to_numerical=False)
 failure=None
 try:
  lock_path=Path('/home/qq/heptatorch-work/20261209-4aeb/isolated-original35-1009-v1/strict-oracle.lock');need(lock_path.parent.is_dir(),'original exclusive oracle lock parent')
  with lock_path.open('a+b')as lock:
   fcntl.flock(lock,fcntl.LOCK_EX)
   receipt=process.execute(expected_argv,execution,1799,cwd=P,mirror_stderr=False)
  result['execution']=receipt
  need(receipt['started']is True and receipt['exit_code']==0 and receipt['stdout_EOF']is True and receipt['stderr_EOF']is True and receipt['stderr_bytes']==0 and not receipt.get('timed_out')and not receipt.get('forced_cleanup')and not receipt.get('cleanup_errors')and not receipt.get('running_descendants_after_cleanup'),'selected original numerical child complete actual success')
  raw=read(OUT/'original/report.json');report=json.loads(raw)
  need(report['source_sha256']=='a888d4c66207dda86a25d742fce803eff28ac0c2c89932825113d881b76fab08'and report['native_sha256']=='d346f0159c5be0b326bbc4a8ef9143f21caf40df87a2e2a22adc022f6271a78c','same exact source and actual cold image')
  need(report['status']=='PASS'and report['cases']==report['expected_cases']==32 and report['native_executed']is True and report['Torch_executed']is True and report['all_inputs_unchanged']is True and report['changed_inputs']==[]and report['failures']==[],'complete original32 native/live-reference/readback assertions')
  need(report['readback']['native_exit_zero_count']==32 and report['readback']['native_EOF_count']==64 and report['readback']['actual_Torch_reference']is True,'all32 original full physical readers completed')
  result.update(status='PASS_SELECTED_ORIGINAL_LIVE32_NATIVE_AND_READBACK',actual_report=dict(path=str(OUT/'original/report.json'),bytes=len(raw),sha256=sha(raw)),native_executed=report['native_executed'],Torch_executed=report['Torch_executed'],full_original35_qualification_claimed=False)
 except BaseException:
  failure=traceback.format_exc();result.update(status='FAIL_SELECTED_NUMERICAL_CONTINUATION',error=failure)
 finally:
  recheck_error=None
  try:
   for path in list(WATCH):
    raw,mode=WATCH[path];need(read(path,sha(raw),len(raw))==raw and stat.S_IMODE(Path(path).stat().st_mode)==mode,'complete final original byte/mode recheck')
  except BaseException:
   recheck_error=traceback.format_exc();result.update(status='FAIL_SELECTED_NUMERICAL_CONTINUATION',input_recheck_error=recheck_error)
  result['all_inputs_unchanged']=recheck_error is None
  put(OUT/'input-inventory.json',encode({path:dict(bytes=len(raw),sha256=sha(raw),mode=mode)for path,(raw,mode)in WATCH.items()}))
  put(OUT/'report.json',encode(result));print(json.dumps(result,sort_keys=True),flush=True)
 need(result['status']=='PASS_SELECTED_ORIGINAL_LIVE32_NATIVE_AND_READBACK','selected numerical continuation failed; original evidence retained')
if __name__=='__main__':main()
