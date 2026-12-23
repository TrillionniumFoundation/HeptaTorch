import hashlib,importlib.util,itertools,json,os,stat,struct,sys,zlib
from pathlib import Path
q=json.load(sys.stdin);O=Path(q["root"]);O.mkdir(parents=True,mode=0o700,exist_ok=False)
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def read(p):
 p=Path(p);assert p.is_absolute()and not any(t.is_symlink()for t in(p,*p.parents))
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  a={k:str(getattr(os.fstat(f.fileno()),k))for k in F};b=f.read();assert a=={k:str(getattr(os.fstat(f.fileno()),k))for k in F}
 assert a=={k:str(getattr(p.lstat(),k))for k in F};return b,{**pin(b),"physical":a}
def enc(v):return(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def put(name,b):
 p=O/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return {"path":str(p),**pin(b)}
wat={}
for p,v in q["pins"].items():
 b,w=read(p);assert pin(b)==v;wat[p]=w
for p in Path(q["client"]).rglob("*.py"):wat[str(p)]=read(p)[1]
put("controller.py",q["controller"].encode());put("request.json",enc(q))
sys.path.insert(0,q["client"]);import heptatorch as h
import torch
lock=json.loads(read(q["oracle_lock"])[0])["oracle"];assert torch.__version__==lock["version"]and torch.version.git_version==lock["git_commit"];assert torch.backends.cpu.get_cpu_capability()=="AVX2"
spec=importlib.util.spec_from_file_location("owned_observer",q["observer"]);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class Reader(m.OwnerSession):
 def __init__(self,n):self.pid=n._process.pid;self.process=n._process;self.base=None
 def poll(self):return self.process.poll()
def hm(t):
 if t is None:return None
 p=t.metadata();return {"raw":t.to_bytes().hex(),"shape":list(p.shape),"stride":list(p.strides),"offset":t.storage_offset(),"version":p.version,"requires_grad":p.requires_grad,"leaf":p.is_leaf}
def tm(t):
 if t is None:return None
 return {"raw":t.detach().contiguous().numpy().tobytes().hex(),"shape":list(t.shape),"stride":list(t.stride()),"offset":t.storage_offset(),"version":t._version,"requires_grad":t.requires_grad,"leaf":t.is_leaf}
def word(b,p):assert 0<=p<=len(b)-8;return struct.unpack_from("<Q",b,p)[0]
rows=[]
operations={"add":lambda l,r:l+r,"sub":lambda l,r:l-r,"mul":lambda l,r:l*r,"div":lambda l,r:l/r}
for i,(method,kind,operation,position)in enumerate(itertools.product(("narrow","as_strided"),("leaf","mul"),operations,("left","right","both"))):
 row={"case":[method,kind,operation,position],"status":"RUNNING"};trace=O/("case-%02d"%i)/"trace";s=h.TensorSession(q["binary"],expected_sha256=q["pins"][q["binary"]]["sha256"],trace_directory=trace);reader=Reader(s.native)
 try:
  x=s.tensor([[1.,2.,3.,4.],[5.,6.,7.,8.]],requires_grad=True);rx=torch.tensor([[1.,2.,3.,4.],[5.,6.,7.,8.]],requires_grad=True)
  t,r=(x,rx)if kind=="leaf"else(x*2,rx*2)
  v,rv=(t.narrow(1,1,2),r.narrow(1,1,2))if method=="narrow"else(t.as_strided((2,2),(4,1),1),r.as_strided((2,2),(4,1),1))
  alias=t.detach();alias.fill_(3.)
  with torch.no_grad():r.fill_(3.)
  z=s.tensor([[2.,3.,4.,5.],[6.,7.,8.,9.]],requires_grad=True);rz=torch.tensor([[2.,3.,4.,5.],[6.,7.,8.,9.]],requires_grad=True)
  u,ru=(z,rz)if kind=="leaf"else(z*2,rz*2)
  w,rw=(u.narrow(1,1,2),ru.narrow(1,1,2))if method=="narrow"else(u.as_strided((2,2),(4,1),1),ru.as_strided((2,2),(4,1),1))
  za=u.detach();za.fill_(4.)
  with torch.no_grad():ru.fill_(4.)
  c=s.tensor([[2.,5.],[3.,7.]]);rc=torch.tensor([[2.,5.],[3.,7.]])
  lft,rgt,rlft,rrgt=(v,c,rv,rc)if position=="left"else(c,v,rc,rv)if position=="right"else(v,w,rv,rw)
  row["phase"]="operation";y,ry=operations[operation](lft,rgt),operations[operation](rlft,rrgt)
  row["result"]={"native":hm(y),"torch":tm(ry)};assert row["result"]["native"]==row["result"]["torch"]
  row["phase"]="sum";loss,rloss=y.sum(),ry.sum();own=reader.owner();raw=own["bytes"];row["owner_before_backward"]={**pin(raw),"archive":put("case-%02d/forward-owner.zlib"%i,zlib.compress(raw,9))}
  row["phase"]="backward";loss.backward();rloss.backward()
  row["gradient"]={"native":hm(x.grad),"torch":tm(rx.grad)};assert row["gradient"]["native"]==row["gradient"]["torch"]
  row["second_gradient"]={"native":hm(z.grad),"torch":tm(rz.grad)};assert row["second_gradient"]["native"]==row["second_gradient"]["torch"]
  assert s.audit();row["status"]="PASS"
 except Exception as e:row.update(status="FAIL",error={"type":type(e).__name__,"message":str(e),"native_status":getattr(e,"status",None)})
 finally:
  try:s.close()
  except Exception as e:row.update(status="FAIL",close_error=repr(e))
  if(trace/"transport.json").exists():
   row["transport"]=json.loads((trace/"transport.json").read_text())
   if row["transport"]["exit_code"]!=0 or not row["transport"]["clean_eof"]:row["status"]="FAIL"
 rows.append(row);put("case-%02d/RESULT.json"%i,enc(row))
assert all(read(p)[1]==w for p,w in wat.items());passed=sum(r["status"]=="PASS"for r in rows)
report={"status":"PASS"if passed==len(rows)else"FAIL","cases":rows,"passed":passed,"failed":len(rows)-passed,"case_count":len(rows),"frames":sum(r.get("transport",{}).get("completed_frames",0)for r in rows),"torch_version":torch.__version__,"torch_commit":torch.version.git_version,"all_input_bytes_and_nine_fields_unchanged":True,"native":q["pins"][q["binary"]]}
rp=put("REPORT.json",enc(report));put("INPUTS.json",enc(wat))
print(json.dumps({k:v for k,v in report.items()if k!="cases"}|{"report":rp,"failures":[{k:v for k,v in r.items()if k in("case","phase","error")}for r in rows if r["status"]!="PASS"]},sort_keys=True),flush=True)
