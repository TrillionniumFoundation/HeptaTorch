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
client_root=Path(q["client"])/"heptatorch"
assert sorted(p.name for p in client_root.iterdir()if p.is_file())==sorted(q["client_pins"])
for name,want in q["client_pins"].items():
 p=client_root/name;b,v=read(p);assert pin(b)==want;wat[str(p)]=v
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
shapes=((),(0,),(2,),(2,2),(1,2,2),(1,1,2,2))
def description(node):return None if node is None else {"class":type(node).__name__,"name":node.name()}
for i,(shape,destination,source_kind)in enumerate(itertools.product(shapes,("untracked","nonleaf","self"),("leaf","mul"))):
 row={"case":[list(shape),destination,source_kind],"status":"RUNNING"};trace=O/("case-%02d"%i)/"trace";s=h.TensorSession(q["binary"],expected_sha256=q["pins"][q["binary"]]["sha256"],trace_directory=trace);reader=Reader(s.native)
 try:
  n=1
  for d in shape:n*=d
  data=torch.arange(1,n+1,dtype=torch.float32).reshape(shape)
  x=s.tensor(data.tolist(),requires_grad=True);rx=data.clone().requires_grad_()
  source,rsource=(x,rx)if source_kind=="leaf"else(x*2,rx*2)
  if destination=="untracked":dst=s.tensor((data+4).tolist());rdst=data+4
  elif destination=="nonleaf":dst=x*3;rdst=rx*3
  else:dst=source*3;rdst=rsource*3;source,rsource=dst,rdst
  row["phase"]="first_copy";dst.copy_(source);rdst.copy_(rsource)
  row["first_value"]={"native":hm(dst),"torch":tm(rdst)};assert row["first_value"]["native"]==row["first_value"]["torch"]
  row["phase"]="first_grad_fn";raw=reader.owner()["bytes"];g=dst.grad_fn;rg=rdst.grad_fn;again=dst.grad_fn;r_again=rdst.grad_fn
  row["first_node"]={"native":description(g),"torch":description(rg),"native_repeated_identity":again is g,"torch_repeated_identity":r_again is rg,"native_identity":list(g._identity)}
  assert description(g)==description(rg)and (again is g)==(r_again is rg)and g is not None
  after=reader.owner()["bytes"];assert after==raw;row["first_query_complete_owner_unchanged"]=True;row["first_query_owner"]=put("case-%02d/query-first-owner.zlib"%i,zlib.compress(raw,9))
  row["phase"]="second_copy";dst.copy_(source);rdst.copy_(rsource);g2=dst.grad_fn;rg2=rdst.grad_fn
  row["second_node"]={"native":description(g2),"torch":description(rg2),"native_same_as_held":g2 is g,"torch_same_as_held":rg2 is rg,"held_native":description(g),"held_torch":description(rg),"native_identity":list(g2._identity)}
  assert description(g2)==description(rg2)and(g2 is g)==(rg2 is rg)and description(g)==description(rg)
  row["phase"]="no_grad_copy"
  with h.no_grad():dst.copy_(source)
  with torch.no_grad():rdst.copy_(rsource)
  g3=dst.grad_fn;rg3=rdst.grad_fn
  row["nograd_node"]={"native":description(g3),"torch":description(rg3),"native_same_as_held":g3 is g2,"torch_same_as_held":rg3 is rg2}
  assert description(g3)==description(rg3)and(g3 is g2)==(rg3 is rg2)
  row["final_value"]={"native":hm(dst),"torch":tm(rdst)};assert row["final_value"]["native"]==row["final_value"]["torch"]
  row["phase"]="backward";loss=dst.sum();rloss=rdst.sum();loss.backward();rloss.backward()
  row["gradient"]={"native":hm(x.grad),"torch":tm(rx.grad)};assert row["gradient"]["native"]==row["gradient"]["torch"]
  row["phase"]="post_backward_query";raw=reader.owner()["bytes"];g4=dst.grad_fn;rg4=rdst.grad_fn;row["post_backward_node"]={"native":description(g4),"torch":description(rg4),"native_same_as_held":g4 is g3,"torch_same_as_held":rg4 is rg3}
  assert description(g4)==description(rg4)and(g4 is g3)==(rg4 is rg3);assert reader.owner()["bytes"]==raw;row["post_backward_query_complete_owner_unchanged"]=True;row["post_backward_query_owner"]=put("case-%02d/query-backward-owner.zlib"%i,zlib.compress(raw,9))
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
report={"status":"PASS"if passed==len(rows)else"FAILURES_PRESERVED","cases":rows,"passed":passed,"failed":len(rows)-passed,"case_count":len(rows),"frames":sum(r.get("transport",{}).get("completed_frames",0)for r in rows),"torch_version":torch.__version__,"torch_commit":torch.version.git_version,"all_input_bytes_and_nine_fields_unchanged":True,"native":q["pins"][q["binary"]]}
rp=put("REPORT.json",enc(report));put("INPUTS.json",enc(wat))
print(json.dumps({k:v for k,v in report.items()if k!="cases"}|{"report":rp,"failures":[{k:v for k,v in r.items()if k in("case","phase","error")}for r in rows if r["status"]!="PASS"]},sort_keys=True),flush=True)
