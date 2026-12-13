#!/usr/bin/env python3
"""Execute the explicitly selected original generator131 numerical continuation; retain every old failure."""
from pathlib import Path
import ast,copy,hashlib,json,stat,sys,types,fcntl,math,traceback
B=Path('/home/qq/heptatorch-work/20261210-96be4b2d')
P=B/'default-runtime1445-integration-v1/complete206-prepared-generator-identity-v2/candidate'
OLD=B/'default-runtime1445-integration-v1/actual-original35-complete16365-after-F64-12426-v1/native/generator131-source'
WORK=B/'default-runtime1445-generator-reference-tmpdir-repair-v2'
Q=WORK/'source-v1';SOURCE_OUT=WORK/'source-admission-v1';OUT=WORK/'native11-selected-continuation-v1'
OLD_MANIFEST='f37f049ca7e1b446b0ec7f5807b333e58d37c16f36477b1c8313ec2277f86952'
NEW_MANIFEST='2ca5e3597b8196e8ddbd530289c2da23099f527679aa4f6efd96367cd4fc06fe'
QUALIFY='55b5607db471720e939c73705d05f4755a7f5285ba25d823fc964fd85094387c'
ADAPTATION='8c01d188d5d38877a6480f33745fc208dc6cf93439d9bfe56b11d7197c6e8661'
WATCH={}
def need(x,m):
 if not x:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(x):return(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def read(path,pin=None,size=None,mode=None):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,'regular single-link source')
 raw=path.read_bytes();b=path.lstat();fields=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(fields(a)==fields(b)and len(raw)==a.st_size and(pin is None or sha(raw)==pin)and(size is None or len(raw)==size)and(mode is None or stat.S_IMODE(a.st_mode)==mode),'whole source identity '+str(path))
 row=(raw,stat.S_IMODE(a.st_mode));need(str(path)not in WATCH or WATCH[str(path)]==row,'unchanged source');WATCH[str(path)]=row;return raw
def put(path,raw,mode=0o600):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb')as f:f.write(raw)
 path.chmod(mode);need(path.read_bytes()==raw and stat.S_IMODE(path.stat().st_mode)==mode,'exact create-only bytes/mode')
 return dict(path=str(path),bytes=len(raw),sha256=sha(raw),mode=mode)
def definitions(raw):
 lines=raw.splitlines(keepends=True)
 return {n.name:b''.join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12),'unchanged isolated Python3.12 controller')
 cfgraw=sys.stdin.buffer.read();cfg=json.loads(cfgraw)
 need(cfg['schema']=='heptatorch.default1445.generator131.original-numerical-continuation.v1' and cfg['output']==str(OUT) and cfg['source_output']==str(SOURCE_OUT),'exact selected continuation namespace')
 need(not OUT.exists(),'one fresh numerical continuation output')
 def sdk(value):
  if value.get('structuredContent')is not None:return value['structuredContent']
  texts=[row['text']for row in value['content']if row['type']=='text'];need(len(texts)==1,'one complete original SDK JSON text');return json.loads(texts[0])
 source=cfg['source_authority'];request=source['exact_request']
 need(sha(json.dumps(request,sort_keys=True,separators=(',',':'),allow_nan=False).encode())=='54ad61d89e27aa9385798df37fdc422ca6c59120599c291170778a4f27e049f5','exact previous SOURCE request')
 launch=sdk(source['process_start_SDK']);terminal=sdk(source['process_status_SDK']);page=sdk(source['process_read_SDK'])
 need(launch['job']['id']==terminal['job_id']==page['job_id']=='1a26ecd17f0-10ced-12e13' and launch['job']['launch_state']=='launched' and launch['reused']is False,'exact original actual SOURCE job')
 need(terminal['state']=='succeeded'and terminal['exit_code']==0 and terminal['output_complete']and terminal['output_durable']and not terminal['cancelled']and not terminal['timed_out'],'actual complete SOURCE success')
 for kind in ('stdout','stderr'):
  stream=page[kind];raw=stream['text'].encode();need(bytes.fromhex(stream['bytes_hex'])==raw and stream['offset']==0 and stream['next_offset']==stream['size']==len(raw)==terminal['log_bytes'][kind]['stored']==terminal['log_bytes'][kind]['seen']and stream['eof']and terminal['log_synced'][kind]and not terminal['log_truncated'][kind]and terminal['log_errors'][kind]is None,'whole original SOURCE streams/hex/EOF')
 need(page['stderr']['text']=='','silent original SOURCE stderr')
 records=[json.loads(line)for line in page['stdout']['text'].splitlines()];need(len(records)==2,'complete original SOURCE stdout object census')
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
 need(prior['exit_code']==1 and prior['timeout_seconds']==600 and prior['elapsed_seconds']==cfg['prior_failed_elapsed_seconds'],'actual failed predecessor and original budget')
 need(580==600-math.ceil(prior['elapsed_seconds'])and 580>0,'nonincreased cumulative original group budget')
 oracle=Path('/home/qq/heptatorch-work/20261209-4aeb/isolated-original35-1009-v1/oracle/bin/python');need(oracle.is_file(),'restored exact original oracle executable must exist before numerical execution')
 read(oracle.resolve(strict=True),'4a1fe4df3f608f79f79d2f18693ba4440eca4998cf9806b480e48c84a6fc5b6d',31062600)
 need(stat.S_IMODE(oracle.resolve(strict=True).stat().st_mode)==0o755,'original Python binary mode')
 process_path=P/'tests/current_runtime_process.py';process_raw=read(process_path,'36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523',9586)
 process=types.ModuleType('actual_original_selected_process_supervisor');process.__file__=str(process_path);exec(compile(process_raw,str(process_path),'exec',dont_inherit=True,optimize=0),process.__dict__)
 for item in cfg['production_inputs']:read(item['path'],item['sha256'],item['bytes'])
 expected_argv=['/home/qq/heptatorch-work/20261209-4aeb/isolated-original35-1009-v1/oracle/bin/python', '-B', '/home/qq/heptatorch-work/20261210-96be4b2d/default-runtime1445-generator-reference-tmpdir-repair-v2/source-v1/run.py', '--build-directory', '/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton-copy1445-draft-v1/native-build-v1', '--expected-build-sha256', '1e162e9670cac5e1fd228959e5483ae89d49f693f432892602bdc7d2b8b28f78', '--repository', '/home/qq/heptatorch-work/20261210-96be4b2d/default-runtime1445-integration-v1/complete206-prepared-generator-identity-v2/candidate', '--candidate', '/home/qq/heptatorch-work/20261210-96be4b2d/default-runtime1445-integration-v1/actual-original35-complete16365-after-F64-12426-v1/native/references/generator-candidate', '--original-package-root', '/home/qq/heptatorch-work/20261210-96be4b2d/default-runtime1445-integration-v1/actual-original35-complete16365-after-F64-12426-v1/native/references/generator-original26', '--tool-build', '/home/qq/heptatorch-work/20261209-4aeb/successor-original35-entropy-tools-v1', '--stack-build', '/home/qq/heptatorch-cbbf7222-20261208/generator-prerequisites-v1/stack-build', '--expected-native-sha256', 'd346f0159c5be0b326bbc4a8ef9143f21caf40df87a2e2a22adc022f6271a78c', '--expected-tool-build-sha256', '9e6bbc97e6358d54e4e9e860bb9952e0379555cc10c4509deb93443f885e9208', '--group', 'native11', '--output', '/home/qq/heptatorch-work/20261210-96be4b2d/default-runtime1445-generator-reference-tmpdir-repair-v2/native11-selected-continuation-v1/original']
 need(cfg['argv']==expected_argv,'exact original selected argv with only declared producer/output selection')
 OUT.mkdir();put(OUT/'continuation-config.json',cfgraw);put(OUT/'previous-SOURCE-authority.json',js(source))
 execution=OUT/'execution';execution.mkdir()
 result=dict(schema='heptatorch.default1445.generator131.original-numerical-continuation.v1',status='RUNNING',source_job='1a26ecd17f0-10ced-12e13',source_sha256='a888d4c66207dda86a25d742fce803eff28ac0c2c89932825113d881b76fab08',native_sha256='d346f0159c5be0b326bbc4a8ef9143f21caf40df87a2e2a22adc022f6271a78c',original_failed_runner=cfg['prior_failed_runner'],original_budget_seconds=600,prior_failed_elapsed_seconds=prior['elapsed_seconds'],remaining_budget_seconds=580,numerical_case_denominator=11,other_original35_groups_restarted=False,source_PASS_transferred_to_numerical=False)
 failure=None
 try:
  lock_path=Path('/home/qq/heptatorch-work/20261209-4aeb/isolated-original35-1009-v1/strict-oracle.lock');need(lock_path.parent.is_dir(),'original exclusive oracle lock parent')
  with lock_path.open('a+b')as lock:
   fcntl.flock(lock,fcntl.LOCK_EX)
   receipt=process.execute(expected_argv,execution,580,cwd=P,mirror_stderr=False)
  result['execution']=receipt
  need(receipt['started']is True and receipt['exit_code']==0 and receipt['stdout_EOF']is True and receipt['stderr_EOF']is True and receipt['stderr_bytes']==0 and not receipt.get('timed_out')and not receipt.get('forced_cleanup')and not receipt.get('cleanup_errors')and not receipt.get('running_descendants_after_cleanup'),'selected original numerical child complete actual success')
  raw=read(OUT/'original/report.json');report=json.loads(raw)
  need(report['source_sha256']=='a888d4c66207dda86a25d742fce803eff28ac0c2c89932825113d881b76fab08'and report['native_sha256']=='d346f0159c5be0b326bbc4a8ef9143f21caf40df87a2e2a22adc022f6271a78c','same exact source and actual cold image')
  need(report['status']=='PASS_SELECTED_GROUP_ONLY'and report['selected_group']=='native11'and report['cases']==11 and set(report['groups'])=={'native11'}and report['all_inputs_unchanged']and report['native_executed']is True and report['Torch_executed']is False,'exact selected11 numerical success; no rerun of original24/59/37')
  group=report['groups']['native11'];need(group['status']=='PASS'and group['cases']==11 and group['frames']==1715 and group['exact_output_values']==121611 and group['full_rng_state_checks']==471 and group['full_pool_failure_rollbacks']==72,'all original11 numerical/rollback denominators')
  result.update(status='PASS_SELECTED_ORIGINAL_GENERATOR11_NATIVE',actual_report=dict(path=str(OUT/'original/report.json'),bytes=len(raw),sha256=sha(raw)),native_executed=report['native_executed'],Torch_executed=report['Torch_executed'],full_original35_qualification_claimed=False)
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
  put(OUT/'input-inventory.json',js({path:dict(bytes=len(raw),sha256=sha(raw),mode=mode)for path,(raw,mode)in WATCH.items()}))
  put(OUT/'report.json',js(result));print(json.dumps(result,sort_keys=True),flush=True)
 need(result['status']=='PASS_SELECTED_ORIGINAL_GENERATOR11_NATIVE','selected numerical continuation failed; original evidence retained')
if __name__=='__main__':main()
