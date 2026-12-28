"""Execute both unchanged original344 prefixes under the original 600-second/4-GiB readback budget."""
import hashlib,json,os,stat,sys,time,traceback
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(e):
 p=Path(e["path"]);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:a=os.fstat(f.fileno());b=f.read();z=os.fstat(f.fileno())
 assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and all(getattr(a,k)==getattr(z,k)==getattr(p.stat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
 assert pin(b)=={k:e[k]for k in("bytes","sha256")};return b
def put(p,b):
 if not isinstance(b,bytes):b=enc(b)
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 e=dict(path=str(p),**pin(b));assert read(e)==b;return e
raw=sys.stdin.buffer.read();Q=json.loads(raw);O=Path(Q["output"]);O.mkdir(parents=True,exist_ok=False)
put(O/"SOURCE.py",sys.orig_argv[-1].encode());put(O/"REQUEST.raw.json",raw)
start=time.time_ns();cpu=time.process_time_ns()
R=dict(status="CHECKING",prefixes={},native_executed=False,compiler_executed=False,Torch_executed=False,models_executed=False,total_budget=dict(timeout_seconds=600,memory_max_bytes=4294967296))
try:
 assert Q["schema"]=="r47.getw32-fp8.original344-full-prefix-pair.v1"
 code=read(Q["checker"]);assert pin(code)=={"bytes":3828,"sha256":"79d3b6f0caca3773a1e2779540b4aeca6ed1f4294aad73960854bec02ad03816"}
 assert list(Q["roles"])==["canonical","matching"]
 for role,e in Q["roles"].items():
  rq=json.loads(read(e));assert rq["client_kind"]==role
  oldargv=sys.argv;sys.argv=[Q["checker"]["path"],e["path"],str(O/role)]
  try:
   scope={"__name__":"_unchanged_original344_prefix","__file__":Q["checker"]["path"]}
   try:exec(compile(code,Q["checker"]["path"],"exec"),scope)
   except SystemExit as stop:assert stop.code==0,("original prefix exit",role,stop.code)
  finally:sys.argv=oldargv
  result_path=O/role/"REPORT.json";result_raw=result_path.read_bytes();result=json.loads(result_raw)
  assert result["status"]=="PASS_COMPLETE_ORIGINAL344_PREFIX_ONLY"and result["native_executed"]is False
  assert result["source_index"]==Q["endpoint"]["source_index"]and result["native"]==Q["endpoint"]["native"]
  assert len(result["selected344_ids"])==344 and result["source_cold_fact"]["new344_qualification"]is None
  R["prefixes"][role]=dict(report=dict(path=str(result_path),**pin(result_raw)),elapsed_seconds=result["elapsed_seconds"],read_inputs=len(result["read_inputs"]),selected344_ids=result["selected344_ids"])
 R["status"]="PASS_COMPLETE_ORIGINAL344_BOTH_PREFIXES_ONLY"
except BaseException as e:R.update(status="FAIL_COMPLETE_ORIGINAL344_PREFIX_PAIR",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
R.update(started_time_ns=start,finished_time_ns=time.time_ns(),process_cpu_ns=time.process_time_ns()-cpu)
rp=put(O/"REPORT.json",R);hp=put(O/"HANDOFF.json",dict(status=R["status"],report=rp,native_executed=False,compiler_executed=False))
print(json.dumps(dict(status=R["status"],report=rp,handoff=hp),sort_keys=True),flush=True)
raise SystemExit(0 if R["status"].startswith("PASS_")else 1)
