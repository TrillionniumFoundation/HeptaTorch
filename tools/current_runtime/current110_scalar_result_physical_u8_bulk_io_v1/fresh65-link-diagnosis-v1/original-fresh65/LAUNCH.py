"""Enforce the original600second diagnostic wall bound around one fresh65 worker."""
from pathlib import Path
import hashlib,json,os,resource,signal,subprocess,sys,time,traceback
ROOT=Path('/workspace/heptatorch-scalar-bulk-fresh65-v1');BASE=Path('/tmp/heptatorch-scalar-bulk-fresh65-v1')
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def main():
 worker=ROOT/'WORKER.py';raw=worker.read_bytes()
 assert pin(raw)=={'bytes':9335,'sha256':'cd6ba3923543d20e35f35546b17838f89abb689869acab6420678f80fac0f1d8'}
 resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30));resource.setrlimit(resource.RLIMIT_CPU,(600,600));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
 start=time.monotonic();argv=[sys.executable,'-I','-S','-B',str(worker)];out=BASE/'worker.stdout';err=BASE/'worker.stderr';timed_out=False
 with out.open('xb')as stdout,err.open('xb')as stderr:
  process=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,cwd=BASE,env={'PATH':''},start_new_session=True)
  try:code=process.wait(timeout=600)
  except subprocess.TimeoutExpired:
   timed_out=True;os.killpg(process.pid,signal.SIGKILL);code=process.wait()
 group_gone=False
 try:os.killpg(process.pid,0)
 except ProcessLookupError:group_gone=True
 result={'schema':'heptatorch.scalar-bulk-fresh65.actual-bounded-launch.v1','worker':{'path':str(worker),**pin(raw)},'argv':argv,'cwd':str(BASE),'env':{'PATH':''},'exit_code':code,'timed_out':timed_out,'elapsed_seconds':time.monotonic()-start,'complete_stdout':pin(out.read_bytes()),'complete_stderr':pin(err.read_bytes()),'stdout_path':str(out),'stderr_path':str(err),'worker_reaped':process.poll()is not None,'process_group_gone_observed':group_gone,'wall_seconds':600,'per_process_address_space_bytes':4<<30,'per_process_CPU_seconds':600,'aggregate_cgroup_verified':False,'formal_aggregate_qualification':None,'original65_native_children_recorded_by_worker':True,'new_diagnostic_execution':True,'native_or_CI_rerun':False}
 b=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
 with(ROOT/'LAUNCH_REPORT.json').open('xb')as f:f.write(b)
 print(json.dumps(result,sort_keys=True),flush=True)
 return 0 if code==0 and not timed_out and group_gone else 1
if __name__=='__main__':raise SystemExit(main())
