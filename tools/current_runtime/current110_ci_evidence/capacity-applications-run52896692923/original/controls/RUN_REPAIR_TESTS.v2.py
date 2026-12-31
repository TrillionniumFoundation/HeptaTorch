#!/usr/bin/env python3
"""Bounded local execution and exact stream custody for the complete test suite."""
import hashlib,json,os,resource,signal,subprocess,sys,time
from pathlib import Path
ROOT=Path('/workspace/heptatorch-precision-capacity-sgd-failure-v1')
FIXTURE=Path('/dev/shm/heptatorch-precision-capacity-sgd-failure-v1/test-repo')
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def limits():
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824))
def main():
 output=ROOT/'local-check-v2';output.mkdir(exist_ok=False)
 test=FIXTURE/'tests/current110_capacity_apps/test_applications.py'
 argv=[sys.executable,'-I','-S','-B',str(test),'--repo',str(FIXTURE),'--output',str(output/'REPORT.json')]
 start=time.monotonic_ns();usage=resource.getrusage(resource.RUSAGE_CHILDREN);timeout=False
 with (output/'stdout.log').open('xb')as stdout,(output/'stderr.log').open('xb')as stderr:
  p=subprocess.Popen(argv,cwd='/tmp',stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,start_new_session=True,preexec_fn=limits)
  try:code=p.wait(timeout=90)
  except subprocess.TimeoutExpired:
   timeout=True;os.killpg(p.pid,signal.SIGKILL);code=p.wait()
 after=resource.getrusage(resource.RUSAGE_CHILDREN)
 report=dict(schema='r56.capacity-sgd-repair.actual-local-test-process.v1',argv=argv,cwd='/tmp',returncode=code,timed_out=timeout,elapsed_ns=time.monotonic_ns()-start,cpu_seconds=after.ru_utime+after.ru_stime-usage.ru_utime-usage.ru_stime,maxrss_kib=after.ru_maxrss,test_source=pin(test.read_bytes()),wrapper=pin(Path(__file__).read_bytes()),stdout=pin((output/'stdout.log').read_bytes()),stderr=pin((output/'stderr.log').read_bytes()),local_only_limits=dict(cpu_seconds=60,wall_seconds=90,process_address_space_bytes=1073741824),native_executed=False,systemd_executed=False,CI_qualification=None)
 (output/'PROCESS.json').write_bytes(enc(report));print(json.dumps(report,sort_keys=True))
 return 0 if code==0 and not timeout else 1
if __name__=='__main__':raise SystemExit(main())
