import hashlib,json,os,stat,subprocess,sys,time
from pathlib import Path
q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);watch={}
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e):
 p=Path(p);s=p.lstat();ph={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert pin(b)=={k:e[k]for k in("bytes","sha256")}and ph=={k:str(getattr(p.lstat(),k))for k in F}and stat.S_ISREG(s.st_mode)and s.st_nlink==1;watch[str(p)]=dict(**pin(b),physical=ph);return b
def put(n,b):
 with(O/n).open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert(O/n).read_bytes()==b
M=json.loads(read(q["manifest"]["path"],q["manifest"]));P=Path(q["package"]);assert sorted(p.relative_to(P).as_posix()for p in P.rglob("*")if p.is_file())==sorted(M["entries"])
for n,e in M["entries"].items():read(P/n,e)
put("REQUEST.json",enc(q));put("INPUTS_BEFORE.json",enc(watch));start=time.monotonic()
with(O/"stdout").open("xb")as so,(O/"stderr").open("xb")as se:p=subprocess.run(q["argv"],stdout=so,stderr=se,timeout=2400)
for path,e in list(watch.items()):
 s=Path(path).lstat();assert e["physical"]=={k:str(getattr(s,k))for k in F}and pin(Path(path).read_bytes())=={k:e[k]for k in("bytes","sha256")}
result=dict(exit_code=p.returncode,seconds=time.monotonic()-start,stdout_EOF=True,stderr_EOF=True,stdout=pin((O/"stdout").read_bytes()),stderr=pin((O/"stderr").read_bytes()),all89_package_inputs_full_bytes_and_nine_fields_stable=True)
put("PROCESS.json",enc(result));print(json.dumps(result,sort_keys=True),flush=True);print((O/"stdout").read_text(),flush=True);print((O/"stderr").read_text(),file=sys.stderr,flush=True);sys.exit(p.returncode)
