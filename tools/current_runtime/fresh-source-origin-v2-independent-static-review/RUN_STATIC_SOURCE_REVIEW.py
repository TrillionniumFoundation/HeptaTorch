#!/usr/bin/env python3
import hashlib,json,os,signal,subprocess,sys,time
from pathlib import Path
root=Path(sys.argv[1]);root.mkdir(parents=True,exist_ok=False)
payload=json.loads(Path(sys.argv[2]).read_bytes())
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def put(name,b):
 p=root/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return {"path":str(p),**pin(b)}
sources={}
for name in("PRODUCER.py","READER.py","CHECK_STATIC_SOURCE.py"):
 b=payload[name].encode();sources[name]=put(name,b)
argv=[sys.executable,"-I","-S","-B",str(root/"CHECK_STATIC_SOURCE.py"),"--source-root",str(root),"--output",str(root/"output")]
env={"PATH":"/usr/bin:/bin","LC_ALL":"C","PYTHONDONTWRITEBYTECODE":"1"}
put("REQUEST.json",(json.dumps({"argv":argv,"cwd":str(root),"environment":env,"full_sources":sources,"outer_timeout_seconds":15,"native_executed":False},indent=2,sort_keys=True)+"\n").encode())
start=time.monotonic();p=None;error=None;actions=[]
try:
 p=subprocess.Popen(argv,cwd=root,env=env,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
 stdout,stderr=p.communicate(timeout=15)
except BaseException as e:
 error={"type":type(e).__name__,"message":str(e)}
 if p is not None and p.poll()is None:os.killpg(p.pid,signal.SIGKILL);actions.append({"signal":"SIGKILL","process_group":p.pid})
 stdout,stderr=p.communicate(timeout=5)if p is not None else(b"",b"")
out=put("stdout.bin",stdout);err=put("stderr.bin",stderr);group_gone=False
if p is not None:
 try:os.killpg(p.pid,0)
 except ProcessLookupError:group_gone=True
terminal={"pid":p.pid if p else None,"returncode":p.returncode if p else None,"elapsed_seconds":time.monotonic()-start,"reaped":p is not None and p.poll()is not None,"stdout_EOF":group_gone,"stderr_EOF":group_gone,"stdout":out,"stderr":err,"failure":error,"termination_actions":actions,"source_models_executed":False,"native_executed":False,"Torch_executed":False}
put("TERMINAL.json",(json.dumps(terminal,indent=2,sort_keys=True)+"\n").encode());print(json.dumps(terminal,sort_keys=True))
raise SystemExit(0 if error is None and p.returncode==0 and group_gone and not stderr else 1)
