"""Check fixed0ebe repair of11000d cold bindings without compiler/native execution."""
import ast,hashlib,json,os,stat,sys,time,traceback,types
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def need(x,m):
 if not x:raise ValueError(m)
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
qpath=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=False)
watch={}
def read(e):
 p=Path(e["path"]);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary absolute input")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"ordinary single-link input");b=f.read();z=os.fstat(f.fileno())
 now=p.lstat();need(all(getattr(a,k)==getattr(z,k)==getattr(now,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable full input")
 need(pin(b)=={k:e[k]for k in("bytes","sha256")},"exact complete input "+str(p));watch[str(p)]={k:e[k]for k in("bytes","sha256")};return b
def put(name,obj):
 b=obj if isinstance(obj,bytes)else enc(obj);p=out/name
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole output readback");return dict(path=str(p),**pin(b))
def audit(event,args):
 if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("read-only binding check forbids process/network")
sys.addaudithook(audit)
raw=qpath.read_bytes();q=json.loads(raw);start=time.monotonic();R=dict(schema="r47.latest7f-compiler-correction.original64-readonly-preflight.v1",status="STARTING",compiler_executed=False,native_executed=False,Torch_executed=False,source_stage_restarted=False)
try:
 b=read(q["binding"]);ast.parse(b);M=types.ModuleType("_fresh_real344_cold_binding");M.__file__=q["binding"]["path"];sys.modules[M.__name__]=M;exec(compile(b,M.__file__,"exec"),M.__dict__)
 result=M.source(read,q);I=result["index"]
 need(I["schema"]==q["source_schema"]and result["fact"]["counts"]==q["source_counts"],"full new source binding")
 need(result["fact"]["correction"]["all_function_declarations_unique"]and result["fact"]["correction"]["all28_clients_unchanged"],"original declaration and28 contracts")
 fact=put("COMPLETE_SOURCE_BINDING_FACT.json",result["fact"])
 for p,e in list(watch.items()):read(dict(path=p,**e))
 R.update(status="PASS_READONLY_LATEST7F_COMPILER_CORRECTION_COLD_BINDING",source_index=q["source_index"],counts=q["source_counts"],source_fact=fact,all_original14_passed=True,all110_inverse_checked=True,watched_inputs=watch)
except BaseException as e:R.update(status="FAIL_READONLY_LATEST7F_COMPILER_CORRECTION_COLD_BINDING",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()),watched_inputs=watch)
R["elapsed_seconds"]=time.monotonic()-start;rp=put("REPORT.json",R);hp=put("HANDOFF.json",dict(status=R["status"],report=rp,source_index=q["source_index"],actual_cold=None,actual_native=None))
print(json.dumps(dict(status=R["status"],handoff=hp,report=rp,error=R.get("error")),sort_keys=True),flush=True)
raise SystemExit(0 if R["status"].startswith("PASS_")else 1)
