import json,sys,time,traceback
from pathlib import Path
base=Path('/data/heptatorch-26f138-rankn-f64math2449-v2');repo=base/'repository'
package=repo/'tests/rankn_f64_transcendental_v2';out=base/'execution-v2';out.mkdir(exist_ok=False)
sys.path.insert(0,str(package));import binding
inputs=binding.Inputs();binding.bind_sources(repo,inputs)
process=binding.module(repo/'tests/current_runtime_process.py','rankn_math_original_execution_process',inputs)
result=dict(schema='heptatorch.rankn-f64-math2449.actual-pipeline.v2',status='FAIL_INCOMPLETE',stages=[],full_pytorch_rewrite_complete=False,predecessor_launch=dict(job_id='1a27f14b830-10ced-2145f',state='retired_unobserved',historical_execution_outcome='unknown',new_separate_output=True))
def stage(name,args):
 directory=out/'processes'/name;directory.mkdir(parents=True)
 argv=[str(x) for x in args];binding.save(directory/'request.json',dict(argv=argv,cwd=str(repo),timeout_seconds=1800))
 receipt=process.execute(argv,directory,1800,cwd=repo);binding.save(directory/'process.json',receipt)
 for filename in ('request.json','runner.json','process.json'):inputs.bind(directory/filename)
 binding.need(json.loads(inputs.bind(directory/'runner.json'))==receipt,'whole actual supervised record')
 for channel in ('stdout','stderr'):
  raw=inputs.bind(directory/('runner.'+channel),receipt[channel+'_sha256']);binding.need(len(raw)==receipt[channel+'_bytes'],'whole actual stream')
 binding.need(receipt['started'] and receipt['stdout_EOF'] and receipt['stderr_EOF'] and receipt['stderr_bytes']==0 and not receipt['forced_cleanup'] and not receipt.get('timed_out') and not receipt.get('error') and not receipt.get('execution_error') and not receipt['cleanup_errors'] and not receipt['running_descendants_after_cleanup'] and not receipt['terminated_process_groups'],'actual process completed cleanly')
 result['stages'].append(dict(stage=name,receipt=receipt));print(json.dumps(dict(stage=name,exit_code=receipt['exit_code'],stdout_bytes=receipt['stdout_bytes'])),flush=True)
 return receipt
try:
 start=time.monotonic();reference=base/'reference-v1/report.json';print(json.dumps(dict(stage='waiting-existing-actual-reference')),flush=True)
 while not reference.is_file():
  binding.need(time.monotonic()-start<1800,'bounded prerequisite wait');time.sleep(1)
 ref=json.loads(inputs.bind(reference));binding.need(ref['status']=='PASS_COMPLETE_PRIVATE_ACTUAL_RANKN_F64_MATH285_REFERENCE','all actual285 reference and complete private custody')
 result['reference_wait_seconds']=time.monotonic()-start;result['reference_report']=binding.identity(reference.read_bytes())
 native=stage('native',[sys.executable,'-I','-S','-B',package/'native.py','--repository',repo,'--build-report',Path('/data/heptatorch-26f138-rankn-f64trans2449-candidate01/paired-v1/report.json'),'--source-package',Path('/data/heptatorch-26f138-rankn-f64trans2449-candidate01/source/tools/current_runtime/rankn_transcendental_f64_v1'),'--reference-suite',base/'reference-v1','--baseline-binary',Path('/data/heptatorch-26f138-f64trans2448-candidate01/paired-v1/native-first/heptatorch'),'--output',out/'native'])
 report=json.loads(inputs.bind(out/'native/report.json'))
 if report.get('cases')==285:
  pure=stage('pure',[sys.executable,'-I','-S','-B',package/'read.py','--records',out/'native','--output',out/'pure'])
  observed=json.loads(inputs.bind(out/'pure/report.json'))
  result.update(native_report=binding.identity((out/'native/report.json').read_bytes()),pure_report=binding.identity((out/'pure/report.json').read_bytes()),native_status=report['status'],pure_status=observed['status'],counts=report.get('counts'),constructor_boundaries=report.get('constructor_boundaries'))
  binding.need(report['admitted_cases']==285 and report['operations']==1995 and report['new_math_calls']==1140 and report['legacy_calls']==855 and report['constructor_boundaries']==[],'all285 complete seven-action cases; no excluded constructor')
  if native['exit_code']==0 and pure['exit_code']==0 and observed.get('admitted_numerical_qualified') is True:result['status']='PASS_COMPLETE_ALL285_RANKN_F64_MATH_AND_PHYSICAL_REPLAY'
  else:result['status']='OPEN_WITH_ORIGINAL_FAILURES'
 else:
  result.update(status='OPEN_INCOMPLETE_NATIVE',native_report=binding.identity((out/'native/report.json').read_bytes()),native_status=report['status'],native_error=report.get('error'),pure_not_started_reason='Original native report did not complete the285-case census')
except BaseException as e:result.update(status='FAIL',error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
finally:
 try:inputs.recheck();result['all_inputs_unchanged']=True
 except BaseException as e:result.update(status='FAIL',input_error=repr(e))
 result['inputs']=inputs.records;binding.save(out/'report.json',result)
print(json.dumps({k:result.get(k) for k in ('status','native_status','pure_status','counts','error','native_error')}),flush=True)
raise SystemExit(0 if result['status']=='PASS_COMPLETE_ALL285_RANKN_F64_MATH_AND_PHYSICAL_REPLAY' else 2)
