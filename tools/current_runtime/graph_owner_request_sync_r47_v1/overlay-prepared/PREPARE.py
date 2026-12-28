"""Read-only client overlay admission; the native worker still runs the full original cold binding."""
import ast,hashlib,json,os,pathlib,stat,sys,types,time
P=pathlib.Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
READ={}
def read(e):
 p=P(e["path"]);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;b=f.read();z=os.fstat(f.fileno())
 assert all(getattr(a,k)==getattr(z,k)==getattr(p.stat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
 assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 READ[str(p)]=e;return b
def put(p,b):
 if not isinstance(b,bytes):b=enc(b)
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def func(raw,name):
 n=[x for x in ast.parse(raw).body if isinstance(x,(ast.FunctionDef,ast.ClassDef))and x.name==name];assert len(n)==1
 n=n[0];return b"".join(raw.splitlines(keepends=True)[n.lineno-1:n.end_lineno])
def main():
 root=P(__file__).parent;start=time.monotonic();q=json.loads((root/"ENDPOINT.json").read_bytes())
 bm=types.ModuleType("_readonly_exact_client_overlay");bm.__file__=str(root/"SOURCE_COLD_CLIENT_BINDING.py")
 exec(compile((root/"SOURCE_COLD_CLIENT_BINDING.py").read_bytes(),bm.__file__,"exec"),bm.__dict__)
 A=json.loads(read(q["cold_source_index"]));I,fact=bm.overlay(read,q,A)
 for e in I["source82"].values():read(e)
 er=(root/"matching/REQUEST.json").read_bytes();ex=json.loads(er);lr=(root/"matching/LAUNCH.json").read_bytes();launch=json.loads(lr)
 inv=json.loads((root/"COMPLETE_REQUEST_LAUNCH_INVERSE.json").read_bytes())
 assert inv["request"]["whole_after_utf8"].encode()==er and inv["launch"]["whole_after_utf8"].encode()==lr
 for tag,new,allowed in(("request",ex,{"current_binding","endpoint","output","purpose"}),("launch",launch,{"stdin","idempotency_key"})):
  old=json.loads(inv[tag]["whole_before_utf8"]);changed={k for k in set(old)|set(new)if old.get(k)!=new.get(k)}
  assert changed==set(inv[tag]["changed_keys"])==allowed
  restored={**new,**{k:old[k]for k in changed}};assert restored==old
 assert launch["stdin"].encode()==er and launch["args"]==["-I","-S","-B",ex["worker"]["path"]]
 assert launch["timeout_seconds"]==1200 and launch["memory_max_bytes"]==4294967296 and launch["env"]=={"PYTHONHASHSEED":"0"}
 assert ex["original_resources"]==dict(timeout_seconds=1200,memory_max_bytes=4294967296,cwd="/home/qq/HeptaTorch-work",env={"PYTHONHASHSEED":"0"},batch_size=128,native_timeout_seconds=30,replay_timeout_seconds=10)
 worker=read(ex["worker"]);original=read(ex["original_worker"]);ci=json.loads(read(ex["controller_inverse"]))
 assert pin(worker)==dict(bytes=26367,sha256="1b404250e4dee7d0a144ac5dd87601d95e27bea71f8ccedde12a3c028727dd62")
 assert worker==ci["whole_after_utf8"].encode()and original==ci["whole_before_utf8"].encode()
 assert len(ci["original_functions"])==14
 for name,p in ci["original_functions"].items():assert func(worker,name)==func(original,name)and pin(func(worker,name))==p
 assert ex["current_binding"]["path"]==bm.__file__ and read(ex["current_binding"])==(root/"SOURCE_COLD_CLIENT_BINDING.py").read_bytes()
 assert json.loads(read(ex["endpoint"]))==q and not P(ex["output"]).exists()
 selection=json.loads(read(ex["original196_selection"]));assert len(selection["original_case_ids"])==196
 r=dict(schema="r47.graph-owner-request-sync.overlay-preparation.v1",status="PASS_EXACT_CLIENT_OVERLAY_AND_UNCHANGED196_CONTROLS_ONLY",source_index=q["source_index"],cold_source_index=q["cold_source_index"],native=q["native"],overlay=fact,original14functions_unchanged=True,worker=ex["worker"],request=dict(path=str(root/"matching/REQUEST.json"),**pin(er)),launch=dict(path=str(root/"matching/LAUNCH.json"),**pin(lr)),source82_full_read=True,read_inputs=READ,elapsed_seconds=time.monotonic()-start,full_original_cold_binding_deferred_to_unchanged_native_worker=True,native_executed=False,compiler_executed=False,Torch_executed=False,matching196_qualification=None)
 rp=put(root/"PREPARATION_REPORT.json",r);print(json.dumps(dict(status=r["status"],report=rp)),flush=True)
if __name__=="__main__":main()
