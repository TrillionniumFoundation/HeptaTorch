import argparse,contextlib,hashlib,json,os,stat,sys,traceback,warnings
from pathlib import Path
p=argparse.ArgumentParser()
for k in("backend","plan","output"):p.add_argument("--"+k,required=True)
p.add_argument("--native");p.add_argument("--client14");a=p.parse_args()
P=json.loads(Path(a.plan).read_bytes());O=Path(a.output);O.mkdir(parents=True,exist_ok=False);N=a.backend=="native";F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,v):
 b=enc(v)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
def bind(p):
 p=Path(p).resolve();s=p.stat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1;ph={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert ph=={k:str(getattr(p.stat(),k))for k in F};v=dict(**pin(b),physical=ph);assert str(p)not in watch or watch[str(p)]==v;watch[str(p)]=v
if N:
 sys.path.insert(0,a.client14);import heptatorch as L
 from heptatorch._native import NativeError
else:
 import torch as L
 L.set_num_threads(1);L.set_num_interop_threads(1)
 for f in [L.__file__,L._C.__file__,L.version.__file__,Path(L.__file__).parent/"lib/libtorch_cpu.so",Path(L.__file__).parent/"lib/libc10.so"]:bind(f)
def value(t):return t.tolist()if N else t.detach().tolist()
def rawhex(t):return t.to_bytes().hex()if N else bytes(t.detach().contiguous().reshape(-1).view(L.uint8).tolist()).hex()
def category(e):
 if e is None:return None
 m=str(e)
 if "status 5"in m or "Trying to backward through the graph a second time"in m:return "freed"
 if "has been modified by an inplace operation"in m or "status 6"in m:return "version"
 return "other"
rows=[]
for c in P["cases"]:
 D=O/c["id"];D.mkdir();s=None;ledger=[];audits=[];row={"id":c["id"],"spec":c};stage="session"
 try:
  if N:
   s=L.TensorSession(a.native,expected_sha256=P["native"]["sha256"],trace_directory=D/"trace",timeout=10)
   original=s._wrap
   def tracked_wrap(r,*,rankn=False):
    previous=s._tensors.get(r.value);t=original(r,rankn=rankn)
    if previous is None:ledger.append({"tensor":t,"handle":t._handle,"rankn":bool(t._rankn)})
    return t
   s._wrap=tracked_wrap;audits.append(s.audit())
  def make(v,req=True):return L.tensor(v,dtype=L.float64,requires_grad=req,**({"session":s}if N else{}))
  x=make([[-0.5,0.25],[0.75,-0.125]]);y=make([[0.125,0.25],[0.5,0.375]])
  stage="forward";kind=c["source"]
  if kind=="leaf":target=x
  elif kind=="untracked":target=make([[0.125,0.25],[0.5,0.375]],False)
  elif kind=="add":target=x+y
  elif kind=="sub":target=x-y
  elif kind=="mul":target=x*y
  elif kind=="div":target=x/y
  elif kind=="relu":target=x.relu()
  elif kind=="neg":target=-x
  elif kind=="sum":target=x.sum()
  elif kind=="mean":target=x.mean()
  elif kind=="clone":target=x.clone()
  elif kind=="copy":target=x.clone()
  elif kind=="axis_sum":target=x.sum(dim=1)
  elif kind=="axis_mean":target=x.mean(dim=1)
  elif kind=="matmul":target=x@y
  elif kind=="transpose":target=x.transpose(0,1)
  elif kind=="reshape":target=x.reshape(4)
  elif kind=="expand":target=x.select(0,0).reshape(1,2).expand(2,2)
  elif kind=="square":target=x.square()
  elif kind=="abs":target=x.abs()
  elif kind=="select":target=x.select(0,0)
  elif kind=="narrow":target=x.narrow(0,0,1)
  else:raise AssertionError(kind)
  product=target*y if kind=="untracked"else target*target
  loss=product.sum();named={"input":x,"other":y,"source":target,"product":product,"loss":loss}
  for t in (target,product,loss):
   if c["retain"] and t.requires_grad:t.retain_grad()
  seed=None if c["seed"]=="implicit"else make(1.0,False)
  def snapshot():
   out={}
   for name,t in named.items():
    g=t.grad
    out[name]={"data":value(t),"raw_hex":rawhex(t),"shape":list(t.shape),"stride":list(t.stride()),"offset":t.storage_offset(),"version":t._version,"gradient":None if g is None else{"data":value(g),"raw_hex":rawhex(g),"shape":list(g.shape),"stride":list(g.stride()),"offset":g.storage_offset(),"requires_grad":g.requires_grad,"is_leaf":g.is_leaf}}
   return out
  semantic={"snapshots":[snapshot()],"error":None};row["semantic"]=semantic
  if N:audits.append(s.audit())
  stage="mutation"
  copy_source=y if c["source_requires_grad"]else y.detach()
  semantic["copy_identity"] = target.copy_(copy_source) is target
  semantic["snapshots"].append(snapshot())
  stage="final_backward";caught=None
  try:loss.backward(seed)
  except RuntimeError as e:caught=e
  actual=category(caught);assert actual==c["expected_error"],(actual,str(caught))
  semantic["error"]=None if caught is None else{"type":type(caught).__name__,"category":actual,"message":str(caught)}
  row["error_detail"]=None if caught is None else{"type":type(caught).__name__,"message":str(caught),"native_status":getattr(caught,"status",None)}
  semantic["snapshots"].append(snapshot())
  if N:audits.append(s.audit())
  row["status"]="PASS_DIAGNOSTIC_CASE"
 except BaseException as e:row.update(status="FAIL_DIAGNOSTIC_CASE",stage=stage,error={"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()})
 finally:
  if N and s is not None:
   try:
    releases=[]
    for entry in reversed(ledger):
     t=entry["tensor"];already=t._released
     if not already:t.release()
     releases.append(dict(handle=entry["handle"],already_released=already))
    audits.append(s.audit());revoked=[]
    for handle in sorted({e["handle"]for e in ledger}):
     try:s.native.command(96,handle,4)
     except NativeError as e:assert e.status==1;revoked.append(dict(handle=handle,status=e.status))
     else:raise AssertionError("public owner leaked")
    row["lifetime"]=dict(audits=audits,releases=releases,revoked=revoked,all_handles_revoked=True);row["cleanup_audit"]=True
   except BaseException as e:row["cleanup_error"]={"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()}
   s.close();row["transport"]=json.loads((D/"trace/transport.json").read_bytes())
 rows.append(row);put(D/"REPORT.json",row)
if N:assert not any(k=="torch"or k.startswith("torch.")for k in sys.modules)
for p in list(watch):bind(p)
report=dict(status="COMPLETE_BRANCH_ORDER_POPULATION_CAPTURED",backend=a.backend,module=L.__file__,version=getattr(L,"__version__",None),cases=rows,passed=sum(x["status"]=="PASS_DIAGNOSTIC_CASE"for x in rows),oracle_inputs=watch,all_oracle_inputs_bytes_and_nine_fields_unchanged=True)
put(O/"REPORT.json",report);print(json.dumps(dict(backend=a.backend,executed=len(rows),passed=report["passed"])),flush=True)
