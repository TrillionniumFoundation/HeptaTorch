#!/usr/bin/env python3
"""Bounded readback only; preserve full process streams and terminal."""
import hashlib,json,os,resource,signal,subprocess,sys,time
from pathlib import Path
R=Path(__file__).resolve().parent
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def save(p,b):
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
out=R/"actual-process";out.mkdir();argv=[sys.executable,"-I","-S","-B",str(R/"CHECK_COMPLETE_UPSTREAM_IDENTITY.py"),"--root",str(R),"--output",str(R/"actual-readback")]
save(out/"START.json",enc({"argv":argv,"controller":pin((R/"CHECK_COMPLETE_UPSTREAM_IDENTITY.py").read_bytes()),"cpu_seconds":10,"alarm_seconds":15,"outer_seconds":20,"address_space_bytes":268435456,"native_or_model_execution":False}))
def limits():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.setsid()
before=resource.getrusage(resource.RUSAGE_CHILDREN);start=time.monotonic();p=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,preexec_fn=limits);timeout=False
try:stdout,stderr=p.communicate(timeout=20)
except subprocess.TimeoutExpired:
 timeout=True;os.killpg(p.pid,signal.SIGKILL);stdout,stderr=p.communicate()
after=resource.getrusage(resource.RUSAGE_CHILDREN);save(out/"stdout.txt",stdout);save(out/"stderr.txt",stderr)
terminal={"exit_code":p.returncode,"outer_timeout":timeout,"both_streams_complete_EOF":True,"elapsed_seconds":time.monotonic()-start,"stdout":pin(stdout),"stderr":pin(stderr),"user_cpu_seconds":after.ru_utime-before.ru_utime,"system_cpu_seconds":after.ru_stime-before.ru_stime,"maxrss_KiB":after.ru_maxrss}
save(out/"TERMINAL.json",enc(terminal));print(json.dumps(terminal,sort_keys=True));raise SystemExit(0 if p.returncode==0 and not timeout else 1)
