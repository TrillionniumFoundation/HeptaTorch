import hashlib,importlib.util,json,os,stat,struct,sys,zlib
from pathlib import Path
q=json.load(sys.stdin);F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def read(p):
 p=Path(p);assert p.is_absolute() and not any(t.is_symlink() for t in(p,*p.parents))
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb") as f:
  a={k:str(getattr(os.fstat(f.fileno()),k)) for k in F};b=f.read();assert a=={k:str(getattr(os.fstat(f.fileno()),k)) for k in F}
 assert a=={k:str(getattr(p.lstat(),k)) for k in F};return b,{**pin(b),"physical":a}
O=Path(q["root"]);O.mkdir(parents=True,mode=0o700,exist_ok=False)
def put(name,b):
 p=O/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return {"path":str(p),**pin(b)}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
wat={}
for p,v in q["pins"].items():
 b,w=read(p);assert pin(b)==v;wat[p]=w
for p in sorted(Path(q["client"]).rglob("*.py")):
 b,w=read(p);wat[str(p)]=w
put("controller.py",q["controller"].encode());put("request.json",enc(q))
sys.path.insert(0,q["client"]);import heptatorch as h
spec=importlib.util.spec_from_file_location("owned_observer",q["observer"]);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class Reader(m.OwnerSession):
 def __init__(self,n):self.pid=n._process.pid;self.process=n._process;self.base=None
 def poll(self):return self.process.poll()
rows=[]
for method in ("narrow","as_strided"):
 row={"method":method,"status":"DIAGNOSTIC_ONLY"};trace=O/method/"trace";s=h.TensorSession(q["binary"],trace_directory=trace,expected_sha256=q["pins"][q["binary"]]["sha256"]);reader=Reader(s.native);snapshots={};last={}
 def snap(name):
  own=reader.owner();b=own.pop("bytes");p=put(method+"/"+name+".owner.zlib",zlib.compress(b,9));snapshots[name]={**own,**pin(b),"header96_hex":b[:96].hex(),"archive":p};last[name]=b
 try:
  x=s.tensor([1.,2.,3.,4.],requires_grad=True);v=x.narrow(0,1,2) if method=="narrow" else x.as_strided((2,),(1,),1);alias=x.detach();row["handles"]={"x":x._handle,"view":v._handle,"alias":alias._handle};snap("before_fill")
  alias.fill_(3.);snap("after_fill");loss=v.sum();row["handles"]["loss"]=loss._handle;snap("after_sum_before_backward")
  try:
   loss.backward();row["backward"]="SUCCESS"
  except Exception as e:
   row["backward"]={"class":type(e).__name__,"message":str(e),"native_status":getattr(e,"status",None)}
  snap("after_backward");row["owner_unchanged_on_backward"]=last["after_sum_before_backward"]==last["after_backward"]
 except Exception as e:
  row["unexpected"]={"class":type(e).__name__,"message":str(e),"native_status":getattr(e,"status",None)}
 finally:
  row["snapshots"]=snapshots
  try:s.close();row["close"]="CLEAN"
  except Exception as e:row["close"]={"class":type(e).__name__,"message":str(e)}
  if (trace/"transport.json").exists():row["transport"]=json.loads((trace/"transport.json").read_text())
  if (trace/"frames.jsonl").exists():row["events"]=[json.loads(x)for x in(trace/"frames.jsonl").read_text().splitlines()]
 rows.append(row);put(method+"/OBSERVATION.json",enc(row))
assert all(read(p)[1]==v for p,v in wat.items())
report={"status":"COMPLETE_DIAGNOSTIC_OBSERVATION","normal_functional_qualification":False,"production_publication_permitted":False,"binary":q["pins"][q["binary"]],"markers":q["markers"],"all_input_bytes_and_nine_fields_unchanged":True,"cases":rows}
rp=put("REPORT.json",enc(report));put("INPUTS.json",enc(wat))
print(json.dumps({"status":report["status"],"report":rp,"cases":[{k:v for k,v in r.items()if k in("method","backward","unexpected","owner_unchanged_on_backward","close")}for r in rows]},sort_keys=True),flush=True)
