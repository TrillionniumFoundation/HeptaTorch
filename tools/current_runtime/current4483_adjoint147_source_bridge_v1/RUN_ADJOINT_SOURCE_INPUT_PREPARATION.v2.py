#!/usr/bin/env python3
"""Restore only complete fixed original Adjoint and current source bytes."""
import hashlib,json,os,resource,signal,subprocess,sys,time
from pathlib import Path
ROOT=Path("/tmp/heptatorch-source-current4483-adjoint-bridge-v1")
R=ROOT/"original-recovery"
OUT=ROOT/"adjoint-input-restoration-process-v2"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(n,b):
 with(OUT/n).open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert(OUT/n).read_bytes()==b
 return dict(path=str(OUT/n),**pin(b))
raw=(ROOT/"PREPARE_ADJOINT_ORIGINAL_AND_CURRENT_SOURCE_INPUTS.v2.py").read_bytes()
assert pin(raw)==dict(bytes=20714,sha256="515dc0bbe02520d8fa38e10de84888d45e0b24e4f685468fa2356833492dcd9a")
OUT.mkdir(exist_ok=False)
argv=[sys.executable,str(ROOT/"PREPARE_ADJOINT_ORIGINAL_AND_CURRENT_SOURCE_INPUTS.v2.py")]
put("REQUEST.json",enc(dict(argv=argv,controller=pin(raw),outer_seconds=100,child_cpu_seconds=60,child_alarm_seconds=90,child_AS_bytes=2147483648,models_executed=False,native_executed=False,full_SOURCE_admission=None)))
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
