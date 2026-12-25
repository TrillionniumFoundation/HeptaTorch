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

import re,collections
q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);cp=put(O/"CONTROLLER.py",q["program"].encode());qp=put(O/"REQUEST.json",enc({k:v for k,v in q.items()if k!="program"}));directory_watch={}
def j(e):return json.loads(read(e["path"],e))
def audit(event,args):
 if event.startswith(("subprocess.","socket.","os.exec","os.spawn"))or event in("os.system","os.fork","os.forkpty"):raise AssertionError(("read-only scope inventory",event))
 if event=="open":
  p,mode,flags=args;w=isinstance(mode,str)and any(c in mode for c in"wax+")or isinstance(flags,int)and bool(flags&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND))
  if w:assert isinstance(p,(str,bytes,os.PathLike))and Path(p).absolute().is_relative_to(O)
sys.addaudithook(audit)
RR="tools/current_runtime/source/runtime.hepta";MR="tools/current_runtime/source/manifest.json";PRE="tools/current_runtime/source/";BR="tools/current_runtime/build.py"
H=j(q["unary_handoff"]);UH=j(H["creator_handoff"]);B=j(UH["base_plan"]);V=j(B["frozen_V8_plan"])
Q=j(UH["request"]);raw=read(Q["reused_static_controller"]["path"],Q["reused_static_controller"]).decode()
wanted={"members","own","calls","source_bytes","checkmem","unit_callers","unit_records","count_caps"}
f={n.name:ast.get_source_segment(raw,n)for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)and n.name in wanted};assert set(f)==wanted
for v in f.values():exec(compile(v,"fixed-static-reader","exec"),globals())
exec(compile(read(V["original_framing_functions"]["path"],V["original_framing_functions"]),"frozen-frames","exec"),globals())
CS,common,client=source_bytes(B["actual_common4392"])
M=types.ModuleType("existing_source_parser");M.__file__=str(Path(CS["candidate"])/BR);exec(compile(common[BR],M.__file__,"exec"),M.__dict__)
base,bc,defs=mapped_forward(M,common,client,B["whole_actual_common_to_final_inverse"],RR,PRE)
back,backc,_=mapped_inverse(M,base,bc,B["whole_actual_common_to_final_inverse"],RR,PRE)
assert back==common and backc==client and bc==client and{r:pin(b)for r,b in base.items()}==B["final82"]
P,U,S,owners=checkmem(M,base,"frozen4396-reader");assert P["functions"]==4396 and calls(M,U)==24165
rows={};queue=list(q["targets"]);seen=set();units=unit_records(U)
while queue:
 n=queue.pop(0)
 if n in seen:continue
 seen.add(n);b=P["definitions"][n];owner=owners[n]
 rows[n]=dict(file=put(O/"functions"/(n+".hepta"),b),owner=owner,ABI=repr(P["signatures"][n]),callees=[x.decode()for x in M.CALL.findall(b)],callers=unit_callers(M,U,n))
 if n in q["targets"]:
  for key in rows[n]["callers"]:
   co,fn=key.split("::",1);assert units[co][2]["definitions"][fn]==P["definitions"][fn];queue.append(fn)
# All fixed self-guard ingredients remain opaque except the already independently proved F32/rank predicates.
for n in q["guard_bodies"]:
 if n not in rows:
  b=P["definitions"][n];rows[n]=dict(file=put(O/"functions"/(n+".hepta"),b),owner=owners[n],ABI=repr(P["signatures"][n]),callees=[x.decode()for x in M.CALL.findall(b)],guard_body_only=True)
frozen={n:dict(common_before=pin(M.parse_source(common[RR])["definitions"][n]),current=pin(P["definitions"][n]),existing_stages=B["whole_actual_common_to_final_inverse"]["changed_functions"].get(n))for n in q["targets"]}
boundarypin=put(O/"COMPLETE_CURRENT_PREIMAGES_AND_EXISTING_STAGES.json",enc(frozen))
finish_watch();ap=put(O/"ALL_INPUTS.json",enc(watch))
R=dict(status="READONLY_CURRENT_F32_NAN_PRELU_AND_OWNER16_SHARED_FORWARD_INTAKE_NO_NEW_QUALIFICATION",controller=cp,request=qp,unary_independent_review=q["unary_handoff"],frozen_base=UH["base_plan"],actual_common=B["actual_common4392"],complete82_14_common_roundtrip=True,functions=4396,external_calls=24165,rows=rows,owner16=count_caps(U)["scan3920v1_16"],current_whole_contexts=boundarypin,source_summary=S,all_inputs=ap,no_source_or_cold_or_behavior=True,no_HIA_transform_or_capacity_claim=True)
rp=put(O/"REPORT.json",enc(R));print(json.dumps(dict(report=rp,rows={n:rows[n]for n in q["targets"]},owner16=R["owner16"],context=boundarypin),sort_keys=True),flush=True)
