#!/usr/bin/env python3
"""One new bounded evidence-reader process; does not replay a native session."""
import hashlib,json,os,resource,signal,subprocess,sys,time,traceback
from pathlib import Path
R=Path(__file__).resolve().parent
CONTROL=(9958,'19ee8c0ac92a2e050fb3703eb806947c4f2059814e7a4f1b6e7addc871b10b23')
def pin(b):
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def put(p,b):
 with p.open('xb')as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
def main():
 out=R/'readonly-process-v1';out.mkdir(exist_ok=False);p=None;stdout=stderr=b'';start=time.monotonic();before=resource.getrusage(resource.RUSAGE_CHILDREN)
 report=dict(status='FAIL',new_Torch_HIA_native_execution=False,retry_count=0,hard_cgroup_qualification=False,child_limits=dict(CPU=10,alarm=15,AS=268435456),outer_wall_limit=20)
 try:
  script=R/'READ_COMPLETE_EIGHT_READONLY.v1.py';body=script.read_bytes();assert(len(body),pin(body)['sha256'])==CONTROL
  argv=[sys.executable,'-I','-S','-B',str(script)];p=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
  report.update(argv=argv,pid=p.pid,control=pin(body))
  stdout,stderr=p.communicate(timeout=20);assert p.poll()is not None
  report.update(exit_code=p.returncode,child_reaped=True,stdout_EOF=True,stderr_EOF=True,whole_control_after_equal=script.read_bytes()==body)
  rb=(R/'readonly-audit-v1/REPORT.json').read_bytes();rr=json.loads(rb);report['reader_report']=pin(rb);report['reader_status']=rr['status']
  after=resource.getrusage(resource.RUSAGE_CHILDREN);cpu=after.ru_utime+after.ru_stime-before.ru_utime-before.ru_stime;wall=time.monotonic()-start
  report.update(actual_child_CPU_seconds=cpu,wall_seconds=wall)
  assert p.returncode==0 and stderr==b'' and report['whole_control_after_equal'] and cpu<=10 and wall<=20 and rr['CPU_seconds']<=10 and rr['wall_seconds']<=15
  assert rr['status']=='PASS_COMPLETE_ORIGINAL81_VALUES_AND_ALL_COMMAND_EOF_READBACK'
  report['status']='PASS_COMPLETE_READONLY_AUDIT_AND_REAL_PIPE_TERMINAL'
 except BaseException as e:
  report['failure']=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
  if p is not None and p.poll()is None:
   try:os.killpg(p.pid,signal.SIGKILL)
   except ProcessLookupError:pass
   try:stdout,stderr=p.communicate(timeout=2);report.update(exit_code=p.returncode,child_reaped=True,stdout_EOF=True,stderr_EOF=True)
   except BaseException as cleanup:report['cleanup_error']=repr(cleanup)
 finally:
  put(out/'stdout.original.log',stdout);put(out/'stderr.original.log',stderr);report['stdout']=pin(stdout);report['stderr']=pin(stderr);report['wall_seconds']=time.monotonic()-start
  put(out/'TERMINAL.json',(json.dumps(report,indent=2,sort_keys=True,allow_nan=False)+'\n').encode())
  print(json.dumps(report,sort_keys=True),flush=True)
 return 0 if report['status'].startswith('PASS_')else 1
if __name__=='__main__':raise SystemExit(main())
