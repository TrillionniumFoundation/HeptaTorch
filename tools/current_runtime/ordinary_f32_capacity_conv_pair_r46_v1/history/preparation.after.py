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

q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);put(O/"CONTROLLER.py",q["program"].encode());put(O/"REQUEST.json",enc({k:v for k,v in q.items()if k!="program"}))
d=q["delta"];compile(d["after"],str(O/"COLD_CONTROLLER.py"),"exec")
inverse=d["after"]
for e in reversed(d["edits"]):assert inverse.count(e["after"])==1;inverse=inverse.replace(e["after"],e["before"],1)
assert inverse.startswith(d["instrumented_prefix"]);inverse=d["original_prefix"]+inverse[len(d["instrumented_prefix"]):];assert inverse==d["original"]
before=put(O/"COLD_CONTROLLER.before.py",d["original"].encode());after=put(O/"COLD_CONTROLLER.py",d["after"].encode());dp=put(O/"CONTROLLER_WHOLE_INVERSE.json",enc(dict(before_file=before,after_file=after,**d)))
request=put(O/"COLD_REQUEST.json",enc(q["cold_request"]));r=put(O/"REPORT.json",enc(dict(status="PASS_COLD_CONTROLLER_PREPARATION_ONLY",controller=after,request=request,whole_inverse=dp,no_source_or_cold_or_native_execution=True)));print(json.dumps(dict(report=r,controller=after,request=request,whole_inverse=dp),sort_keys=True))
