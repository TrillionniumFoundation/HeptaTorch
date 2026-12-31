"""Run the original full transfer inverse, then the frozen complete installation checker."""
from pathlib import Path
import hashlib,json,resource,subprocess,sys,time
R=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def write(p,b):
 if p.exists():assert p.read_bytes()==b
 else:p.write_bytes(b)
stages=[('TRANSFER','VERIFY_REPORT_TRANSFER.py',45),('INSTALLATION','VERIFY_ACTUAL_SOURCE147.v13.py',35)]
for name,script,wall in stages:
 code=(R/script).read_bytes();t=time.monotonic_ns();before=resource.getrusage(resource.RUSAGE_CHILDREN)
 try:
  p=subprocess.run([sys.executable,str(R/script)],capture_output=True,timeout=wall);out,err=p.stdout,p.stderr;exit_code=p.returncode;timed_out=False
 except subprocess.TimeoutExpired as e:
  out=e.stdout or b'';err=e.stderr or b'';exit_code=None;timed_out=True
 after=resource.getrusage(resource.RUSAGE_CHILDREN)
 result=dict(schema='heptatorch.source147.v13.complete-local-checker-process.v1',stage=name,command=[sys.executable,str(R/script)],checker=pin(code),outer_timeout_seconds=wall,elapsed_ns=time.monotonic_ns()-t,exit_code=exit_code,timed_out=timed_out,stdout=dict(pin(out),whole_hex=out.hex(),whole_utf8=out.decode()),stderr=dict(pin(err),whole_hex=err.hex(),whole_utf8=err.decode()),child_user_seconds=after.ru_utime-before.ru_utime,child_system_seconds=after.ru_stime-before.ru_stime,children_maxrss_before_kib=before.ru_maxrss,children_maxrss_after_kib=after.ru_maxrss)
 write(R/'actual-install'/('CHECKER_'+name+'_PROCESS.json'),enc(result))
 print(json.dumps(dict(stage=name,exit_code=exit_code,timed_out=timed_out,elapsed_ns=result['elapsed_ns'],stdout=out.decode(),stderr=err.decode())),flush=True)
 assert exit_code==0 and not timed_out
