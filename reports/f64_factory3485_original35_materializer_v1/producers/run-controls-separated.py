"""Two source-only stages, one unchanged300-second total control budget."""
import gzip,hashlib,json,os,pathlib,resource,signal,subprocess,sys,time
root=pathlib.Path('/dev/shm/heptatorch-original35-materializer-source-controls-c10d-v2')
repository=root/'repository';out=root/'execution';out.mkdir(exist_ok=False)
source='/tmp/heptatorch-f64-factory3485-argument-c10d-v1/candidate-v2/aggregate3485-argument-rank.hepta'
canonical='/tmp/heptatorch-f64-factory3485-canonical800-c10d-v39/original/tools/current_runtime/source/runtime.hepta'
common=['--repository',str(repository),'--source',source,'--canonical',canonical]
tool=repository/'tests/f64_factory3485_original35_materializer_v1'
commands=[([sys.executable,'-I','-S','-B',str(tool/'controls.py'),*common,'--output',str(out/'phase-one')],out/'phase-one'),
 ([sys.executable,'-I','-S','-B',str(tool/'replay_generated.py'),*common,'--phase-one',str(out/'phase-one/report.json'),'--output',str(out/'phase-two')],out/'phase-two')]
request={'commands':[args for args,_ in commands],'total_timeout_seconds':300,'native':False,'Torch':False,'synthetic_profile':False}
(out/'request.json').write_text(json.dumps(request,sort_keys=True,indent=2)+'\n')
started=time.monotonic();terminals=[]
def sha(b):return hashlib.sha256(b).hexdigest()
for index,(args,result) in enumerate(commands):
 prefix=out/f'process-{index:02d}';stdout=prefix.with_suffix('.stdout');stderr=prefix.with_suffix('.stderr');timed=False
 begin=time.monotonic();remaining=300-(begin-started)
 if remaining<=0:raise TimeoutError('original300-second combined source-control budget')
 with stdout.open('xb')as so,stderr.open('xb')as se:
  process=subprocess.Popen(args,cwd=root,stdout=so,stderr=se,start_new_session=True)
  try:code=process.wait(timeout=remaining)
  except subprocess.TimeoutExpired:
   timed=True;os.killpg(process.pid,signal.SIGKILL);code=process.wait()
 terminal={'argv':args,'returncode':code,'timed_out':timed,'seconds':time.monotonic()-begin,
  'stdout_eof':True,'stderr_eof':True,'stdout':{'bytes':stdout.stat().st_size,'sha256':sha(stdout.read_bytes())},
  'stderr':{'bytes':stderr.stat().st_size,'sha256':sha(stderr.read_bytes())},
  'max_child_rss_kib':resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss}
 prefix.with_suffix('.terminal.json').write_text(json.dumps(terminal,sort_keys=True,indent=2)+'\n');terminals.append(terminal)
 print(json.dumps({'phase':index,'returncode':code,'timed_out':timed,'seconds':terminal['seconds']},sort_keys=True),flush=True)
 if code or timed or stderr.stat().st_size:
  (out/'failed-terminal.json').write_text(json.dumps({'status':'FAIL_SOURCE_CONTROLS','terminals':terminals},sort_keys=True,indent=2)+'\n')
  sys.exit(code if code>0 else 1)
first=json.loads((out/'phase-one/report.json').read_bytes());second=json.loads((out/'phase-two/report.json').read_bytes())
assert first['status']=='PASS_MATERIALIZER_SOURCE_PHASE_ONE_ONLY'
assert second['status']=='PASS_ACTUAL_GENERATED_ROUTE_SOURCE_ONLY'
assert first['hook']==second['hook'] and first['rejected_controls']==22 and len(second['refusals'])==1
assert first['actual_twelve_domain_source_entry_executions']==second['actual_domain_runs']==1
assert second['phase_one_sha256']==sha((out/'phase-one/report.json').read_bytes())
assert first['all_inputs_before']==first['all_inputs_after']
assert second['all_inputs_before']==second['all_inputs_after']
assert all(second['all_inputs_before'][p]==r for p,r in first['all_inputs_after'].items())
full=[]
for row in (first['full_source_certificate'],second['complete_generated_source_result']):
 path=pathlib.Path(row['path']);assert path.stat().st_size==row['bytes'] and sha(path.read_bytes())==row['sha256']
 digest=hashlib.sha256();length=0
 with gzip.open(path,'rb')as stream:
  while data:=stream.read(1024*1024):digest.update(data);length+=len(data)
 assert length==row['expanded_bytes'] and digest.hexdigest()==row['expanded_sha256'];full.append(row)
result={'schema':'heptatorch.final3485.materializer-complete-source-controls.v2',
 'status':'PASS_MATERIALIZER_SOURCE_BRIDGE_AND_REFUSAL_CONTROLS_ONLY','actual_twelve_domain_executions':2,
 'complete_domains_per_execution':12,'rejected_controls':23,'whole_prepare_inverse_edits':first['whole_prepare_inverse_edits'],
 'whole_command_inverse_edits':first['whole_command_inverse_edits'],'full_source_results':full,
 'phase_one':{'bytes':(out/'phase-one/report.json').stat().st_size,'sha256':sha((out/'phase-one/report.json').read_bytes())},
 'phase_two':{'bytes':(out/'phase-two/report.json').stat().st_size,'sha256':sha((out/'phase-two/report.json').read_bytes())},
 'terminals':terminals,'total_seconds':time.monotonic()-started,'combined_timeout_seconds':300,
 'compiler_executed':False,'native_executed':False,'Torch_executed':False,'synthetic_profile_used_as_admission':False,
 'original206_materialized':False,'original221_materialized':False,'actual_cold_profile_admitted':False,
 'original33_source_gates_passed':False,'full_original35_qualified':False,'original35_groups':35,'original35_cases':16365,
 'f64_cases':1124,'f64_sessions':1175,'previous_monolithic_control_returncode':-9,'previous_failure_reclassified':False}
raw=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode();(out/'report.json').write_bytes(raw)
assert (out/'report.json').read_bytes()==raw
print(json.dumps({'status':result['status'],'actual_domain_runs':2,'rejected_controls':23,'seconds':result['total_seconds']},sort_keys=True))
