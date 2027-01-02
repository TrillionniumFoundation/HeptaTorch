#!/usr/bin/env python3
"""One new complete113 process under the unchanged 10/15/20/256 bounds."""
import hashlib,json,os,resource,signal,subprocess,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
B=Path('/workspace/library-files/heptatorch-execution-cp175')
PARENT=Path('/tmp/heptatorch-owner-mean-d5-recovery-v1/restored-composition/restored/source-recovery-v2/result')
OUTPUT=Path('/tmp/heptatorch-owner-mean-broadcast-b7-v1/constructed-v1')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 out=HERE/'source-process-v1';out.mkdir(exist_ok=False)
 worker=HERE/'PREPARE_COMPLETE113.v1.py'
 argv=[sys.executable,'-I','-S',str(worker),'--package',str(PARENT/'package'),'--entry',str(PARENT/'ENTRY.py'),
  '--patch',str(B/'precision/f32-broadcast-sum-order-v1/source/COMPLETE_PATCH.json'),
  '--patch-sha256','e0de0088cfa230aa970a9ef4c5f7144932caf7a68c474950635bb0d5a2c8cdde',
  '--mean-patch',str(HERE.parent/'actual-source-v1/PATCH.json'),
  '--mean-sha256','bf9953f9fce8a8a260885f08097c4bd9c0883b911bbdb1037152baa6b14be12d',
  '--output',str(OUTPUT)]
 request=dict(argv=argv,worker=pin(worker.read_bytes()),bounds=dict(worker_CPU=10,worker_wall=15,outer_wall=20,AS=256<<20,nice=19),old_identity_repeated=False,HIA_VM_native_Torch_executed=False)
 (out/'REQUEST.json').write_bytes(enc(request));w=time.monotonic();r0=resource.getrusage(resource.RUSAGE_CHILDREN)
 def priority():os.nice(max(0,19-os.getpriority(os.PRIO_PROCESS,0)))
 p=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True,close_fds=True,preexec_fn=priority)
 error=None;se=ee=False
 try:s,e=p.communicate(timeout=20);se=ee=True
 except BaseException:
  error=traceback.format_exc()
  try:os.killpg(p.pid,signal.SIGKILL)
  except ProcessLookupError:pass
  try:s,e=p.communicate(timeout=10);se=ee=True
  except BaseException as x:
   error+='\n'+traceback.format_exc();s=getattr(x,'output',b'')or b'';e=getattr(x,'stderr',b'')or b''
 r1=resource.getrusage(resource.RUSAGE_CHILDREN);cpu=r1.ru_utime+r1.ru_stime-r0.ru_utime-r0.ru_stime;wall=time.monotonic()-w
 try:os.killpg(p.pid,0);gone=False
 except ProcessLookupError:gone=True
 (out/'stdout.bin').write_bytes(s);(out/'stderr.bin').write_bytes(e)
 report=dict(status='PASS'if p.returncode==0 and not error and not e and se and ee and gone and cpu<=10 and wall<=20 else'FAIL',exit_code=p.returncode,wait_returned=p.returncode is not None,stdout_EOF=se,stderr_EOF=ee,stdout=pin(s),stderr=pin(e),process_group_absent=gone,child_CPU_seconds=cpu,wall_seconds=wall,maxrss_KiB=r1.ru_maxrss,error=error,request=pin((out/'REQUEST.json').read_bytes()),hard_cgroup_qualification=False,HIA_VM_native_Torch_executed=False)
 (out/'TERMINAL.json').write_bytes(enc(report));print(json.dumps(report,sort_keys=True),flush=True)
 return 0 if report['status']=='PASS'else 1
if __name__=='__main__':raise SystemExit(main())
