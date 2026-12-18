#!/usr/bin/env python3
"""Bind the whole original2939 cold build around one finite native run."""
import argparse,hashlib,importlib.util,json,os,signal,subprocess,sys,time,traceback
from pathlib import Path
BINDER_SHA='5c6726acf0d4be472c86ac06f08357dad34b26dfd6a6984908cf4a9b0e688b90'
NATIVE_SHA='736f11b233c93b9f93bb69a897945661a581bc5fbda7a3fa5e91ced80b3c4b2b'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(p):
 p=Path(p)
 with p.open('rb')as f:return dict(bytes=p.stat().st_size,sha256=hashlib.file_digest(f,'sha256').hexdigest())
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for name in('fixture','cold','binder','output'):p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--population',choices=('debug24','full348'),required=True);a=p.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,'isolated flags')
 a.output.mkdir(parents=True,exist_ok=False);source=a.fixture.resolve(strict=True);cold=a.cold.resolve(strict=True);binder=a.binder.resolve(strict=True);binary=cold/'native/heptatorch'
 request=dict(population=a.population,fixture=str(source),cold=str(cold),binder=str(binder),binary=str(binary),output=str(a.output),argv=[sys.executable,'-I','-S','-B',str(source),'--population',a.population,'--binary',str(binary),'--output',str(a.output/'actual')],child_timeout_seconds=1200 if a.population=='debug24'else 3600)
 save(a.output/'request.json',request);status='FAIL_BEFORE_NATIVE';child=None;begin=time.monotonic()
 try:
  free=os.statvfs(a.output).f_bavail*os.statvfs(a.output).f_frsize
  need(free>=20*(1<<30),'retain twenty GiB output filesystem floor')
  need(pin(binder)==dict(bytes=9886,sha256=BINDER_SHA)and pin(binary)==dict(bytes=11128832,sha256=NATIVE_SHA),'whole exact binder and native')
  spec=importlib.util.spec_from_file_location('empty348_complete_original_cold_binder',binder);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
  before=m.bind(cold/'build.json',binary);need(before['status']=='PASS_COMPLETE_TYPED_VIEW_PUBLIC2939_BUILD_BINDING','entire cold binding before')
  save(a.output/'binding-before.json',before)
  status='FAIL_NATIVE_OR_POST_BINDING';timed_out=False
  with (a.output/'stdout').open('xb')as stdout,(a.output/'stderr').open('xb')as stderr:
   child=subprocess.Popen(request['argv'],stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,process_group=0)
   try:child.wait(timeout=request['child_timeout_seconds'])
   except subprocess.TimeoutExpired:
    timed_out=True
    try:os.killpg(child.pid,signal.SIGKILL)
    except ProcessLookupError:pass
    child.wait()
  terminal=dict(argv=request['argv'],exit_code=child.returncode,stdout_EOF=True,stderr_EOF=True,stdout=pin(a.output/'stdout'),stderr=pin(a.output/'stderr'),timed_out=timed_out)
  save(a.output/'terminal.json',terminal)
  after=m.bind(cold/'build.json',binary);save(a.output/'binding-after.json',after);need(after==before,'all complete build binding fields unchanged')
  need(pin(binder)==dict(bytes=9886,sha256=BINDER_SHA),'whole binder unchanged')
  report=json.loads((a.output/'actual/report.json').read_bytes());expected=24 if a.population=='debug24'else 348
  need(not timed_out and child.returncode==0 and terminal['stderr']['bytes']==0,'actual observer success and empty stderr')
  need(report['status']=='PASS_'+a.population.upper()+'_EXACT_REFERENCE_NATIVE_AND_COMPLETE_OWNER_LIFECYCLE'and report['cases']==report['planned_cases']==expected and not report['failures'],'entire fixed population succeeds')
  need(report['native']==dict(bytes=11128832,sha256=NATIVE_SHA)and report['Torch_executed']is False,'same actual native and no new Torch')
  status='PASS_BOUND_'+a.population.upper()+'_NATIVE_REFERENCE_GATE'
  result=dict(status=status,population=a.population,cases=expected,report=pin(a.output/'actual/report.json'),binding_before=pin(a.output/'binding-before.json'),binding_after=pin(a.output/'binding-after.json'),whole_binding_equal=True,native=pin(binary),original_request=request,terminal=terminal,Torch_executed=False,complete348_qualified=a.population=='full348',original876_or_joint35_qualification_granted=False)
 except BaseException as error:
  result=dict(status=status,error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc(),native_observer_exit=None if child is None else child.returncode,original_request=request,Torch_executed=False,complete348_qualified=False)
 result['elapsed_seconds']=time.monotonic()-begin;save(a.output/'report.json',result);print(json.dumps({k:result.get(k)for k in('status','cases','error')}),flush=True)
 return 0 if status.startswith('PASS_')else 1
if __name__=='__main__':raise SystemExit(main())
