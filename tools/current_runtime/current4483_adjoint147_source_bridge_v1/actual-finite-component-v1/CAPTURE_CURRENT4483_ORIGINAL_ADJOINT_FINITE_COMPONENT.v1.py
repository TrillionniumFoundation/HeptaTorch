#!/usr/bin/env python3
"""Execute one isolated original Adjoint functional component with complete capture."""
import hashlib,json,os,resource,signal,subprocess,sys,time
from pathlib import Path
ROOT=Path("/tmp/heptatorch-source-current4483-adjoint-bridge-v1")
R=ROOT/"original-recovery"
OUT=ROOT/"adjoint-functional-component-process-v1"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(n,b):
 with(OUT/n).open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert(OUT/n).read_bytes()==b
 return dict(path=str(OUT/n),**pin(b))
raw=(ROOT/"RUN_CURRENT4483_ORIGINAL_ADJOINT_FINITE_COMPONENT.v1.py").read_bytes()
assert pin(raw)==dict(bytes=15392,sha256="e83baebca7791c4bc9415cca0f31f46d9ff1e749876b7119d60ddb03de95ae96")
OUT.mkdir(exist_ok=False)
argv=[sys.executable,str(ROOT/"RUN_CURRENT4483_ORIGINAL_ADJOINT_FINITE_COMPONENT.v1.py")]
put("REQUEST.json",enc(dict(argv=argv,controller=pin(raw),outer_seconds=100,child_cpu_seconds=60,child_alarm_seconds=90,child_AS_bytes=2147483648,model_execution_requested=True,Core_supervisor_started=False,native_executed=False,full_SOURCE_admission=None)))
t=time.monotonic();r=resource.getrusage(resource.RUSAGE_CHILDREN)
p=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
timed_out=False
try:out,err=p.communicate(timeout=100)
except subprocess.TimeoutExpired:
 timed_out=True;os.killpg(p.pid,signal.SIGKILL);out,err=p.communicate(timeout=5)
s=resource.getrusage(resource.RUSAGE_CHILDREN);elapsed=time.monotonic()-t
record=dict(returncode=p.returncode,timed_out=timed_out,elapsed_seconds=elapsed,child_user_seconds=s.ru_utime-r.ru_utime,child_system_seconds=s.ru_stime-r.ru_stime,child_maxrss_kib=s.ru_maxrss,stdout=put("stdout",out),stderr=put("stderr",err),stdout_EOF=True,stderr_EOF=True,child_reaped=True,aggregate_cgroup_qualified=False)
put("TERMINAL.json",enc(record));print(json.dumps(record))
assert not timed_out and p.returncode==0 and err==b""
