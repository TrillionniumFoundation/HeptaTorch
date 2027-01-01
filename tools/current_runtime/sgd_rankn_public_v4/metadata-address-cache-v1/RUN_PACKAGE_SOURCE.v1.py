#!/usr/bin/env python3
import argparse,hashlib,json,os,resource,signal,subprocess,sys,time
from pathlib import Path
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
p=argparse.ArgumentParser(allow_abbrev=False)
for n in("controller","package","source","cache","abi","output"):p.add_argument("--"+n,type=Path,required=True)
a=p.parse_args();assert not a.output.exists();a.output.mkdir(parents=True)
source=a.controller.read_bytes();assert pin(source)=={"bytes":12922,"sha256":"f24ace04ccacdb854c9d94efd092421447ce0bc337896d06b06070181f994690","git_blob_sha":"ad315eb60f9eee82ef9ac1a1b678d501a1056540"}
argv=[sys.executable,"-I","-B",str(a.controller),"--package",str(a.package),"--source",str(a.source),"--cache",str(a.cache),"--abi",str(a.abi),"--output",str(a.output/"source")]
started=time.monotonic();before=resource.getrusage(resource.RUSAGE_CHILDREN);timed=False;proc=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True,env={"PATH":"/usr/bin:/bin","LC_ALL":"C","PYTHONDONTWRITEBYTECODE":"1"})
try:out,err=proc.communicate(timeout=20)
except subprocess.TimeoutExpired:
 timed=True;os.killpg(proc.pid,signal.SIGKILL);out,err=proc.communicate(timeout=5)
after=resource.getrusage(resource.RUSAGE_CHILDREN)
(a.output/"stdout.bin").write_bytes(out);(a.output/"stderr.bin").write_bytes(err)
terminal={"schema":"heptatorch.metadata-address-complete113-source-terminal.v1","argv":argv,"controller":pin(source),"controller_after_equal":a.controller.read_bytes()==source,"pid":proc.pid,"exit_code":proc.returncode,"outer_timeout":timed,"stdout_EOF":True,"stderr_EOF":True,"reaped":True,"elapsed_seconds":time.monotonic()-started,"child_user_seconds":after.ru_utime-before.ru_utime,"child_system_seconds":after.ru_stime-before.ru_stime,"child_total_CPU_seconds":after.ru_utime-before.ru_utime+after.ru_stime-before.ru_stime,"maxrss_native_units":after.ru_maxrss,"stdout":pin(out),"stderr":pin(err),"limits":{"child_CPU":10,"child_wall":15,"child_AS":268435456,"child_nice":19,"outer_wall":20},"source_VM_executed":False,"native_executed":False}
terminal["source_preparation_pass"]=proc.returncode==0 and not timed and not err and terminal["child_total_CPU_seconds"]<=10 and terminal["elapsed_seconds"]<=20 and terminal["controller_after_equal"]
raw=(json.dumps(terminal,sort_keys=True,indent=2)+"\n").encode();(a.output/"TERMINAL.json").write_bytes(raw);print(json.dumps(terminal,sort_keys=True),flush=True)
raise SystemExit(0 if terminal["source_preparation_pass"]else 1)
