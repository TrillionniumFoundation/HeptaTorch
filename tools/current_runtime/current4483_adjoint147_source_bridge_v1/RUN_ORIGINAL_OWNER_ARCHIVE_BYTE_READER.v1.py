#!/usr/bin/env python3
"""Run only the unchanged complete original Owner archive byte reader."""
import hashlib,json,os,resource,signal,subprocess,sys,time
from pathlib import Path
ROOT=Path("/tmp/heptatorch-source-current4483-adjoint-bridge-v1")
R=ROOT/"original-recovery"
OUT=ROOT/"owner-archive-reader-process"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(n,b):
 with(OUT/n).open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert(OUT/n).read_bytes()==b
 return dict(path=str(OUT/n),**pin(b))
raw=(R/"RECOVER_COMPLETE_OWNER_ARCHIVE.py").read_bytes()
assert pin(raw)==dict(bytes=8056,sha256="7d9c39994b710181b2c47464244f7bd693114b9769222005a5c0d812fca5daad")
OUT.mkdir(exist_ok=False)
argv=[sys.executable,str(R/"RECOVER_COMPLETE_OWNER_ARCHIVE.py"),"--root",str(R),"--artifact","prior_e09_owner_source","--output",str(R/"prior-owner-complete-v1")]
put("REQUEST.json",enc(dict(argv=argv,controller=pin(raw),outer_seconds=130,child_cpu_seconds=90,child_alarm_seconds=120,child_AS_bytes=1073741824,models_executed=False,native_executed=False,full_SOURCE_admission=None)))
t=time.monotonic();r=resource.getrusage(resource.RUSAGE_CHILDREN)
p=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
timed_out=False
try:out,err=p.communicate(timeout=130)
except subprocess.TimeoutExpired:
 timed_out=True;os.killpg(p.pid,signal.SIGKILL);out,err=p.communicate(timeout=5)
s=resource.getrusage(resource.RUSAGE_CHILDREN);elapsed=time.monotonic()-t
record=dict(returncode=p.returncode,timed_out=timed_out,elapsed_seconds=elapsed,child_user_seconds=s.ru_utime-r.ru_utime,child_system_seconds=s.ru_stime-r.ru_stime,child_maxrss_kib=s.ru_maxrss,stdout=put("stdout",out),stderr=put("stderr",err),stdout_EOF=True,stderr_EOF=True,child_reaped=True,aggregate_cgroup_qualified=False)
put("TERMINAL.json",enc(record));print(json.dumps(record))
assert not timed_out and p.returncode==0 and err==b""
