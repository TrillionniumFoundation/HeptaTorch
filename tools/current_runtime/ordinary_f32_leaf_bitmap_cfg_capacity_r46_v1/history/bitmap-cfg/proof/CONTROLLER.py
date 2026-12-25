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
put(O/"CONTROLLER.py",q["program"].encode());put(O/"REQUEST.json",enc({k:v for k,v in q.items()if k not in("program","transform")}))
def j(e):return json.loads(read(e["path"],e))
S=j(q["source"]);C=Path(S["candidate"]);T=Path(S["client14"]);source={r:read(C/r,e)for r,e in S["after"].items()};client={r:read(T/r,e)for r,e in S["client_after"].items()}
assert len(source)==82 and len(client)==14 and S["functions"]==4374 and S["status"]=="PASS_SOURCE_ONLY"
M=types.ModuleType("original_builder");M.__file__=str(C/"tools/current_runtime/build.py");exec(compile(source["tools/current_runtime/build.py"],M.__file__,"exec"),M.__dict__)
mf=json.loads(source["tools/current_runtime/source/manifest.json"]);raw,units,summary=M.check_sources(mf,C/"tools/current_runtime/source",read);P=M.parse_source(raw);assert summary==S["source_summary"]and M.LIMITS==S["limits"]
owners={n:e["name"]for e,b,p in units if e["name"]not in M.SUPPORT for n in p["definitions"]}
gpin=put(O/"CFG_TRANSFORM.py",read(q["cfg"]["path"],q["cfg"]));G=types.ModuleType("complete_opaque_CFG_projection");G.__file__=gpin["path"];exec(compile(read(gpin["path"],gpin),G.__file__,"exec"),G.__dict__)
tp=put(O/"TRANSFORM.py",q["transform"].encode());A=types.ModuleType("complete_leaf_CFG_composition");A.__file__=tp["path"];exec(compile(read(tp["path"],tp),A.__file__,"exec"),A.__dict__)
name=A.NAME;old=P["definitions"][name];assert old==read(q["expected_before"]["path"],q["expected_before"])
bind=j(q["bitmap_proof"])["bindings"]["base3e377"];caller="normalization_activation_local32_r46_v1"
assert sorted(a for a,cs in P["calls"].items()if name in cs)==[caller]==bind["actual_unique_caller"]and read(bind["caller"]["path"],bind["caller"])==P["definitions"][caller]
after,effect,stats=A.produce(old.decode(),G);new=after.encode();NP=M.parse_source(raw.replace(old,new,1))
assert NP["signatures"]==P["signatures"]and NP["calls"]==P["calls"]
assert all(NP["definitions"][n]==(new if n==name else b)for n,b in P["definitions"].items())
assert owners[name]=="normalization_activation_interop_low_r46_v1"
bp=put(O/"before"/(name+".hepta"),old);ap=put(O/"after"/(name+".hepta"),new);cp=put(O/"scope"/(caller+".hepta"),P["definitions"][caller])
ep=put(O/"EFFECT_EQUIVALENCE.json",enc(effect));dp=put(O/"DERIVATION.json",enc({"source":q["source"],"parent_derivation":S["derivation"],"target":name,"owner":owners[name],"transform":tp,"cfg_transform":gpin,"before":bp,"after":ap,"proof":ep,"unique_actual_caller":caller,"complete_actual_caller":cp,"original_bitmap_proof":q["bitmap_proof"],"all_original_typed_ABI_and_actual_call_graph_unchanged":True,"all_remaining4373_function_bodies_unchanged":True}))
finish_watch();rp=put(O/"REPORT.json",enc({"status":"PASS_FULL_F32_LEAF_CFG_EFFECT_AND_CONTROL_PROJECTION","source":q["source"],"derivation":dp,"proof":ep,"transform":tp,"cfg_transform":gpin,"before":bp,"after":ap,"stats":stats,"all82_source14_client_inputs_reread":True,"all_original_kind0_dtype0_rank4_gates_preserved":True,"all_original_memory_call_FP_checked_events_preserved":True,"source_candidate_pass":False,"cold65_pass":False,"native_or_Torch_executed":False,"behavior_qualified":False,"all_inputs":put(O/"ALL_INPUTS.json",enc(watch))}))
print(json.dumps({"report":rp,"derivation":dp,"proof":ep,"transform":tp,"cfg_transform":gpin,"before":bp,"after":ap,"stats":stats},sort_keys=True),flush=True)
