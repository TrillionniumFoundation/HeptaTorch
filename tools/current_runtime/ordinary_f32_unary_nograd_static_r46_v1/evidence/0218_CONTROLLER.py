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

q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
cp=put(O/"CONTROLLER.py",q["program"].encode());qp=put(O/"REQUEST.json",enc({k:v for k,v in q.items()if k!="program"}))
def j(e):return json.loads(read(e["path"],e))
H=j(q["handoff"]);IR=j(H["original_intake"]);S=j(H["complete_scope"]);D=j(H["full_delta"]);INV=j(H["complete_double_parent_inverse"]);E=j(H["effect_proof"]);GP=j(H["self_guard_proof"]);P=j(H["base_plan"])
rows={}
for n,r in IR["rows"].items():
 b=read(r["file"]["path"],r["file"]);rows[n]=dict(r);rows[n]["copy"]=put(O/"functions"/(n+".hepta"),b)
for role,text in q["live_authority"].items():put(O/"intake-authority"/role,text.encode())
put(O/"PRESERVED_INITIAL_READ_FAILURE.json",enc(q["initial_read_failure"]))
def sketch(v):
 if isinstance(v,dict):return dict(type="dict",keys=list(v),sample={k:dict(type=type(x).__name__,length=len(x)if isinstance(x,(dict,list,str))else None)for k,x in list(v.items())[:10]})
 if isinstance(v,list):return dict(type="list",length=len(v),first=sketch(v[0])if v else None)
 return dict(type=type(v).__name__)
summary=dict(status="READONLY_UNARY_NOGRAD_REVIEW_INTAKE",controller=cp,request=qp,rows=rows,opaque=IR["opaque_unchanged_boundaries"],
 schema={name:sketch(obj)for name,obj in(("scope",S),("delta",D),("inverse",INV),("plan",P),("effects",E),("guards",GP))},
 inverse_records={k:sketch(v)for k,v in INV.items()},stage=sketch(D["stage"]),
 scopes=S["complete_actual_callers"],plan_actual_common=P["actual_common4392"],
 helpers=q["static_helpers"],no_source_cold_or_behavior=True)
finish_watch();ap=put(O/"ALL_INPUTS.json",enc(watch));summary["all_inputs"]=ap
rp=put(O/"REPORT.json",enc(summary));print(json.dumps(dict(report=rp,rows=rows,opaque=IR["opaque_unchanged_boundaries"],schema=summary["schema"],inverse_records=summary["inverse_records"],stage=summary["stage"],plan_actual_common=summary["plan_actual_common"]),sort_keys=True),flush=True)
