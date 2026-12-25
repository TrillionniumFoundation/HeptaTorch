import ast,copy,hashlib,json,os,stat,struct,subprocess,sys,time,traceback,types
from pathlib import Path
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=Path(p);assert p.is_absolute() and not any(x.is_symlink()for x in(p,*p.parents)),str(p)
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  st=os.fstat(f.fileno());assert stat.S_ISREG(st.st_mode)and st.st_nlink==1,str(p);ph={k:str(getattr(st,k))for k in F};b=f.read();assert ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in F}
 assert ph=={k:str(getattr(p.lstat(),k))for k in F},str(p)
 if isinstance(e,str):assert pin(b)["sha256"]==e,str(p)
 elif e:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 v=dict(**pin(b),physical=ph);assert str(p)not in watch or watch[str(p)]==v,str(p);watch[str(p)]=v;return b
def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(p)==b;return dict(path=str(p),**pin(b))
def finish_watch():
 for p,v in list(watch.items()):read(p,v)

q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);cp=put(O/"CONTROLLER.py",q["program"].encode());qp=put(O/"REQUEST.json",enc({k:v for k,v in q.items()if k!="program"}))
def j(e):return json.loads(read(e["path"],e))
H=j(q["handoff"]);IR=j(H["original_intake"]);D=j(H["full_delta"]);P=j(H["base_plan"]);VP=j(P["frozen_V8_plan"]);IV=j(H["complete_double_parent_inverse"])
rows={}
for n,v in IR["rows"].items():
 rows[n]={k:v[k]for k in("file","owner","ABI","callees")}
 rows[n]["caller_count"]=len(v["callers"])
 if n in("half_neg_previous_unary","native_softmin_protocol_nograd_neg"):rows[n]["callers"]=v["callers"]
def one(x):
 if isinstance(x,dict):return dict(type="dict",keys=list(x),first_item={k:(dict(type=type(v).__name__,keys=list(v)if isinstance(v,dict)else None,length=len(v)if isinstance(v,(dict,list,str))else None))for k,v in list(x.items())[:2]})
 return dict(type=type(x).__name__,length=len(x)if isinstance(x,(list,str))else None)
out=dict(rows=rows,stage={k:one(v)for k,v in D["stage"].items()},frames=VP["original_framing_functions"],common=P["actual_common4392"],base_plan=q["handoff"],inverse_framing={k:{s:one(v)for s,v in IV[k]["full_framing"].items()}for k in("actual_common4392","frozen_V8_NLL4396")})
finish_watch();ap=put(O/"ALL_INPUTS.json",enc(watch));out.update(controller=cp,request=qp,all_inputs=ap)
rp=put(O/"REPORT.json",enc(out));print(json.dumps(dict(report=rp,summary=out),sort_keys=True),flush=True)
