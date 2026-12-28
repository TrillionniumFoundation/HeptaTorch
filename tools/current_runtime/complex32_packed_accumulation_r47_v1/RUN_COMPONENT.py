import hashlib,json,os,pathlib,signal,subprocess,sys,time
P=pathlib.Path;cfg=json.loads(sys.stdin.read());root=P(cfg["root"]);assert root.is_absolute()and not root.exists()
root.mkdir(parents=True)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(o):return(json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(n,b):
 if not isinstance(b,bytes):b=enc(b)
 p=root/n
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return dict(path=str(p),**pin(b))
for n,s in cfg["files"].items():
 assert "/"not in n and "\\"not in n
 b=s.encode();assert pin(b)==cfg["pins"][n]
 put(n,b)
 if n.endswith(".py"):compile(b,str(root/n),"exec")
put("RUN_COMPONENT.py",cfg["runner_code"].encode());put("DECLARED_LAUNCH.json",cfg["launch"])
command=[sys.executable,"-I","-S","-B",str(root/"ENTRY.py")]
env={"LANG":"C","LC_ALL":"C","PYTHONHASHSEED":"0"};begin=time.monotonic()
timed_out=False;p=subprocess.Popen(command,cwd=root,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
try:out,err=p.communicate(timeout=95)
except subprocess.TimeoutExpired:
 timed_out=True;os.killpg(p.pid,signal.SIGKILL);out,err=p.communicate()
elapsed=time.monotonic()-begin
so=put("stdout.bin",out);se=put("stderr.bin",err)
actual=dict(schema="r47.complex32.arithmetic.component.actual.v1",command=command,env=env,pid=p.pid,exit_code=p.returncode,timed_out=timed_out,elapsed_seconds=elapsed,stdout=so,stderr=se,output_complete=True,
 resources=cfg["launch"]["budget"],python=dict(path=sys.executable,**pin(P(sys.executable).read_bytes())),SOURCE_executed=False,compiler_executed=False,native_executed=False)
ar=put("ACTUAL.json",actual);print(json.dumps(dict(actual=ar,exit_code=p.returncode,timed_out=timed_out,elapsed_seconds=elapsed),sort_keys=True),flush=True)
sys.exit(0 if p.returncode==0 and not timed_out else 1)
