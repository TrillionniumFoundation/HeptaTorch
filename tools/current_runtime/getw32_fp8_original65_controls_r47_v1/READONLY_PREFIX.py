"""Read-only exact SOURCE and model-record prefix; never start compiler or native."""
import hashlib,json,os,stat,sys,time,traceback,types
from pathlib import Path
raw=sys.stdin.buffer.read();q=json.loads(raw);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
WATCH={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(e):
 p=Path(e["path"]);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;b=f.read();z=os.fstat(f.fileno())
 assert all(getattr(a,k)==getattr(z,k)==getattr(p.lstat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
 assert pin(b)=={k:e[k]for k in("bytes","sha256")};WATCH[str(p)]=e;return b
def put(n,b):
 p=O/n
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def audit(event,args):
 if event=="subprocess.Popen"or event in("os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise AssertionError("read-only prefix cannot execute children")
sys.addaudithook(audit)
put("PREFIX.py",sys.orig_argv[-1].encode());put("REQUEST.raw.json",raw)
start=time.time_ns();cpu=time.process_time_ns()
R=dict(status="STARTING_READONLY_COMPLETE_SOURCE_PREFIX",compiler_executed=False,HIA_executed=False,models_reexecuted=False,native_executed=False)
try:
 qr=read(q["cold_request"]);cq=json.loads(qr);b=read(cq["binding"]);m=types.ModuleType("_exact_fp8_source_cold_binding");m.__file__=cq["binding"]["path"];sys.modules[m.__name__]=m;exec(compile(b,m.__file__,"exec"),m.__dict__)
 result=m.source(read,cq)
 assert result["fact"]["counts"]==cq["source_counts"]and result["handoff"]["source_index"]==cq["source_index"]
 R.update(status="PASS_READONLY_COMPLETE_FP8_SOURCE_FOR_ORIGINAL65",fact=result["fact"],cold_request=q["cold_request"],cold_output_created=Path(cq["output"]).exists())
 assert R["cold_output_created"]is False
except BaseException as e:R.update(status="FAIL_READONLY_COMPLETE_FP8_SOURCE_FOR_ORIGINAL65",error=dict(type=type(e).__name__,text=str(e)),traceback=traceback.format_exc())
for e in list(WATCH.values()):read(e)
R.update(started_ns=start,finished_ns=time.time_ns(),cpu_ns=time.process_time_ns()-cpu,watched_inputs=WATCH)
rp=put("REPORT.json",enc(R));hp=put("HANDOFF.json",enc(dict(status=R["status"],report=rp,compiler_executed=False,native_executed=False)))
print(json.dumps(dict(status=R["status"],report=rp,handoff=hp),sort_keys=True))
raise SystemExit(0 if R["status"].startswith("PASS_")else 1)
