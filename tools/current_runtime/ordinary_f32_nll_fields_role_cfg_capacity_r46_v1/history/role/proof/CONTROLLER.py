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
q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);put(O/"CONTROLLER.py",q["program"].encode());put(O/"REQUEST.json",enc({k:v for k,v in q.items()if k not in("program","transform")}));tp=put(O/"TRANSFORM.py",q["transform"].encode())
G=types.ModuleType("nll_role_factor");G.__file__=tp["path"];exec(compile(read(tp["path"],tp),tp["path"],"exec"),G.__dict__)
V=types.ModuleType("full_symbolic_integer_model");V.__file__=q["model_module"]["path"];exec(compile(read(V.__file__,q["model_module"]),V.__file__,"exec"),V.__dict__)
old=read(q["owner"]["path"],q["owner"]).decode();new,helper,delta=G.transform(old,old);effect=G.prove(old,new,helper,V.Model);scopes={}
for label,sp in q["sources"].items():
 S=json.loads(read(sp["path"],sp));C=Path(S["candidate"]);T=Path(S["client14"]);src={r:read(C/r,e)for r,e in S["after"].items()};cl={r:read(T/r,e)for r,e in S["client_after"].items()};assert len(src)==82 and len(cl)==14
 br="tools/current_runtime/build.py";rr="tools/current_runtime/source/runtime.hepta";mr="tools/current_runtime/source/manifest.json";M=types.ModuleType("original_builder");M.__file__=str(C/br);exec(compile(src[br],M.__file__,"exec"),M.__dict__)
 P=M.parse_source(src[rr]);raw,units,summary=M.check_sources(json.loads(src[mr]),C/"tools/current_runtime/source",read);assert raw==src[rr]and summary==S["source_summary"]
 defs=P["definitions"];owners={n:e["name"]for e,b,p in units if e["name"]not in M.SUPPORT for n in p["definitions"]};assert defs[G.OWNER].decode()==old and owners[G.OWNER]=="layernorm_interface_r46_v1"and G.HELPER not in defs
 callers=sorted(n for n,cs in P["calls"].items()if G.OWNER in cs);assert callers==["layernorm_dispatch_saved_failure_r46_v1"]
 gate=G.blocks(old)[1]["select"]["text"];assert gate==G.blocks(new)[1]["select"]["text"]
 for text in ('nv24:u64 = const() {"value":63270}','nv26:u64 = const() {"value":0}','nv25:bool = compare.eq(nv20,nv24)','nv27:bool = compare.eq(nv23,nv26)','nv28:bool = bool.and(nv25,nv27)'):assert text in gate
 assert gate.rstrip().endswith("branch nv28 slots(xs,xh,xe,xi,xp) next(xs,xh,xe,xi)")
 transformed=src[rr].replace(defs[G.OWNER],new.encode(),1)+helper.encode();N=M.parse_source(transformed);assert set(N["definitions"])==set(defs)|{G.HELPER}and all(N["signatures"][n]==P["signatures"][n]for n in defs)
 support={}
 for name in sorted({G.OWNER,*callers,*P["calls"][G.OWNER]}):
  assert name in defs;support[name]=dict(owner=owners[name],**put(O/"support"/label/(name+".hepta"),defs[name]))
 assert sorted(n for n,cs in N["calls"].items()if G.HELPER in cs)==[G.OWNER]
 scopes[label]={"source":sp,"owner":"layernorm_interface_r46_v1","actual_callers":callers,"owner_gate":gate,"complete_support":support,"whole_original_source82_client14_read":True,"source_summary":summary}

bp=put(O/"before"/(G.OWNER+".hepta"),old.encode());ap=put(O/"after"/(G.OWNER+".hepta"),new.encode());np=put(O/"new"/(G.HELPER+".hepta"),helper.encode());ep=put(O/"EFFECT_EQUIVALENCE.json",enc(effect));dp=put(O/"DERIVATION.json",enc({"sources":q["sources"],"transform":tp,"model_module":q["model_module"],"target":G.OWNER,"helper_name":G.HELPER,"before":bp,"after":ap,"new_helper":np,"whole_inverse":delta,"proof":ep,"scope":scopes}))
finish_watch();rp=put(O/"REPORT.json",enc({"status":"PASS_WHOLE_NLL_ROLE_SUBGRAPH_EFFECT_AND_CONTROL_EQUIVALENCE","derivation":dp,"proof":ep,"transform":tp,"model_module":q["model_module"],"parent_source":q["sources"]["ce_v11"],"before":bp,"after":ap,"new_helper":np,"owner":"layernorm_interface_r46_v1","complete_symbolic_paths":8,"all_original_reads_calls_and_failure_paths_preserved":True,"all_u64_inputs_and_arbitrary_opaque_call_results":True,"all_other_blocks_bytes_unchanged":True,"no_new_checked_operations":True,"no_native_Torch_compiler_linker_execution":True,"no_capacity_or_behavior_claim":True,"all_inputs":put(O/"ALL_INPUTS.json",enc(watch))}))
print(json.dumps({"report":rp,"derivation":dp,"proof":ep,"transform":tp,"before":bp,"after":ap,"new_helper":np},sort_keys=True),flush=True)
