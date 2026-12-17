import hashlib,importlib.util,json,os,shutil,signal,subprocess,sys,time,traceback
from pathlib import Path
ROOT=Path('/dev/shm/heptatorch-zero2810-boundaries-c10d-v3')
BUILD=Path('/tmp/heptatorch-inline-order2810-c10d-v1/cold-v1')
PYTHON=Path('/workspace/scratch/d5c0a953b5f8/torch-reference/bin/python')
BINARY=BUILD/'native/heptatorch'
SOURCE='6a1c5ef34ed6717265e69d6f7826238bbfa2a7bf7fe78328dd9e20497360dfe4'
NATIVE='7731d30f06ad9986c12d6a95235b7e78e4e668f6c795ebdff537dfa11013fb3c'
REPO=Path('/tmp/heptatorch-2776-gates-c10d-v1/HeptaTorch')
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2)+'\n')
def census(directory):
 return {str(p.relative_to(directory)):dict(pin(p.read_bytes()),mode=p.stat().st_mode&0o7777) for p in sorted(directory.rglob('*')) if p.is_file()}
def load(path,name):
 before=path.read_bytes();spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);assert path.read_bytes()==before;return module
def run(label,argv,env=None):
 import resource,threading
 directory=ROOT/'processes'/label;directory.mkdir(parents=True,exist_ok=False)
 request=dict(argv=list(map(str,argv)),cwd=str(ROOT),environment_overrides=env or {},affinity=sorted(os.sched_getaffinity(0)),timeout_seconds=1200)
 save(directory/'request.json',request)
 start=time.monotonic();child=subprocess.Popen(request['argv'],cwd=ROOT,env=dict(os.environ,**request['environment_overrides']),stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True);timed=False
 stop=threading.Event();samples=[]
 def observe():
  with (directory/'rss-samples.jsonl').open('x') as stream:
   while not stop.is_set():
    try:
     status=Path('/proc')/str(child.pid)/'status'
     fields={}
     for line in status.read_text().splitlines():
      if line.startswith(('VmRSS:','VmHWM:','VmSize:')):
       key,value,*unused=line.split();fields[key.rstrip(':')]=int(value)
     mem={}
     for line in Path('/proc/meminfo').read_text().splitlines():
      if line.startswith(('MemFree:','MemAvailable:')):
       key,value,*unused=line.split();mem[key.rstrip(':')]=int(value)
     row=dict(elapsed_seconds=time.monotonic()-start,pid=child.pid,process_kib=fields,system_kib=mem)
     stream.write(json.dumps(row,sort_keys=True)+'\n');stream.flush();samples.append(row)
    except (FileNotFoundError,ProcessLookupError):
     break
    stop.wait(0.2)
 observer=threading.Thread(target=observe,daemon=True);observer.start()
 try:stdout,stderr=child.communicate(timeout=1200)
 except subprocess.TimeoutExpired:
  timed=True;os.killpg(child.pid,signal.SIGKILL);stdout,stderr=child.communicate(timeout=20)
 finally:
  stop.set();observer.join(timeout=2)
 (directory/'stdout').write_bytes(stdout);(directory/'stderr').write_bytes(stderr)
 terminal=dict(request=request,pid=child.pid,exit_code=child.returncode,stdout_EOF=True,stderr_EOF=True,timed_out=timed,elapsed_seconds=time.monotonic()-start,stdout=pin(stdout),stderr=pin(stderr),
  actual_resource_samples=len(samples),max_sampled_RSS_kib=max((x['process_kib'].get('VmRSS',0) for x in samples),default=0),
  max_sampled_HWM_kib=max((x['process_kib'].get('VmHWM',0) for x in samples),default=0),
  cumulative_children_ru_maxrss_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
 save(directory/'terminal.json',terminal);print(json.dumps(dict(stage=label,terminal=terminal)),flush=True)
 return terminal
PROBE_ONLY=sys.argv[1:]==['--probe-case34']
assert not sys.argv[1:] or PROBE_ONLY
allowed=sorted(os.sched_getaffinity(0));os.sched_setaffinity(0,{allowed[0]})
save(ROOT/(('probe34-' if PROBE_ONLY else '')+'cpu-limit.json'),dict(original_allowed=allowed,selected=sorted(os.sched_getaffinity(0)),strict_one_cpu=True))
for relative in ['tools/current_runtime/linker_image16_v1/application_reader.py','tests/native_extensions_v3/cold_pair.py']:
 target=ROOT/'reader-repository'/relative;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(REPO/relative,target)
reader=load(ROOT/'reader-repository/tools/current_runtime/linker_image16_v1/application_reader.py','zero2803_original_full_artifact_reader')
reader.PROFILES['actual_zero2803_stress']=dict(functions=2810,units=54,prefix='hiavieworder2810',source=SOURCE,native=NATIVE,linker='63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68')
start=time.monotonic();processes=[]
try:
 cold_before=census(BUILD);save(ROOT/(('probe34-' if PROBE_ONLY else '')+'complete-cold-census-before.json'),cold_before)
 binding_before=reader.bind(BUILD/'native','actual_zero2803_stress');save(ROOT/(('probe34-' if PROBE_ONLY else '')+'complete-native-artifact-binding-before.json'),binding_before)
 top=json.loads((BUILD/'build.json').read_bytes());source_before=(BUILD/'aggregate.hepta').read_bytes();assert pin(source_before)['sha256']==SOURCE
 composer_path=Path(top['composer']['path']);composer=load(composer_path,'zero2803_actual_source_inverse')
 rebuilt,admission=composer.compose(Path(top['parent']['path']));assert rebuilt==source_before and admission==json.loads((BUILD/'source-admission.json').read_bytes())
 save(ROOT/(('probe34-' if PROBE_ONLY else '')+'actual-source-admission.json'),admission)
 for label,path in [('composer.py',composer_path),('basis-source-checker.py',composer_path.with_name('basis-source-checker.py')),('kernels.hepta',composer_path.with_name('kernels.hepta'))]:
  target=ROOT/'actual-producer'/label;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(path,target)
 producer_paths=[ROOT/'zero_axis40.py',ROOT/'run-stress.py',ROOT/'source-inverse.json',*sorted((ROOT/'source').glob('*')),*sorted((ROOT/'actual-producer').glob('*')),*sorted((ROOT/'reader-repository').rglob('*.py'))]
 sources_before={str(p):pin(p.read_bytes()) for p in producer_paths};save(ROOT/(('probe34-' if PROBE_ONLY else '')+'complete-producer-inputs-before.json'),sources_before)
 fixture=load(ROOT/'zero_axis40.py','boundary40_exact_fixture_source')
 all_cases=fixture.cases()
 def shard_argv(index):
  return [PYTHON,'-I','-B',ROOT/'zero_axis40.py','--mode','reference','--case-index',str(index),'--output',ROOT/'reference-shards'/f'{index:02d}']
 reference_environment={'ATEN_CPU_CAPABILITY':'avx2','OMP_NUM_THREADS':'1','MKL_NUM_THREADS':'1'}
 def validate_shard(index,terminal):
  expected_request=dict(argv=list(map(str,shard_argv(index))),cwd=str(ROOT),environment_overrides=reference_environment,affinity=sorted(os.sched_getaffinity(0)),timeout_seconds=1200)
  assert terminal['request']==expected_request
  assert terminal['exit_code']==0 and terminal['stdout_EOF'] and terminal['stderr_EOF'] and not terminal['timed_out'] and terminal['stderr']['bytes']==0
  report_path=ROOT/'reference-shards'/f'{index:02d}'/'report.json'
  raw=report_path.read_bytes();data=json.loads(raw)
  assert data['status']=='PASS_FRESH_PINNED_LOADED_TORCH_ZERO_AXIS40_REFERENCE_SHARD'
  assert data['cases']==1 and data['backward_calls']==3
  assert data['reference_selection']==dict(case_index=index,planned_population=40)
  assert data['source']==pin((ROOT/'zero_axis40.py').read_bytes())
  assert data['actual_Torch_executed'] and not data['native_executed']
  assert data['loaded_members_before']==data['loaded_members_after']
  assert [r['case'] for r in data['rows']]==[all_cases[index]]
  import gzip
  row_path=report_path.with_name('complete-reference-rows.jsonl.gz')
  with gzip.open(row_path,'rb') as stream:
   row_bytes=stream.read()
  assert row_bytes.endswith(b'\n') and json.loads(row_bytes)==data['rows'][0]
  assert data['complete_streamed_rows']==dict(cases=1,bytes=len(row_bytes),sha256=hashlib.sha256(row_bytes).hexdigest(),all_original_case_fields_retained=True)
  # Every complete collector report and its process streams remain independent originals.
  return data,row_bytes,dict(index=index,case_id=all_cases[index]['id'],report_path=str(report_path),report=pin(raw),row=pin(row_bytes),terminal_path=str(ROOT/'processes'/f'fresh-reference-{index:02d}'/'terminal.json'),terminal=pin((ROOT/'processes'/f'fresh-reference-{index:02d}'/'terminal.json').read_bytes()))
 if PROBE_ONLY:
  ref=run('fresh-reference-34',shard_argv(34),reference_environment);processes.append(ref)
  data,row_bytes,identity=validate_shard(34,ref)
  source_after={str(p):pin(p.read_bytes()) for p in producer_paths}
  assert source_after==sources_before
  save(ROOT/'probe34-complete-producer-inputs-after.json',source_after)
  save(ROOT/'probe34-result.json',dict(status='PASS_ONE_INDEPENDENT_FRESH_REFERENCE_CASE_ONLY',source=pin((ROOT/'zero_axis40.py').read_bytes()),case=all_cases[34],identity=identity,terminal=ref,cases=1,planned_cases=40,native_executed=False,full_population_pass=False,signal_reason_of_previous_attempts_proven=False))
  sys.exit(0)
 shard_metadata=[]
 uniform=None
 for index in [34]+[i for i in range(40) if i!=34]:
  if index==34:
   probe=json.loads((ROOT/'probe34-result.json').read_bytes())
   assert probe['status']=='PASS_ONE_INDEPENDENT_FRESH_REFERENCE_CASE_ONLY'
   ref=json.loads((ROOT/'processes/fresh-reference-34/terminal.json').read_bytes())
   assert ref==probe['terminal']
  else:
   ref=run(f'fresh-reference-{index:02d}',shard_argv(index),reference_environment)
  processes.append(ref)
  data,row_bytes,identity=validate_shard(index,ref)
  if index==34:assert identity==probe['identity']
  fields={key:data[key] for key in ('source','torch_version','torch_git','cpu_capability','threads','interop_threads','loaded_members_before','loaded_members_after','actual_Torch_executed','native_executed','complete_fixed_private_environment_verified','full_pytorch_rewrite_complete')}
  if uniform is None:uniform=fields
  else:assert fields==uniform
  shard_metadata.append(identity)
  save(ROOT/'reference-progress.json',dict(completed_cases=len(shard_metadata),planned_cases=40,last_case_index=index,completed_case_indexes=[x['index'] for x in shard_metadata]))
  del data,row_bytes
 shard_metadata.sort(key=lambda r:r['index'])
 assert [x['index'] for x in shard_metadata]==list(range(40))
 reference_root=ROOT/'reference';reference_root.mkdir(exist_ok=False)
 combined=dict(uniform,status='PASS_FRESH_PINNED_LOADED_TORCH_ZERO_AXIS40_REFERENCE',cases=40,backward_calls=120,independent_process_shards=shard_metadata,all_shard_complete_pinned_members_equal=True,source_selection=dict(exact_population=40,original_case_order=True,one_process_per_case=True),reused_same_attempt_complete_reference_probe=34)
 with (reference_root/'report.json').open('xb') as stream:
  header=json.dumps(combined,sort_keys=True,allow_nan=False).encode()
  stream.write(header[:-1]+b', "rows": [')
  for index,identity in enumerate(shard_metadata):
   ref=json.loads(Path(identity['terminal_path']).read_bytes())
   data,row_bytes,checked=validate_shard(index,ref)
   assert checked==identity
   if index:stream.write(b',')
   stream.write(row_bytes)
   del data,row_bytes
  stream.write(b']}\n')
 save(reference_root/'join-admission.json',dict(status='PASS_COMPLETE_FORTY_PINNED_REFERENCE_PROCESSES_JOINED',cases=40,backward_calls=120,reference=pin((reference_root/'report.json').read_bytes()),shards=shard_metadata,native_executed=False,all_original_reference_fields_retained=True))
 print(json.dumps(dict(stage='fresh-reference-complete',cases=40,backward_calls=120)),flush=True)
 numerical=run('native',[sys.executable,'-I','-S','-B',ROOT/'zero_axis40.py','--mode','native','--binary',BINARY,'--reference',ROOT/'reference/report.json','--output',ROOT/'native']);processes.append(numerical)
 binding_after=reader.bind(BUILD/'native','actual_zero2803_stress');save(ROOT/'complete-native-artifact-binding-after.json',binding_after)
 cold_after=census(BUILD);save(ROOT/'complete-cold-census-after.json',cold_after)
 sources_after={str(p):pin(p.read_bytes()) for p in producer_paths};save(ROOT/'complete-producer-inputs-after.json',sources_after)
 assert binding_before==binding_after and cold_before==cold_after and sources_before==sources_after
 actual=json.loads((ROOT/'native/report.json').read_bytes())
 report=dict(status='PASS_BOUNDED_ZERO_AXIS40_BOUNDARIES' if numerical['exit_code']==0 and not actual['failures'] else 'FAIL_BOUNDED_ZERO_AXIS40_BOUNDARIES',functions=2810,source_sha256=SOURCE,native_sha256=NATIVE,objects=54,complete_original_artifact_reader_before_after=True,whole_actual_source_recomposed=True,all_cold_artifact_files_and_sources_unchanged=True,actual_complete_cold_file_count=len(cold_before),processes=processes,native_report=pin((ROOT/'native/report.json').read_bytes()),cases=actual['cases'],planned_cases=actual['planned_cases'],failures=actual['failures'],frames=actual['frames'],owner_snapshots=actual['owner_snapshots'],owner_logical_bytes=actual['owner_logical_bytes'],strict_one_cpu=True,elapsed_seconds=time.monotonic()-start,qualification_transferred=False,complete_fixed_private_environment_verified=False,full_pytorch_rewrite_complete=False)
 save(ROOT/'report.json',report);print(json.dumps(report),flush=True)
 if report['status'].startswith('FAIL'):sys.exit(1)
except SystemExit:raise
except BaseException:
 save(ROOT/(('probe34-' if PROBE_ONLY else '')+'supervisor-failure.json'),dict(status='FAIL_STRESS_SUPERVISOR',traceback=traceback.format_exc(),completed_processes=processes));raise
