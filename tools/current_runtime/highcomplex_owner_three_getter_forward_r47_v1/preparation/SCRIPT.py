import ast,hashlib,json,os,resource,signal,stat,sys,time,traceback
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(20)
q=json.loads(sys.argv[1]);out=Path(q["output"]);out.mkdir(exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def write(name,b):
 p=out/name
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return dict(path=str(p),**pin(b))
write("SCRIPT.py",sys.argv[2].encode());write("REQUEST.json",sys.argv[1].encode())
R=dict(schema="r47.three-getter-control-preparation.v1",status="STARTING",host="desktop",files=[],model_executed=False,SOURCE_executed=False,native_executed=False)
start=time.monotonic()
try:
 for e in q["files"]:
  p=Path(e["path"]);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
  with p.open("rb")as f:
   a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;b=f.read();z=os.fstat(f.fileno())
  assert all(getattr(a,k)==getattr(z,k)==getattr(p.stat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
  assert pin(b)=={k:e[k]for k in("bytes","sha256")}
  compiled=False
  if p.suffix==".py":ast.parse(b,filename=str(p));compile(b,str(p),"exec");compiled=True
  R["files"].append(dict(path=str(p),**pin(b),AST_and_compile=compiled))
 R["status"]="PASS_EXACT_FILES_AND_PYTHON_AST_ONLY"
except BaseException as e:R.update(status="FAIL_PREPARATION",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
R["elapsed_seconds"]=time.monotonic()-start;R["limits"]=dict(cpu_seconds=10,address_space_bytes=536870912,alarm_seconds=20)
r=write("REPORT.json",(json.dumps(R,sort_keys=True,indent=2)+"\n").encode())
print(json.dumps(dict(status=R["status"],report=r),sort_keys=True),flush=True)
raise SystemExit(0 if R["status"].startswith("PASS")else 1)
