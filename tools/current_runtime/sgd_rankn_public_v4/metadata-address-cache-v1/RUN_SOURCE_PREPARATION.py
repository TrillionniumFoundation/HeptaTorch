#!/usr/bin/env python3
import argparse,hashlib,json,os,resource,signal,subprocess,sys,time
from pathlib import Path
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
p=argparse.ArgumentParser(allow_abbrev=False)
for n in("controller","package","vm","output"):p.add_argument("--"+n,type=Path,required=True)
a=p.parse_args();assert not a.output.exists();a.output.mkdir(parents=True)
source=a.controller.read_bytes();assert pin(source)=={"bytes":14232,"sha256":"6d161d99a71d7ee960fe0b9ab3bcce43492cfe41eb863acfea8cd3f23448cf5b","git_blob_sha":"9ecc2513e02fef2bce97ce42fd62a4104a218891"}
argv=[sys.executable,"-I","-B",str(a.controller),"--package",str(a.package),"--vm",str(a.vm),"--output",str(a.output/"source")]
started=time.monotonic();before=resource.getrusage(resource.RUSAGE_CHILDREN);timed=False;proc=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True,env={"PATH":"/usr/bin:/bin","LC_ALL":"C","PYTHONDONTWRITEBYTECODE":"1"})
try:out,err=proc.communicate(timeout=20)
except subprocess.TimeoutExpired:
 timed=True;os.killpg(proc.pid,signal.SIGKILL);out,err=proc.communicate(timeout=5)
after=resource.getrusage(resource.RUSAGE_CHILDREN)
(a.output/"stdout.bin").write_bytes(out);(a.output/"stderr.bin").write_bytes(err)
terminal={"schema":"heptatorch.metadata-address-source-preparation-terminal.v1","argv":argv,"controller":pin(source),"controller_after_equal":a.controller.read_bytes()==source,"pid":proc.pid,"exit_code":proc.returncode,"outer_timeout":timed,"stdout_EOF":True,"stderr_EOF":True,"reaped":True,"elapsed_seconds":time.monotonic()-started,"child_user_seconds":after.ru_utime-before.ru_utime,"child_system_seconds":after.ru_stime-before.ru_stime,"child_total_CPU_seconds":after.ru_utime-before.ru_utime+after.ru_stime-before.ru_stime,"maxrss_native_units":after.ru_maxrss,"stdout":pin(out),"stderr":pin(err),"limits":{"child_CPU":10,"child_wall":15,"child_AS":268435456,"child_nice":19,"outer_wall":20},"source_VM_executed":False,"native_executed":False}
terminal["source_preparation_pass"]=proc.returncode==0 and not timed and not err and terminal["child_total_CPU_seconds"]<=10 and terminal["elapsed_seconds"]<=20 and terminal["controller_after_equal"]
raw=(json.dumps(terminal,sort_keys=True,indent=2)+"\n").encode();(a.output/"TERMINAL.json").write_bytes(raw);print(json.dumps(terminal,sort_keys=True),flush=True)
raise SystemExit(0 if terminal["source_preparation_pass"]else 1)
