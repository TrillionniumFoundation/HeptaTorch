/usr/bin/python3 -I -S -B - <<'PY'
import hashlib,json,os,pathlib,resource,subprocess,time
P=pathlib.Path
W=P("/home/qq/HeptaTorch-work")
D=W/"r47-real344-graph-owner-sync-numeric-v1/matching-report-transport-actual-v1"
D.mkdir(exist_ok=False)
code=W/"r47-real344-matching-report-transport-v1.py"
b=code.read_bytes()
assert len(b)==3367 and hashlib.sha256(b).hexdigest()=="3e2b7c5c8b7f2887848b6940b2756c2a558bff6ae95b5d081ab88fa7dbb4a80c"
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def put(n,b):
 if not isinstance(b,bytes):b=(json.dumps(b,sort_keys=True,indent=2)+"\n").encode()
 p=D/n
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return {"path":str(p),**pin(b)}
command=["/usr/bin/python3","-I","-S","-B",str(code)]
q=put("REQUEST.json",{"command":command,"cwd":str(W),"env":{"PATH":"","PYTHONHASHSEED":"0"},"timeout_seconds":60,"memory_limit_bytes":2147483648,"limit_kind":"POSIX_RLIMIT_AS","native_executed":False})
def limit():resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
start=time.monotonic()
p=subprocess.Popen(command,cwd=W,env={"PATH":"","PYTHONHASHSEED":"0"},stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,preexec_fn=limit)
timed_out=False
try:out,err=p.communicate(timeout=60)
except subprocess.TimeoutExpired:
 timed_out=True;p.kill();out,err=p.communicate()
a=put("ACTUAL.json",{"schema":"r47.readonly-report-transport.actual.v1","request":q,"pid":p.pid,"exit_code":p.returncode,"timed_out":timed_out,"elapsed_seconds":time.monotonic()-start,"stdout":put("stdout.log",out),"stderr":put("stderr.log",err),"output_complete":True,"native_executed":False})
print(json.dumps({"actual":a,"exit_code":p.returncode},sort_keys=True),flush=True)
PY
