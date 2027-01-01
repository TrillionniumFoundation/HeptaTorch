#!/usr/bin/env python3
"""Complete bounded read-only source proof launch and physical streams."""
import hashlib,json,os,signal,subprocess,sys,time
from pathlib import Path
root=Path("/tmp/heptatorch-precision-sgd-zero-frontier-v1")
worker=root/"CHECK_STRIDE_DOMAIN.py"
raw=worker.read_bytes()
assert (len(raw),hashlib.sha256(raw).hexdigest())==(10756,"d751b1c2a764aad20e5589c6e05e17ef5aaddd6ab6c21f53f6417fd4dbe40483")
out=root/"source-proof-process-v1";out.mkdir(exist_ok=False)
cmd=[sys.executable,"-I","-S","-B",str(worker),"--source",str(root/"source-relation"),
     "--vm","/workspace/scratch/d5c0a953b5f8/empty-zero-linux-cp151-v1/ORIGINAL_SOURCE_VM.py",
     "--output",str(root/"source-proof-v1")]
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
req={"argv":cmd,"source":pin(raw),"child_CPU":10,"child_alarm":15,"child_AS":268435456,"outer":30,"no_model_execution":True}
(out/"REQUEST.json").write_bytes(enc(req))
start=time.monotonic();p=subprocess.Popen(cmd,cwd=root,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
r={"request":req,"pid":p.pid,"pgid":os.getpgid(p.pid),"timed_out":False,"retry_count":0}
try:stdout,stderr=p.communicate(timeout=30)
except subprocess.TimeoutExpired:
    r["timed_out"]=True;os.killpg(p.pid,signal.SIGKILL);stdout,stderr=p.communicate(timeout=5)
r.update(exit_code=p.returncode,child_reaped=p.poll() is not None,stdout_eof=True,stderr_eof=True,elapsed_seconds=time.monotonic()-start)
try:os.killpg(p.pid,0);r["process_group_gone"]=False
except ProcessLookupError:r["process_group_gone"]=True
for name,b in (("stdout.original.log",stdout),("stderr.original.log",stderr)):
    with (out/name).open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
    r[name]=pin(b)
(out/"TERMINAL.json").write_bytes(enc(r));print(json.dumps(r,sort_keys=True))
raise SystemExit(0 if p.returncode==0 and not r["timed_out"] and r["process_group_gone"] else 1)
