"""Create-only exact archive materialization; never executes archived code."""
import ast,base64,hashlib,json,os,resource,signal,stat,sys,time
from pathlib import Path,PurePosixPath
resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(60)
started=time.monotonic();raw=sys.stdin.buffer.read();Q=json.loads(raw);D=Path(Q["output"]);D.mkdir(parents=True,exist_ok=False)
A=D.parent/"materialization-v1";A.mkdir(exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def same(q):return{k:q[k]for k in("bytes","sha256")}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(q):
 p=Path(q["path"]);fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);assert stat.S_ISREG(a.st_mode)and a.st_nlink==1
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
  z=os.fstat(fd);assert(a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns)
 finally:os.close(fd)
 assert pin(b)==same(q),str(p);return b
with(A/"INPUTS.json").open("xb")as f:f.write(raw)
cache={};records={}
for name,q in Q["files"].items():
 p=PurePosixPath(name);assert not p.is_absolute()and str(p)==name and".."not in p.parts and"\\"not in name
 if q["kind"]=="copy":b=read(q["source"])
 elif q["kind"]=="pieces":b=b"".join(read(dict(path=str(Path(Q["stage"])/x["name"]),**same(x)))for x in q["pieces"])
 elif q["kind"]=="base64_slice":
  source=q["source"];key=source["path"]
  if key not in cache:cache[key]=base64.b64encode(read(source))
  b=cache[key][q["start"]:q["start"]+q["characters"]]+b"\n"
 else:raise AssertionError("unknown exact transport kind")
 assert pin(b)==same(q),name
 out=D/name;out.parent.mkdir(parents=True,exist_ok=True)
 with out.open("xb")as f:f.write(b)
 assert out.read_bytes()==b
 if name.endswith(".py"):ast.parse(b,filename=name)
 records[name]=dict(path=str(out),**pin(b))
assert len(records)==Q["complete_original_package_files"]
for name,x in records.items():read(x)
R=dict(schema="r47.complex32.owner-package.actual-materialization.v1",status="PASS_COMPLETE_CREATE_ONLY_ARCHIVE_BYTES_AND_AST",files=records,all_files_rechecked=True,model_executed=False,source_gate_executed=False,compiler_executed=False,native_executed=False,elapsed_seconds=time.monotonic()-started,limits=dict(cpu=resource.getrlimit(resource.RLIMIT_CPU),address_space=resource.getrlimit(resource.RLIMIT_AS),wall_seconds=60,cgroup_claimed=False),input=dict(path=str(A/"INPUTS.json"),**pin(raw)))
b=enc(R);p=A/"REPORT.json"
with p.open("xb")as f:f.write(b)
assert p.read_bytes()==b
print(json.dumps(dict(status=R["status"],files=len(records),elapsed_seconds=R["elapsed_seconds"],report=dict(path=str(p),**pin(b))),sort_keys=True),flush=True)
