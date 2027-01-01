#!/usr/bin/env python3
"""Collect one bounded child with real stdout/stderr pipe EOF and terminal status."""
import argparse,hashlib,json,os,resource,signal,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(d):return(json.dumps(d,sort_keys=True,indent=2)+"\n").encode()
p=argparse.ArgumentParser();p.add_argument("--label",required=True);p.add_argument("--script",required=True);p.add_argument("args",nargs="*");a=p.parse_args()
assert all(c.isalnum() or c in "-_" for c in a.label)
script=(ROOT/"controls"/a.script).resolve();assert script.is_relative_to(ROOT/"controls") and script.is_file()
out=ROOT/"actual"/("process-"+a.label);out.mkdir(exist_ok=False)
cmd=[sys.executable,"-I","-S","-B",str(script),*a.args];request={"argv":cmd,"cwd":str(ROOT),"stdin":"DEVNULL","stdout":"PIPE","stderr":"PIPE","start_new_session":True,"outer_wall_limit_seconds":150,"program":pin(script.read_bytes()),"cgroup_qualification":False}
(out/"REQUEST.json").write_bytes(enc(request));started=time.monotonic();usage0=resource.getrusage(resource.RUSAGE_CHILDREN)
child=subprocess.Popen(cmd,cwd=ROOT,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
timed=False
try:stdout,stderr=child.communicate(timeout=150)
except subprocess.TimeoutExpired:
 timed=True
 try:os.killpg(child.pid,signal.SIGKILL)
 except ProcessLookupError:pass
 stdout,stderr=child.communicate(timeout=10)
usage1=resource.getrusage(resource.RUSAGE_CHILDREN)
try:os.killpg(child.pid,0);group_absent=False
except ProcessLookupError:group_absent=True
for name,b in (("stdout.original.log",stdout),("stderr.original.log",stderr)):
 (out/name).write_bytes(b);assert(out/name).read_bytes()==b
result={"argv":cmd,"pid":child.pid,"returncode":child.returncode,"wait_returned":True,"stdout_eof":True,"stderr_eof":True,"timed_out":timed,"process_group_absent":group_absent,"stdout":pin(stdout),"stderr":pin(stderr),"wall_seconds":time.monotonic()-started,"child_user_cpu_seconds":usage1.ru_utime-usage0.ru_utime,"child_system_cpu_seconds":usage1.ru_stime-usage0.ru_stime,"cgroup_qualification":False}
(out/"TERMINAL.json").write_bytes(enc(result));print(json.dumps(result,sort_keys=True),flush=True)
raise SystemExit(0 if child.returncode==0 and not timed and group_absent else 1)
