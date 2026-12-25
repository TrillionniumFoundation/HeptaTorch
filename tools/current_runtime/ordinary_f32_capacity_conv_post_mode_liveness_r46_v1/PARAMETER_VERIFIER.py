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
put(O/"CONTROLLER.py",q["program"].encode());put(O/"REQUEST.json",enc({k:v for k,v in q.items()if k!="program"}))
S=json.loads(read(q["source"]["path"],q["source"]));bp=Path(S["candidate"])/"tools/current_runtime/build.py";B=types.ModuleType("frozen");B.__file__=str(bp);exec(compile(read(bp,S["after"]["tools/current_runtime/build.py"]),str(bp),"exec"),B.__dict__);runtime=read(S["runtime"]["path"],S["runtime"]);R=B.parse_source(runtime)
for n,d in q["projections"].items():assert d["before"].encode()==R["definitions"][n]
def blocks(f):
 h,tail=f.split("\nblock ",1);tail="block "+tail;assert tail.endswith("end\n");tail=tail[:-4]
 return h+"\n",{re.match(r"block ([A-Za-z0-9_]+)\(",p).group(1):p for p in re.split(r"(?=^block )",tail,flags=re.M)if p}
projection_pins={}
for name,d in q["projections"].items():
 bh,bb=blocks(d["before"]);ah,ab=blocks(d["after"]);assert bh==ah
 params={e["block"]:e for e in d["parameter_projection"]};assert set(params)==set(bb)==set(ab)
 entry=re.search(r"entry\((\w+)\)",bh).group(1)
 for n,pj in params.items():
  assert bb[n].splitlines()[0]=="block "+n+"("+",".join(x["name"]+":"+x["type"]for x in pj["before"])+")"
  assert[x for x in pj["before"]if x not in pj["removed"]]==pj["retained"]
  if n==entry:assert not pj["removed"]
  lines=["block "+n+"("+",".join(x["name"]+":"+x["type"]for x in pj["retained"])+")"]
  for z in bb[n].splitlines()[1:]:
   if z.strip().startswith(("branch ","jump ")):
    if z.strip().startswith("branch "):assert z.strip().split()[1]not in{x["name"]for x in pj["removed"]}
    def project(m):
     dst=m.group(1);args=m.group(2).split(",")if m.group(2)else[];pd=params[dst];assert len(args)==len(pd["before"])
     kept=[a for a,x in zip(args,pd["before"])if x in pd["retained"]]
     assert not(set(kept)&{x["name"]for x in pj["removed"]})
     return dst+"("+",".join(kept)+")"
    z=re.sub(r"([A-Za-z0-9_]+)\(([^()]*)\)",project,z)
   else:
    for gone in pj["removed"]:assert not re.search(r"\b"+re.escape(gone["name"])+r"\b",z)
   lines.append(z)
  assert"\n".join(lines)+"\n"==ab[n]
 assert q["definitions"][name]==d["after"]
 projection_pins[name]=put(O/"block-projections"/(name+".json"),enc(d))

source_q=q["source_request"]
source_q["derivation"]["live_parameter_projections"]=projection_pins
d=put(O/"DERIVATION.json",enc({"schema":"heptatorch.maxpool.complete-parameter-projection.r46.v1","source":q["source"],"projections":projection_pins,"entry_ABI_unchanged":True,"all_noncontrol_instructions_and_branch_conditions_byte_unchanged":True,"all_block_order_unchanged":True,"whole_function_inverse_recorded":True,"native_behavior_not_executed":True}))
source_q["evidence"].append(d)
rq=put(O/"SOURCE_REQUEST.json",enc(source_q))
r=put(O/"REPORT.json",enc({"status":"PASS_SOURCE_PROJECTION_ONLY","source_request":rq,"derivation":d,"projections":projection_pins,"counts":{n:sum(len(b["removed"])for b in v["parameter_projection"])for n,v in q["projections"].items()}}))
finish_watch();print(json.dumps({"report":r,"source_request":rq,"derivation":d,"projections":projection_pins},sort_keys=True))
