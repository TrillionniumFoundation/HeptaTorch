#!/usr/bin/env python3
"""One new bounded source-only generation; preserve full real pipes and wait."""
import hashlib,json,os,resource,signal,subprocess,sys,time
from pathlib import Path
R=Path(__file__).resolve().parent
O=R/'construction-process-v1'
W=R/'COMPOSE_COMPLETE113_CLIENT16.v1.py'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def put(p,v):
 b=v if isinstance(v,bytes)else(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
 with p.open('xb')as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
 return pin(b)
def low():
 os.nice(max(0,19-os.nice(0)));resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
def main():
 assert not O.exists();O.mkdir();raw=W.read_bytes();argv=[sys.executable,'-I','-S','-B',str(W),'--request',str(R/'REQUEST.v1.json'),'--output',"/tmp/heptatorch-owner-a79-polynomial-composition-v1/result"]
 put(O/'REQUEST.json',dict(schema='heptatorch.a79-polynomial.composition.request.v2',argv=argv,worker=pin(raw),limits=dict(CPU=60,wall=90,outer=95,AS=2147483648,nice=19),native_model_reference_executed=False))
 start=time.monotonic();before=resource.getrusage(resource.RUSAGE_CHILDREN);p=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,preexec_fn=low,start_new_session=True);timeout=False
 try:stdout,stderr=p.communicate(timeout=95)
 except subprocess.TimeoutExpired:
  timeout=True
  try:os.killpg(p.pid,signal.SIGKILL)
  except ProcessLookupError:pass
  stdout,stderr=p.communicate(timeout=10)
 after=resource.getrusage(resource.RUSAGE_CHILDREN);cpu=after.ru_utime+after.ru_stime-before.ru_utime-before.ru_stime
 try:os.killpg(p.pid,0);absent=False
 except ProcessLookupError:absent=True
 t=dict(schema='heptatorch.a79-polynomial.composition.terminal.v2',exit_code=p.returncode,pid=p.pid,wait_returned=True,stdout_EOF=True,stderr_EOF=True,stdout=put(O/'stdout.bin',stdout),stderr=put(O/'stderr.bin',stderr),CPU_seconds=cpu,wall_seconds=time.monotonic()-start,maxrss_KiB=after.ru_maxrss,timed_out=timeout,process_group_absent=absent,limits=dict(CPU=60,wall=90,outer=95,AS=2147483648,nice=19),hard_cgroup_qualification=False,native_VM_Torch_executed=False,worker_after_equal=W.read_bytes()==raw)
 t['status']='PASS_SOURCE_ONLY'if p.returncode==0 and not timeout and absent and not stderr and cpu<=60 and t['wall_seconds']<=90 and t['worker_after_equal']else'FAIL'
 put(O/'TERMINAL.json',t);print(json.dumps(t,sort_keys=True),flush=True);return 0 if t['status'].startswith('PASS')else 1
if __name__=='__main__':raise SystemExit(main())
