import hashlib,json,os,resource,signal,sys,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(60)
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
q=json.loads(sys.argv[1]);D=Path(q["controls"]);D.mkdir(exist_ok=False)
def put(name,b):
 p=D/name
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"complete readonly control")
 return dict(path=str(p),**pin(b))
raw=Path(q["reader"]["path"]).read_bytes();need(pin(raw)=={k:q["reader"][k]for k in("bytes","sha256")},"complete frozen default reader")
put("SOURCE.py",sys.orig_argv[5].encode());put("INPUTS.json",enc(q))
args=["/usr/bin/python3","-I","-S","-B",q["reader"]["path"],"--output",q["output"]]
put("EXEC_DECLARATION.json",enc(dict(pid=os.getpid(),started_ns=time.time_ns(),command=args,cwd=os.getcwd(),env={},reader=q["reader"],cpu_limit=resource.getrlimit(resource.RLIMIT_CPU),address_space_limit=resource.getrlimit(resource.RLIMIT_AS),alarm_seconds=60,python_version=sys.version,only_default_package_verification=True)))
os.execve("/usr/bin/python3",args,{})
