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
put(O/"CONTROLLER.py",q["program"].encode());put(O/"REQUEST.json",enc({k:v for k,v in q.items() if k!="program"}))
tp=put(O/"TRANSFORM.py",q["transform"].encode());T=types.ModuleType("complete_bitmap_transform");exec(compile(q["transform"],tp["path"],"exec"),T.__dict__)
before=read(q["function_source"]["path"],q["function_source"]);after,proof=T.transform(before);assert after==q["expected_after"].encode()
bindings={}
for label,key in (("common","source"),("base3e377","parent_source")):
 S=json.loads(read(q[key]["path"],q[key]));C=Path(S["candidate"]);BR="tools/current_runtime/build.py";RR="tools/current_runtime/source/runtime.hepta";MR="tools/current_runtime/source/manifest.json"
 M=types.ModuleType("original_builder");M.__file__=str(C/BR);exec(compile(read(C/BR,S["after"][BR]),M.__file__,"exec"),M.__dict__)
 R=M.parse_source(read(C/RR,S["after"][RR]));name="normalization_activation_leaf_header32_r46_v1"
 assert R["definitions"][name]==before
 caller=sorted(n for n,c in R["calls"].items() if name in c);assert caller==["normalization_activation_local32_r46_v1"]
 mf=json.loads(read(C/MR,S["after"][MR]));owners={}
 for u in mf["units"]:
  rel="tools/current_runtime/source/"+u["path"];raw=read(C/rel,S["after"][rel]);P=M.parse_source(raw,unit=True)
  if u["name"] in M.SUPPORT:continue
  if name in P["definitions"]:
   assert P["definitions"][name]==before;owners[name]=u["name"]
 assert owners[name]=="normalization_activation_interop_low_r46_v1"
 newruntime=read(C/RR,S["after"][RR]).replace(before,after,1);NR=M.parse_source(newruntime)
 assert NR["signatures"]==R["signatures"] and NR["calls"]==R["calls"] and set(NR["definitions"])==set(R["definitions"])
 assert all(NR["definitions"][n]==v for n,v in R["definitions"].items() if n!=name)
 bindings[label]=dict(source=q[key],function=dict(**pin(before),owner=owners[name]),actual_unique_caller=caller,caller=put(O/"support"/(label+"_normalization_activation_local32_r46_v1.hepta"),R["definitions"][caller[0]]),all_other_aggregate_function_bytes_unchanged=True,all_typed_ABI_and_actual_calls_identical=True)
bp=put(O/"before"/"normalization_activation_leaf_header32_r46_v1.hepta",before);ap=put(O/"after"/"normalization_activation_leaf_header32_r46_v1.hepta",after)
proof["before"]=bp;proof["after"]=ap;proof["transform"]=tp;proof["bindings"]=bindings;pp=put(O/"PROOF.json",enc(proof))
finish_watch()
rp=put(O/"REPORT.json",enc(dict(status="PASS_SOURCE_TEXT_ONLY_FULL_U64_BITMAP_AND_WHOLE_FUNCTION_INVERSE",source=q["source"],base_source=q["parent_source"],proof=pp,transform=tp,before=bp,after=ap,bindings=bindings,fields=38,old_instructions=proof["old_instructions"],new_instructions=proof["new_instructions"],no_source_candidate_or_native_execution=True,no_capacity_or_behavior_claim=True,all_inputs=put(O/"ALL_INPUTS.json",enc(watch)))))
print(json.dumps(dict(report=rp,proof=pp,transform=tp,before=bp,after=ap),sort_keys=True),flush=True)
