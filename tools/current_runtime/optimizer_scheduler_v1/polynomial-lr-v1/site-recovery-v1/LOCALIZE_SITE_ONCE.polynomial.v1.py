#!/usr/bin/env python3
"""One complete byte-copy to a new fixed Torch site; no reference execution."""
import hashlib,json,os,resource,signal,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
WORKER=Path('/workspace/library-files/heptatorch-execution-cp175/precision/fixed-torch215-localization-v1/LOCALIZE_FIXED_SITE.py')
WORKER_PIN=(8022, '70622f8fd083e87a6f1768a2943d73ebb507fc1747f3e4207917ace681c74019')
DEST=Path('/tmp/heptatorch-fixed-torch215-polynomial-local-v1')
OUT=ROOT/'site-localization-v1'
RESULT=Path('/tmp/heptatorch-fixed-torch215-polynomial-local-v1-result')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def put(p,v):
 b=v if isinstance(v,bytes)else(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
 with p.open('xb')as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
 return pin(b)
def limits():
 resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));os.nice(max(0,19-os.nice(0)))
def main():
 assert not OUT.exists()and not DEST.exists()and not RESULT.exists();OUT.mkdir()
 wb=WORKER.read_bytes();assert(len(wb),hashlib.sha256(wb).hexdigest())==WORKER_PIN
 argv=[sys.executable,'-I','-S','-B',str(WORKER),'--destination',str(DEST),'--output',str(RESULT)]
 request=dict(schema='heptatorch.polynomiallr.new-site-copy.request.v1',argv=argv,worker=pin(wb),limits=dict(CPU=90,wall=180,AS=268435456,nice=19),native_model_reference_executed=False,old_physical_identity_inherited=False)
 put(OUT/'REQUEST.json',request);start=time.monotonic();before=resource.getrusage(resource.RUSAGE_CHILDREN)
 process=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,preexec_fn=limits,start_new_session=True,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'})
 timeout=False
 try:stdout,stderr=process.communicate(timeout=180)
 except subprocess.TimeoutExpired:
  timeout=True
  try:os.killpg(process.pid,signal.SIGKILL)
  except ProcessLookupError:pass
  stdout,stderr=process.communicate(timeout=10)
 after=resource.getrusage(resource.RUSAGE_CHILDREN);cpu=after.ru_utime+after.ru_stime-before.ru_utime-before.ru_stime
 try:os.killpg(process.pid,0);absent=False
 except ProcessLookupError:absent=True
 final=dict(schema='heptatorch.polynomiallr.new-site-copy.terminal.v1',exit_code=process.returncode,pid=process.pid,wait_returned=True,stdout_EOF=True,stderr_EOF=True,stdout=put(OUT/'stdout.bin',stdout),stderr=put(OUT/'stderr.bin',stderr),CPU_seconds=cpu,wall_seconds=time.monotonic()-start,maxrss_KiB=after.ru_maxrss,timed_out=timeout,process_group_absent=absent,limits=request['limits'],hard_cgroup_qualification=False,reference_executed=False)
 if(RESULT/'REPORT.json').exists():
  raw=(RESULT/'REPORT.json').read_bytes();final['report']=put(OUT/'REPORT.json',raw);final['worker_status']=json.loads(raw)['status']
 final['worker_after_equal']=WORKER.read_bytes()==wb
 final['status']='PASS_COMPLETE_NEW_PHYSICAL_SITE'if process.returncode==0 and not timeout and absent and not stderr and cpu<=90 and final['wall_seconds']<=180 and final.get('worker_status')=='PASS_COMPLETE_SAME_BYTES_NEW_PHYSICAL_SITE'and final['worker_after_equal']else'FAIL'
 put(OUT/'TERMINAL.json',final);print(json.dumps(final,sort_keys=True),flush=True);return 0 if final['status'].startswith('PASS')else 1
if __name__=='__main__':raise SystemExit(main())
