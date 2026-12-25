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
original_parser=read(q["parser"]["path"],q["parser"]).decode();assert original_parser.count("(mutbuf|u64|bool|f32|f64)")==1
adapted_parser=original_parser.replace("(mutbuf|u64|bool|f32|f64)","(readbuf|mutbuf|u64|bool|f32|f64)")
pp=put(O/"READBUF_TYPED_PARSER.py",adapted_parser.encode())
parser_inverse=put(O/"READBUF_PARSER_COMPLETE_INVERSE.json",enc(dict(before=original_parser,after=adapted_parser,old=q["parser"],new=pp,edit=["(mutbuf|u64|bool|f32|f64)","(readbuf|mutbuf|u64|bool|f32|f64)"])))
I=types.ModuleType("typed_parser");I.__file__=pp["path"];exec(compile(adapted_parser,I.__file__,"exec"),I.__dict__)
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

rows={};excluded={};keys={}
for n,b in defs.items():
 calls=[t.decode()for t in M.CALL.findall(b)]
 if not({"valid_f32","public_f32"}&set(calls)):continue
 reason=[]
 if any(t in n.lower()for t in q["excluded_name_tokens"]):reason.append("already frozen or stopped-name boundary excluded from this screen")
 if n in q["excluded_names"]:reason.append("explicit frozen or other writer exclusion")
 if reason:excluded[n]=dict(owner=owners[n],pin=pin(b),reasons=reason);continue
 p=I.parse_whole(b.decode());lp=loop_blocks(p)
 file=put(O/"functions"/(n+".hepta"),b)
 gates=[dict(block=bn,whole=o["line"],callee=o["attrs"]["function"],arguments=o["args"])for bn,block in p["blocks"].items()for o in block["ops"]if o["op"]=="call"and o["attrs"].get("function")in("valid_f32","public_f32")]
 row=dict(owner=owners[n],pin=pin(b),file=file,ABI=repr(agg["signatures"][n]),blocks=len(p["blocks"]),instructions=sum(len(z["ops"])for z in p["blocks"].values()),loop_blocks=lp,guard_calls=gates,callers=rev.get(n,[]),callees=sorted(set(calls)),prefix=p["blocks"][p["entry"]]["raw"],scope_qualification=False)
 rows[n]=row;keys[n]={bn:block_key(p["blocks"][bn])for bn in p["order"]}
pairs=[]
ns=sorted(rows)
for i,a in enumerate(ns):
 for b in ns[i+1:]:
  if rows[a]["owner"]!=rows[b]["owner"]:continue
  common=[]
  for an,ak in keys[a].items():
   for bn,bk in keys[b].items():
    if ak==bk:common.append(dict(a_block=an,b_block=bn,operations=len(json.loads(ak)["ops"]),key_sha256=pin(ak.encode())["sha256"]))
  useful=sum(x["operations"]for x in common)
  if useful:pairs.append(dict(a=a,b=b,owner=rows[a]["owner"],matched_loop_blocks=common,rough_duplicate_operation_score=useful,not_a_semantic_or_savings_proof=True))
pairs.sort(key=lambda x:(-x["rough_duplicate_operation_score"],x["a"],x["b"]))
guards={}
for n in("valid","valid_f32","public_f32","tensor_dtype","rankn_previous_valid"):
 b=defs[n];guards[n]=dict(file=put(O/"guard-bodies"/(n+".hepta"),b),owner=owners[n],ABI=repr(agg["signatures"][n]))
original_controller=read(q["previous_controller"]["path"]).decode()
original_request=read(q["previous_request"]["path"])
assert original_controller.encode()==json.loads(read(Path("OPERATOR_HOME/.local/state/hepta-runtime-mac-worker/jobs")/q["failed_job"]/"stdin.bin"))["program"].encode()
assert json.loads(original_request)=={k:v for k,v in json.loads(read(Path("OPERATOR_HOME/.local/state/hepta-runtime-mac-worker/jobs")/q["failed_job"]/"stdin.bin")).items()if k!="program"}
original_files={}
job_root=Path("OPERATOR_HOME/.local/state/hepta-runtime-mac-worker/jobs")/q["failed_job"]
for name in("request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"):
 raw=read(job_root/name);original_files[name]=put(O/"preserved-failure"/name,raw)
assert b"v0:readbuf"in read(job_root/"stderr.log")
repair=put(O/"SCREEN_CONTROLLER_REQUEST_COMPLETE_INVERSE.json",enc(dict(controller_before=original_controller,controller_after=q["program"],request_before=original_request.decode(),request_after={k:v for k,v in q.items()if k!="program"},parser_inverse=parser_inverse,preserved_original_files=original_files,only_parser_type_support_changed=True)))
finish_watch();ap=put(O/"ALL_INPUTS.json",enc(watch))
report=dict(status="READONLY_SELF_GUARDED_F32_FULL_CONTROL_FLOW_SCREEN_NOT_SCOPE_QUALIFICATION",base_plan=q["plan"],functions=4396,source_files=82,clients=14,actual_common_roundtrip=True,candidates=rows,excluded=excluded,pairs=pairs,guard_bodies=guards,all_inputs=ap,controller=cp,request=qp,repair=repair,no_transform_or_new_helper=True,no_source_cold_native_or_Torch=True,no_machine_gain_claim=True)
rp=put(O/"REPORT.json",enc(report))
print(json.dumps(dict(report=rp,candidates={n:{k:r[k]for k in("owner","pin","blocks","instructions","loop_blocks")}for n,r in rows.items()},pairs=[{k:z[k]for k in("a","b","owner","rough_duplicate_operation_score")}for z in pairs[:30]],excluded_count=len(excluded),repair=repair),sort_keys=True),flush=True)
