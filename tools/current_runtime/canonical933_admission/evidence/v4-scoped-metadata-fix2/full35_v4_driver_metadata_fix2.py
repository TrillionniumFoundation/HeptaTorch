#!/usr/bin/env python3
"""Execute every original35 suite on the same frozen actual933 image."""
import ast,fcntl,hashlib,importlib.util,json,os,stat,sys,time,traceback
from pathlib import Path
B=Path('/home/qq/heptatorch-cbbf7222-20261208')
R=B/'canonical933-original35-v4/candidate'
BUILD=B/'native933-full32-preflight-v1/candidate/native'
COORD=B/'full35-coordination-v4'
OUT=B/'canonical933-original35-numeric-v4'
EXECUTION=COORD/'original35-execution'
SOURCE='54809adc2c64a2738d87da5aea8b1c25deceec8b8e5656641a28673a6c8e6b10'
IMAGE='955800948b326b5457cc9b2e2b30cbeaa5d136799a4bb669c6c0675462a02284'
BUILD_SHA='f66caa7e62d22c01b0e5cfeaf1dbbf36401ab939310b76b44fe3f84020c22df5'
PREFLIGHT_SHA='7d0e5e4e4841ede9886ce6b416ee331d885f2a17d8dd9c6108e7bc2a886dc561'
sha=lambda raw:hashlib.sha256(raw).hexdigest()

def need(ok,message):
 if not ok:raise ValueError(message)

def raw(path):
 path=Path(path).absolute()
 need(path.resolve(strict=True)==path and path.is_file() and not path.is_symlink(),'regular physical input: '+str(path))
 return path.read_bytes()

def save(path,value):
 with path.open('x') as out:out.write(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n')

def module(path,name):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m

def inventory(source):
 values={}
 for node in ast.parse(source).body:
  if isinstance(node,ast.Assign):
   for target in node.targets:
    if isinstance(target,ast.Name) and target.id in ('GROUPS','SUITE_TIMEOUT_SECONDS'):
     values[target.id]=ast.literal_eval(node.value)
 return values

def check():
 need(sys.flags.isolated and not sys.flags.optimize,'isolated enabled assertions')
 gate_raw=raw(B/'canonical933-source-preflight-v4/report.json')
 need(sha(gate_raw)==PREFLIGHT_SHA,'actual complete27 source report identity')
 gate=json.loads(gate_raw)
 need(gate['status']=='PASS_SOURCE_ADMISSION_ONLY' and gate['failures']==[]
  and len(gate['stages'])==27 and all(x['status']=='PASS_SOURCE_ADMISSION_ONLY' for x in gate['stages']),'all27 original source gates passed')
 for spelling,pin in gate['inputs'].items():
  path=Path(spelling);actual=raw(path)
  need(sha(actual)==pin['sha256'] and len(actual)==pin['bytes']
   and stat.S_IMODE(path.stat().st_mode)==pin['mode'],'source gate input unchanged: '+spelling)
 half_raw=raw(B/'canonical933-semantic-preflight-v4-metadata-fix2/report.json');half=json.loads(half_raw)
 need(half['status']=='PASS_SCOPED_SEMANTIC_PREFLIGHT' and half['failures']==[]
  and half['complete_physical_replay'] is True and half['original_entry_requests']==239
  and half['original_neg_control_slots']==46 and half['new_explicit_successes']==16
  and half['actual_added_native_frames']==264 and half['all_inputs_unchanged'] is True,'actual complete239 and46 scoped controls')
 f64_dir=B/'canonical933-f64-view-v3'
 f64_raw=raw(f64_dir/'report.json');f64=json.loads(f64_raw)
 physical_raw=raw(f64_dir/'physical-qualification.json');physical=json.loads(physical_raw)
 need(f64['status']=='PASS_NATIVE_F64_VIEW' and f64['failures']==[] and f64['cases']==1124
  and f64['native_sessions']==1175 and len(f64['results'])==1175
  and all(x['status']=='PASS' for x in f64['results'])
  and f64['native_executed'] is f64['Torch_executed'] is f64['strict_reference_qualified'] is True
  and f64['all_inputs_unchanged'] is True,'complete1124/1175 real same-run execution')
 need(physical['status']=='PASS_PHYSICAL_F64_VIEW' and physical['cases']==1124
  and physical['native_sessions']==1175 and physical['complete_raw_physical_replay'] is True
  and physical['native_executed_by_qualifier'] is physical['Torch_executed_by_qualifier'] is False,'original independent complete raw physical replay')
 for report in (half,f64,physical):
  need(report['source_sha256']==SOURCE and report['native_sha256']==IMAGE
   and report['actual_build_sha256']==BUILD_SHA,'same actual933 source, image and17-object build')
 for name,job in [('half-metadata-fix2-public-terminal.json','1a2585131d8-e37d-1eeed'),('f64-public-terminal.json','1a258127059-e37d-1eab1')]:
  terminal=json.loads(raw(COORD/name))
  need(terminal['job_id']==job and terminal['state']=='succeeded' and terminal['exit_code']==0
   and terminal['output_complete'] is terminal['output_durable'] is True and terminal['timed_out'] is False,'authoritative prerequisite terminal and complete durable streams')
 need(sha(raw(BUILD/'build.json'))==BUILD_SHA and sha(raw(BUILD/'runtime.hepta'))==SOURCE
  and sha(raw(BUILD/'heptatorch'))==IMAGE,'unchanged actual cold native build')
 entry=raw(R/'tests/qualify_current_runtime.py');now=inventory(entry)
 original_pins=json.loads(raw(R/'tools/current_runtime/canonical933_admission/original-inputs.json'))
 config=json.loads(raw(R/'tools/current_runtime/canonical933_admission/run-config.json'))
 original=raw(Path(config['original_repository'])/'tests/qualify_current_runtime.py')
 need(sha(original)==original_pins['original_files']['tests/qualify_current_runtime.py'],'complete original coordinator identity')
 need(now==inventory(original),'all original groups and per-group timeouts unchanged')
 need(len(now['GROUPS'])==35 and len(set(now['GROUPS']))==35
  and set(now['GROUPS'])==set(now['SUITE_TIMEOUT_SECONDS'])
  and all(type(x)is int and x>0 for x in now['SUITE_TIMEOUT_SECONDS'].values()),'complete35 suite inventory')
 need(not OUT.exists(),'fresh full35 numerical output')
 return dict(source_preflight_sha256=sha(gate_raw),half_scoped_report_sha256=sha(half_raw),
  f64_native_report_sha256=sha(f64_raw),f64_physical_report_sha256=sha(physical_raw),
  required_groups=list(now['GROUPS']),original_suite_timeout_seconds=now['SUITE_TIMEOUT_SECONDS'],
  outer_supervisor_timeout_seconds=2*sum(now['SUITE_TIMEOUT_SECONDS'].values())+3600,
  launch_source_sha256=sha(raw(Path(__file__).resolve())),coordinator_sha256=sha(entry),
  original_coordinator_sha256=sha(original),original_supervisor_sha256=sha(raw(R/'tests/current_runtime_process.py')))

def main():
 os.umask(0o022);EXECUTION.mkdir(exist_ok=False)
 result=dict(schema='heptatorch.canonical933.complete-original35-launch.v1',status='FAIL',
  source_sha256=SOURCE,native_sha256=IMAGE,actual_build_sha256=BUILD_SHA,
  full_pytorch_rewrite_complete=False,prerequisites=None,oracle_wait_seconds=None)
 try:
  result['prerequisites']=check()
  argv=[str(B/'python312/python/bin/python3.12'),'-I','-S','-B',str(R/'tests/qualify_current_runtime.py'),
   '--build-directory',str(BUILD),'--torch-python',str(B/'strict-oracle-v1/bin/python'),
   '--tool-build',str(B/'generator-prerequisites-v1/current-entropy'),
   '--stack-build',str(B/'generator-prerequisites-v1/stack-build'),
   '--f64-view-directory',str(B/'canonical933-f64-view-v3'),'--output',str(OUT)]
  result.update(argv=argv,cwd=str(R),output=str(OUT),oracle_lock=str(B/'oracle.lock'),
   lock_wait_in_execution_deadline=False,original_per_suite_timeouts_unchanged=True)
  save(EXECUTION/'launch.json',result)
  print(json.dumps(dict(stage='waiting_for_oracle_lock',required_suites=35,required_cases=16365)),flush=True)
  started=time.monotonic()
  with (B/'oracle.lock').open('a+b') as held:
   fcntl.flock(held.fileno(),fcntl.LOCK_EX);result['oracle_wait_seconds']=time.monotonic()-started
   need(check()==result['prerequisites'],'all prerequisites unchanged after oracle lock wait')
   supervisor=module(R/'tests/current_runtime_process.py','original_complete35_process_supervisor')
   print(json.dumps(dict(stage='complete-original35',status='RUNNING',argv=argv,
    timeout_seconds=result['prerequisites']['outer_supervisor_timeout_seconds'])),flush=True)
   process=supervisor.execute(argv,EXECUTION,result['prerequisites']['outer_supervisor_timeout_seconds'],cwd=R,mirror_stderr=False)
   result['process']=process
  need(process['started'] and process['exit_code']==0 and process['stdout_EOF'] and process['stderr_EOF']
   and process['stderr_bytes']==0 and not process.get('timed_out') and not process.get('forced_cleanup')
   and not process.get('cleanup_errors') and not process.get('running_descendants_after_cleanup'),'complete original coordinator and process-tree lifetime')
  qualification_raw=raw(OUT/'qualification.json');q=json.loads(qualification_raw)
  need(q['status']=='PASS_CURRENT_RUNTIME_FOCUSED' and q['failures']==[]
   and q['all_suites_executed'] is q['all_inputs_unchanged'] is True
   and q['functions']==933 and q['units']==17 and q['source_sha256']==SOURCE and q['native_sha256']==IMAGE
   and q['actual_build_sha256']==BUILD_SHA and q['required_cases_total']==q['executed_cases_total']==16365
   and q['required_suites']==result['prerequisites']['required_groups']
   and [x['name'] for x in q['suites']]==q['required_suites']
   and all(x['status']=='PASS' and x['qualified'] is True for x in q['suites']),'all original35 groups and16365 cases genuinely passed')
  result.update(status='PASS_COMPLETE_ORIGINAL35_SCOPED',original_groups=35,original_cases=16365,
   qualification_bytes=len(qualification_raw),qualification_sha256=sha(qualification_raw))
 except BaseException as error:
  result['error']=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
 save(EXECUTION/'result.json',result)
 print(json.dumps({k:result.get(k) for k in ('status','original_groups','original_cases','qualification_sha256','error')},sort_keys=True),flush=True)
 return 0 if result['status']=='PASS_COMPLETE_ORIGINAL35_SCOPED' else 1

if __name__=='__main__':raise SystemExit(main())
