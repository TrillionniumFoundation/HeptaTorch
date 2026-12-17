#!/usr/bin/env python3
"""Actual operator-host2743 paired cold and original normal4 with bounded archive restoration."""
import hashlib,importlib.util,json,os,platform,sys,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parent
REPO=ROOT/'repository'
def pin(path):
 h=hashlib.sha256();count=0
 with Path(path).open('rb') as f:
  while raw:=f.read(1<<20):count+=len(raw);h.update(raw)
 return dict(bytes=count,sha256=h.hexdigest())
def save(path,value):
 with Path(path).open('x') as f:json.dump(value,f,sort_keys=True,indent=2,allow_nan=False);f.write('\n')
def need(value,message):
 if not value:raise AssertionError(message)
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'actual -I-S-B')
 output=ROOT/'actual'
 output.mkdir(exist_ok=False)
 expected={}
 for name in ('root_native2743_inputs31','root_normal4_basis31','root_native2743_driver31','root_streamed_normal4_inputs33','root_operator34_desktop_sources'):
  data=json.loads((ROOT/(name+'-readback.json')).read_bytes())
  for row in data['files']:
   path=REPO/row['path'];identity=pin(path)
   need(identity=={k:row[k] for k in ('bytes','sha256')},'whole actual input before execution')
   need((path.stat().st_mode&0o777)==0o644,'materialized source mode')
   expected[str(path)]=identity
 driver=REPO/'tests/fixed_torch_ci_v2/basis-process.py'
 need(pin(driver)==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'whole original pidfd driver')
 spec=importlib.util.spec_from_file_location('root_actual_original_pidfd',driver)
 process=importlib.util.module_from_spec(spec);spec.loader.exec_module(process)
 report=dict(schema='heptatorch.root.actual2743.paired-cold-normal4.v3-streamed-desktop',status='RUNNING',execution_surface='configured-operator-desktop',github_actions_run_claimed=False,actual_python=sys.version,actual_python_path=sys.executable,actual_platform=platform.platform(),actual_machine=platform.machine(),actual_controller=pin(__file__),input_sources=expected,stages=[],native_numerical_qualified=False,full_pytorch_rewrite_complete=False)
 def execute(label,argv):
  directory=output/label;directory.mkdir()
  argv=[str(v) for v in argv]
  intent=dict(argv=argv,cwd=str(REPO),timeout_seconds=1800)
  save(directory/'request-intent.json',intent)
  receipt=process.execute(argv,directory,1800,cwd=REPO,mirror_stderr=False)
  need(json.loads((directory/'runner.json').read_bytes())==receipt,'complete original receipt')
  for channel in ('stdout','stderr'):
   need(pin(directory/('runner.'+channel))==dict(bytes=receipt[channel+'_bytes'],sha256=receipt[channel+'_sha256']),'complete actual stream')
  report['stages'].append(dict(name=label,intent=intent,receipt=receipt))
  save(output/(label+'-checkpoint.json'),report)
  need(receipt['started'] and receipt['exit_code']==0 and receipt['stdout_EOF'] and receipt['stderr_EOF'],'actual child success and bothEOF')
  need(receipt['stderr_bytes']==0 and not receipt['forced_cleanup'] and not receipt.get('timed_out') and not receipt.get('error') and not receipt.get('execution_error') and not receipt['cleanup_errors'] and not receipt['terminated_process_groups'] and not receipt['running_descendants_after_cleanup'],'clean original process completion')
  print(json.dumps(dict(stage=label,status='PASS_ACTUAL_CHILD_AND_BOTH_EOF',pid=receipt['pid'],elapsed_seconds=receipt['elapsed_seconds'])),flush=True)
 try:
  execute('restore-parent2732',[sys.executable,'-I','-S','-B',REPO/'artifacts/current_runtime/typed_clone2732_v1/restore.py','--output',ROOT/'parent2732'])
  execute('paired-cold2743',[sys.executable,'-I','-S','-B',REPO/'tools/current_runtime/typed_clone_view_v3/ci-runner.py','--capsule',ROOT/'parent2732','--output',ROOT/'new2743'])
  cold=json.loads((ROOT/'new2743/report.json').read_bytes())
  need(cold['status']=='PASS_TYPED_CLONE_OF_VIEW2743_SOURCE_AND_PAIRED_COLD_ONLY' and cold['native_processes']==108 and cold['products_each']==166,'whole actual paired build')
  execute('restore-normal4-basis',[sys.executable,'-I','-S','-B',REPO/'tests/typed_clone_view2743_normal4_desktop_v1/streamed-restore-data.py','--package',REPO/'reports/native_typed_clone2732_normal4_cloud_complete_v1','--output',ROOT/'normal4-basis-restored'])
  execute('native-normal4-and-complete-pure',[sys.executable,'-I','-S','-B',REPO/'tests/typed_clone_view2743_normal4_desktop_v1/ci-runner.py','--repository',REPO,'--paired',ROOT/'new2743/paired','--parent-capsule',ROOT/'parent2732','--basis-restored',ROOT/'normal4-basis-restored','--output',ROOT/'functional'])
  report['functional_report']=pin(ROOT/'functional/report.json')
  report['functional_summary']=json.loads((ROOT/'functional/report.json').read_bytes())
  for path,identity in expected.items():need(pin(path)==identity,'all input bytes unchanged after every stage')
  report.update(status='PASS_ACTUAL2743_COLD_AND_ORIGINAL_NORMAL4_COMPLETE_PURE',native_numerical_qualified=True,input_sources_unchanged=True,cold_report=pin(ROOT/'new2743/report.json'),actual_HIA=cold['source'],actual_ELF=cold['native'])
 except BaseException as error:
  report.update(status='FAIL_ACTUAL2743_COLD_OR_NORMAL4',error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
 save(output/'report.json',report)
 print(json.dumps({k:report.get(k) for k in ('status','native_numerical_qualified','actual_HIA','actual_ELF','error')},sort_keys=True),flush=True)
 return 0 if report['status']=='PASS_ACTUAL2743_COLD_AND_ORIGINAL_NORMAL4_COMPLETE_PURE' else 1
if __name__=='__main__':raise SystemExit(main())

