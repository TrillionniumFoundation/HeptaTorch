"""Read current complex leaf metadata through both unchanged clients; diagnostic only."""
import gc,hashlib,json,os,resource,signal,struct,sys,time,traceback,warnings
from pathlib import Path
resource.setrlimit(resource.RLIMIT_AS,(4294967296,4294967296))
resource.setrlimit(resource.RLIMIT_CPU,(60,60))
def alarm(signum,frame):raise TimeoutError("90 second diagnostic bound")
signal.signal(signal.SIGALRM,alarm);signal.alarm(90)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,x):
 b=x if isinstance(x,bytes) else enc(x)
 with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return dict(path=str(p),**pin(b))
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
assert len(sys.argv)==4
b=Path(sys.argv[1]).read_bytes();assert pin(b)["sha256"]==sys.argv[2]
q=json.loads(b);out=Path(sys.argv[3]);out.mkdir(parents=True,exist_ok=False)
watched={}
def read(e):
 p=Path(e["path"]);b=p.read_bytes();assert pin(b)=={k:e[k]for k in("bytes","sha256")}
 watched[str(p)]=pin(b);return b
read(q["source_index"]);read(q["native"])
for role,files in q["clients"].items():
 assert len(files)==14
 for e in files.values():read(e)
started=time.monotonic();cpu=time.process_time();rows=[];transports=[];error=None;children=[]
def audit(event,args):
 if event=="import" and (args[0] in ("torch","numpy") or str(args[0]).startswith(("torch.","numpy."))):raise RuntimeError("external numerical fallback forbidden")
 if event=="subprocess.Popen":
  assert len(children)<2 and args[0]==q["native"]["path"] and list(args[1])==[q["native"]["path"]] and args[2] is None and args[3]=={"PATH":""}
  children.append(dict(executable=args[0],argv=list(args[1]),cwd=args[2],env=args[3]))
 if event in ("os.system","os.fork","os.forkpty") or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("unlisted execution")
sys.addaudithook(audit)
def observe(call):
 with warnings.catch_warnings(record=True)as w:
  warnings.simplefilter("always")
  try:r={"kind":"value","value":call()}
  except Exception as e:r={"kind":"error","error":{"type":type(e).__name__,"message":str(e)}}
  r["warnings"]=[{"category":type(x.message).__name__,"message":str(x.message)}for x in w];return r
def metadata(x):
 m=x.metadata()
 return dict(dtype=m.dtype.name,shape=list(m.shape),strides=list(m.strides),requires_grad=bool(m.requires_grad),is_leaf=bool(m.is_leaf),version=m.version,storage_offset_bytes=m.storage_offset_bytes)
try:
 for role,files in q["clients"].items():
  root=str(Path(files["heptatorch/__init__.py"]["path"]).parent.parent)
  sys.path.insert(0,root)
  import heptatorch as L
  trace=out/role
  session=L.TensorSession(q["native"]["path"],expected_sha256=q["native"]["sha256"],trace_directory=trace,timeout=30)
  try:
   for dtype_name in q["dtypes"]:
    fmt="<12f" if dtype_name=="complex64" else "<12d"
    raw=struct.pack(fmt,1.0,0.5,2.0,-1.0,0.5,2.0,-1.0,0.0,-2.0,-0.5,0.0,1.0)
    for shape in q["shape_cases"]:
     for req in q["requires_grad"]:
      row=dict(role=role,dtype=dtype_name,shape=shape,requires_grad=req)
      x=session.from_bytes(raw,tuple(shape),dtype=getattr(L,dtype_name),requires_grad=req)
      row["before_metadata"]=observe(lambda:metadata(x))
      row["before_raw"]=observe(lambda:x.to_bytes().hex())
      row["before_grad_fn"]=observe(lambda:None if x.grad_fn is None else type(x.grad_fn).__name__)
      y=None
      try:
       with warnings.catch_warnings(record=True)as w:
        warnings.simplefilter("always");y=x.to(dtype=L.float32,copy=True)
        row["cast"]={"kind":"value","warnings":[{"category":type(z.message).__name__,"message":str(z.message)}for z in w]}
       row["output_metadata"]=observe(lambda:metadata(y))
       row["output_raw"]=observe(lambda:y.to_bytes().hex())
      except Exception as e:row["cast"]={"kind":"error","error":{"type":type(e).__name__,"message":str(e)}}
      row["after_metadata"]=observe(lambda:metadata(x))
      if y is not None and not y._released:y.release()
      if not x._released:x.release()
      rows.append(row)
   put(out/(role+"-audit.json"),session.audit())
  finally:session.close()
  t=json.loads((trace/"transport.json").read_bytes());transports.append(t)
  assert t["exit_code"]==0 and t["clean_eof"] and t["process_stopped"] and t["error"] is None and t["cleanup_errors"]==[]
  assert t["stderr"]["bytes"]==t["stdout_after_responses"]["bytes"]==0
  sys.path.pop(0)
  for name in list(sys.modules):
   if name=="heptatorch" or name.startswith("heptatorch."):del sys.modules[name]
  del session,L;gc.collect()
 assert len(rows)==16 and len(children)==2 and len(transports)==2
 for p,e in watched.items():assert pin(Path(p).read_bytes())==e
except BaseException as e:error={"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()}
result={"schema":"r47.current-complex-leaf-diagnostic-result.v1","status":"PASS_DIAGNOSTIC_EXECUTION_ONLY"if error is None else"FAIL_DIAGNOSTIC_EXECUTION","inputs":q,"observations":rows,"children":children,"transports":transports,"error":error,"elapsed_seconds":time.monotonic()-started,"cpu_seconds":time.process_time()-cpu,"complete_original3043":False,"qualification":False,"metadata_errors":sum(r["before_metadata"]["kind"]=="error"for r in rows),"cast_errors":sum(r["cast"]["kind"]=="error"for r in rows),"watched_inputs":watched}
rp=put(out/"REPORT.json",result);print(json.dumps({"report":rp,"status":result["status"],"cases":len(rows),"metadata_errors":result["metadata_errors"],"cast_errors":result["cast_errors"],"elapsed_seconds":result["elapsed_seconds"]},sort_keys=True),flush=True)
signal.alarm(0)
raise SystemExit(0 if error is None else 1)
