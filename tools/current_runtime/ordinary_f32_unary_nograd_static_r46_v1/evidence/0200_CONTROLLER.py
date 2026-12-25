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
def block_key(b):
 names={n:("param",i,t)for i,(n,t)in enumerate(b["params"])};ops=[]
 for i,o in enumerate(b["ops"]):
  ops.append((o["type"],o["op"],tuple(names[n]for n in o["args"]),o["rawattrs"]))
  names[o["dst"]]=("result",i,o["type"])
 term=b["term"]
 return enc(dict(params=[t for n,t in b["params"]],ops=ops,terminator_kind=term["kind"])).decode()
def loop_blocks(p):
 out=[]
 for start in p["order"]:
  seen=set();todo=[d for d,a in p["blocks"][start]["term"].get("edges",[])]
  while todo:
   n=todo.pop()
   if n==start:out.append(start);break
   if n in seen:continue
   seen.add(n);todo.extend(d for d,a in p["blocks"][n]["term"].get("edges",[]))
 return out

names=["half_neg_previous_unary","native_softmin_protocol_nograd_neg","wide_neg_previous_unary","native_softmin_protocol_mode","valid","valid_f32","terror","tensor_dtype","rankn_previous_valid","dptr","f64selection_state_word_v1","r43_local_getw_alpha_f64_partition_r39_v1","r43_local_getw_scan3920v1_05","unary_value"]
rows={}
for n in names:
 b=defs[n];p=I.parse_whole(b.decode())
 rows[n]=dict(owner=owners[n],pin=pin(b),file=put(O/"functions"/(n+".hepta"),b),ABI=repr(agg["signatures"][n]),callers=rev.get(n,[]),callees=sorted(set(t.decode()for t in M.CALL.findall(b))),blocks=len(p["order"]),operations=sum(len(z["ops"])for z in p["blocks"].values()),whole_CGF=p)
pair=names[:2];context={}
for n in pair:
 common=M.parse_source(B[RR])["definitions"][n];current=defs[n]
 assert pin(current)==q["expected_pair"][n]
 ctx=P["whole_actual_common_to_final_inverse"]["changed_functions"].get(n)
 if common==current:assert ctx is None
 else:assert ctx["whole_before"].encode()==common and ctx["whole_after"].encode()==current
 context[n]=dict(whole_common=common.decode(),whole_frozen=current.decode(),existing_complete_context=ctx,identity=common==current)
contexts=put(O/"WHOLE_COMMON4392_TO_FROZEN_CONTEXT.json",enc(context))
opaque={}
for n in("resize_inplace_geometry_admit_v1","record","tget","tnew","put4","object_address"):
 b=defs[n];opaque[n]=dict(owner=owners[n],pin=pin(b),ABI=repr(agg["signatures"][n]),read_from_existing_full_source=True,not_expanded_or_executed=True)
finish_watch();ap=put(O/"ALL_INPUTS.json",enc(watch))
r=dict(status="READONLY_UNARY_NOGRAD_PAIR_AND_SELF_GUARD_INTAKE",base=q["plan"],controller=cp,request=qp,rows=rows,contexts=contexts,opaque_unchanged_boundaries=opaque,all_inputs=ap,complete82_client14_actual_common_inverse=True,no_source_cold_native_Torch=True)
rp=put(O/"REPORT.json",enc(r))
print(json.dumps(dict(report=rp,contexts=contexts,all_inputs=ap,pair={n:dict(pin=rows[n]["pin"],owner=rows[n]["owner"],callers=rows[n]["callers"],same_as_actual_common=context[n]["identity"])for n in pair})),flush=True)
