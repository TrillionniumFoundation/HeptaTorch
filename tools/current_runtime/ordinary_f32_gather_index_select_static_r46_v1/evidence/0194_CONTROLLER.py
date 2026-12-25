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
import re
q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
cp=put(O/"CONTROLLER.py",q["program"].encode());qp=put(O/"REQUEST.json",enc({k:v for k,v in q.items()if k!="program"}))
def audit(event,args):
 if event.startswith(("subprocess.","socket.","os.exec","os.spawn"))or event in("os.system","os.fork","os.forkpty"):raise AssertionError(("readonly",event))
 if event=="open":
  p,m,f=args;write=(isinstance(m,str)and any(c in m for c in"wax+"))or isinstance(f,int)and bool(f&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND))
  if write:assert isinstance(p,(str,bytes,os.PathLike))and Path(p).absolute().is_relative_to(O)
 if event in("os.mkdir","os.remove","os.rmdir","os.chmod","os.chown","os.utime","os.truncate"):assert Path(args[0]).absolute().is_relative_to(O)
sys.addaudithook(audit)
def j(e):return json.loads(read(e["path"],e))
P=j(q["plan"]);VR=j(P["frozen_V8_plan"]);S=j(P["actual_common4392"])
ft=read(VR["original_framing_functions"]["path"],VR["original_framing_functions"]);at=ast.parse(ft)
assert all(isinstance(n,ast.FunctionDef)for n in at.body)and {n.name for n in at.body}=={"frame","render","source_frames","mapped_forward","mapped_inverse"}
exec(compile(ft,VR["original_framing_functions"]["path"],"exec"),globals())
B={p:read(Path(S["candidate"])/p,e)for p,e in S["after"].items()};CL={p:read(Path(S["client14"])/p,e)for p,e in S["client_after"].items()}
RR="tools/current_runtime/source/runtime.hepta";PRE="tools/current_runtime/source/";MR=PRE+"manifest.json";BR="tools/current_runtime/build.py"
assert len(B)==82 and len(CL)==14 and pin(B[BR])==q["builder"]
M=types.ModuleType("original_builder");M.__file__=str(Path(S["candidate"])/BR);exec(compile(B[BR],M.__file__,"exec"),M.__dict__)
files,clients,defs=mapped_forward(M,B,CL,P["whole_actual_common_to_final_inverse"],RR,PRE)
assert {p:pin(b)for p,b in files.items()}==P["final82"]and {p:pin(b)for p,b in clients.items()}==P["clients14"]
back,bc,bd=mapped_inverse(M,files,clients,P["whole_actual_common_to_final_inverse"],RR,PRE);assert back==B and bc==CL
mf=json.loads(files[MR]);agg=M.parse_source(files[RR]);assert agg["functions"]==4396
units=[(u,files[PRE+u["path"]],M.parse_source(files[PRE+u["path"]],unit=True))for u in mf["units"]]
owners={n:u["name"]for u,b,p in units if u["name"]not in M.SUPPORT for n in p["definitions"]}
I=types.ModuleType("typed_parser");I.__file__=q["parser"]["path"];exec(compile(read(I.__file__,q["parser"]),I.__file__,"exec"),I.__dict__)
rev={}
for u,raw,p in units:
 for n,b in p["definitions"].items():
  for target in set(t.decode()for t in M.CALL.findall(b)):
   rev.setdefault(target,[]).append(dict(name=n,owner=u["name"],pin=pin(b),ABI=repr(p["signatures"][n]),call_count=M.CALL.findall(b).count(target.encode())))

requested=q["names"];selected={}
for n in requested:
 b=defs[n];parsed=M.parse_source(files[RR]);u=owners[n]
 selected[n]=dict(body=b.decode(),file=put(O/"functions"/(n+".hepta"),b),owner=u,ABI=repr(parsed["signatures"][n]),callers=rev.get(n,[]),callees=sorted(set(t.decode()for t in M.CALL.findall(b))))
caller_bodies={}
for n,x in selected.items():
 for c in x["callers"]:
  key=c["owner"]+"::"+c["name"]
  if key not in caller_bodies:
   up=next(p for u,b,p in units if u["name"]==c["owner"])
   b=up["definitions"][c["name"]];assert pin(b)==c["pin"]
   caller_bodies[key]=dict(**c,file=put(O/"callers"/c["owner"]/(c["name"]+".hepta"),b),body=b.decode())
caps={}
for u,raw,p in units:
 if u["name"]in q["owners"]:
  caps[u["name"]]=dict(bytes=len(raw),functions=len(p["definitions"]),signatures=len(p["signatures"]),blocks=sum(len(re.findall(rb"(?m)^block ",v))for v in p["definitions"].values()),instructions=sum(len(re.findall(rb"(?m)^  [A-Za-z0-9_]+:[A-Za-z0-9_]+ = ",v))for v in p["definitions"].values()),unit=put(O/"units"/(u["name"]+".hepta"),raw))
finish_watch();ap=put(O/"ALL_INPUTS.json",enc(watch))
rp=put(O/"REPORT.json",enc(dict(status="READONLY_FULL_SELF_GUARD_BOUNDARY_INTAKE",selected=selected,callers=caller_bodies,unit_capacities=caps,base_plan=q["plan"],source_files=82,client_files=14,functions=4396,actual_common_roundtrip=True,all_inputs=ap,controller=cp,request=qp,scope_not_qualified=True,no_new_source_cold_native_Torch=True)))
print(json.dumps(dict(report=rp,unit_capacities=caps,selected={n:{k:v[k]for k in("file","owner","ABI","callers","callees")}for n,v in selected.items()}),sort_keys=True),flush=True)
