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

names=q["names"];rows={}
for n in names:
 assert n in defs and n in owners,n
 b=defs[n];p=I.parse_whole(b.decode());row={"owner":owners[n],"pin":pin(b),"file":put(O/"functions"/(n+".hepta"),b),"ABI":repr(agg["signatures"][n]),"blocks":len(p["order"]),"operations":sum(len(v["ops"])for v in p["blocks"].values()),"loop_blocks":loop_blocks(p),"callers":rev.get(n,[]),"callees":sorted(set(t.decode()for t in M.CALL.findall(b)))}
 row["direct_guards"]=[{"block":bn,"whole":op["line"],"arguments":op["args"]}for bn in p["order"]for op in p["blocks"][bn]["ops"]if op["op"]=="call"and op["attrs"].get("function")in("valid_f32","public_f32")]
 row["dtype_named_callees"]=[v for v in row["callees"]if any(t in v.lower()for t in("f64","rankn","rank64","geometry"))]
 rows[n]=row
support_names=sorted(set(n for row in rows.values()for n in row["dtype_named_callees"]if n.startswith(("r43_local_getw_","f64selection_state_word"))))
supports={}
for n in support_names:
 b=defs[n];supports[n]={"pin":pin(b),"file":put(O/"raw-word-callees"/(n+".hepta"),b),"owner":owners[n],"ABI":repr(agg["signatures"][n])}
finish_watch();ap=put(O/"ALL_INPUTS.json",enc(watch))
r={"status":"READONLY_COMPLETE_SELF_GUARDED_LOOP_INTAKE_NO_SCOPE_OR_TRANSFORM_QUALIFICATION","controller":cp,"request":qp,"functions":rows,"raw_word_callee_candidates":supports,"all_inputs":ap,"complete_actual_common_roundtrip":True,"frozen_functions":agg["functions"],"source_files":len(files),"clients":len(clients),"no_source_cold_native_or_Torch":True,"no_changes_or_machine_gain":True}
rp=put(O/"REPORT.json",enc(r));print(json.dumps({"report":rp,"functions":{n:{"owner":v["owner"],"pin":v["pin"],"callees":v["dtype_named_callees"],"blocks":v["blocks"],"operations":v["operations"],"loops":v["loop_blocks"]}for n,v in rows.items()}}),flush=True)

prior_root=Path("OPERATOR_HOME/.local/state/hepta-runtime-mac-worker/jobs")/q["previous_parser_failure"]["job_id"]
prior_files={}
for name in ("request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"):
 data=read(prior_root/name);prior_files[name]={"path":str(prior_root/name),**pin(data)}
prior=json.loads(read(prior_root/"stdin.bin"));old_program=prior["program"];new_program=q["program"]
old_line='for n,v in rows.items()}),flush=True)';new_line='for n,v in rows.items()}}),flush=True)'
base_new=new_program[:new_program.index("\\n__REPAIR_SECTION__\\n")] if "\\n__REPAIR_SECTION__\\n" in new_program else new_program
assert old_program.count(old_line)==1
fixed_old=old_program.replace(old_line,new_line)
assert new_program.startswith(fixed_old)
repaired=put(O/"PARSER_ERROR_COMPLETE_INVERSE.json",enc({"original_program":old_program,"fixed_prefix":fixed_old,"full_new_program":new_program,"one_literal_replacement":[old_line,new_line],"old_request":{k:v for k,v in prior.items()if k!="program"},"new_request":{k:v for k,v in q.items()if k!="program"},"original_authority_files":prior_files,"failure":q["previous_parser_failure"]}))
print(json.dumps({"complete_parser_repair":repaired}),flush=True)
