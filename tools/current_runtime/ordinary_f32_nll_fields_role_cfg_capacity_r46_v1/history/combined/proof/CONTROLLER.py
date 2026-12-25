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
q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);put(O/"CONTROLLER.py",q["program"].encode());put(O/"REQUEST.json",enc({k:v for k,v in q.items()if k not in("program","transform")}))
tp=put(O/"TRANSFORM.py",q["transform"].encode());G=types.ModuleType("composed_NLL_effects");exec(compile(q["transform"],tp["path"],"exec"),G.__dict__)
mods={};modulepins={}
for name,e in q["modules"].items():
 b=read(e["path"],e);cp=put(O/"modules"/(name+".py"),b);modulepins[name]=cp;v=types.ModuleType(name);v.__file__=cp["path"];exec(compile(b,cp["path"],"exec"),v.__dict__);mods[name]=v
root=json.loads(read(q["root_proof"]["path"],q["root_proof"]));rootold=read(root["before"]["path"],root["before"]);rootafter=read(root["after"]["path"],root["after"]).decode()
scopes={};savedbefore=None;produced=None
for label,sp in q["sources"].items():
 S=json.loads(read(sp["path"],sp));C=Path(S["candidate"]);T=Path(S["client14"]);src={r:read(C/r,e)for r,e in S["after"].items()};cl={r:read(T/r,e)for r,e in S["client_after"].items()};assert len(src)==82 and len(cl)==14
 br="tools/current_runtime/build.py";rr="tools/current_runtime/source/runtime.hepta";mr="tools/current_runtime/source/manifest.json";M=types.ModuleType("original_builder");M.__file__=str(C/br);exec(compile(src[br],M.__file__,"exec"),M.__dict__)
 P=M.parse_source(src[rr]);raw,units,summary=M.check_sources(json.loads(src[mr]),C/"tools/current_runtime/source",read);assert raw==src[rr]and summary==S["source_summary"]
 defs=P["definitions"];owners={n:e["name"]for e,b,p in units if e["name"]not in M.SUPPORT for n in p["definitions"]};names=set(G.PRIVATE)|{G.ROOT}
 before={n:defs[n].decode()for n in names};assert defs[G.ROOT]==rootold
 if savedbefore is None:
  savedbefore=before;produced=G.produce(before,mods["fields"],mods["role"],mods["cfg"],rootafter)
 else:assert before==savedbefore
 after,added,proof,stats=produced
 assert all(owners[n]=="layernorm_interface_r46_v1"for n in G.PRIVATE)and owners[G.ROOT]=="scan3920v1_15"
 assert not set(added)&set(defs)
 ownercallers=sorted(n for n,cs in P["calls"].items()if G.OWNER in cs);assert ownercallers==["layernorm_dispatch_saved_failure_r46_v1"]
 gate=mods["fields"].blocks(before[G.OWNER])[1]["select"]["text"]
 assert gate==mods["fields"].blocks(proof["stages"]["after_fields"][G.OWNER])[1]["select"]["text"]==mods["fields"].blocks(proof["stages"]["after_role"][G.OWNER])[1]["select"]["text"]
 for line in ('nv24:u64 = const() {"value":63270}','nv26:u64 = const() {"value":0}','nv25:bool = compare.eq(nv20,nv24)','nv27:bool = compare.eq(nv23,nv26)','nv28:bool = bool.and(nv25,nv27)'):assert line in gate

 targetblocks=mods["cfg"].split_function(before[G.ROOT])[1];edges={n:[m[1]for m in re.finditer(r"(\w+)\([^()]*\)",ls[-1])]if not ls[-1].startswith("  ret(")else[]for n,ps,ls in targetblocks}
 assert edges["nll_contiguous_start"]==["nll_order_outer","done"];seen=set();todo=["start"]
 while todo:
  n=todo.pop()
  if n in seen:continue
  seen.add(n);todo.extend(t for t in edges[n]if(n,t)!=("nll_contiguous_start","nll_order_outer"))
 assert not set(G.ROOT_BLOCKS)&seen
 transformed=src[rr]
 for n,text in after.items():assert transformed.count(defs[n])==1;transformed=transformed.replace(defs[n],text.encode(),1)
 for n,text in added.items():transformed+=text.encode()
 NP=M.parse_source(transformed);assert set(NP["definitions"])==set(defs)|set(added)and all(NP["signatures"][n]==P["signatures"][n]for n in defs)
 for n,b in defs.items():assert NP["definitions"][n]==(after[n].encode()if n in after else b)
 support={}
 allsupport=names|set(ownercallers)|set().union(*(P["calls"][n]for n in names))
 for n in sorted(allsupport):
  assert n in defs;support[n]=dict(owner=owners[n],**put(O/"support"/label/(n+".hepta"),defs[n]))
 scopes[label]={"source":sp,"actual_callers":{n:sorted(a for a,c in P["calls"].items()if n in c)for n in names},"complete_support":support,"owner_gate":gate,"classnll_guard":mods["fields"].blocks(before[G.ROOT])[1]["nll_contiguous_start"]["text"],"all_source82_client14_full_read":True,"summary":summary}
for e in q["independent_handoffs"].values():read(e["path"],e)
after,added,proof,stats=produced;functions={}
for n,b in savedbefore.items():
 functions[n]={"owner":"scan3920v1_15"if n==G.ROOT else"layernorm_interface_r46_v1","before":put(O/"before"/(n+".hepta"),b.encode()),"after":put(O/"after"/(n+".hepta"),after[n].encode()),"whole_before":b,"whole_after":after[n]}
new={n:dict(owner="layernorm_interface_r46_v1",**put(O/"new"/(n+".hepta"),text.encode()))for n,text in added.items()}
ep=put(O/"EFFECT_EQUIVALENCE.json",enc(proof));dp=put(O/"DERIVATION.json",enc({"sources":q["sources"],"modules":modulepins,"module_originals":q["modules"],"transform":tp,"root_proof":q["root_proof"],"independent_handoffs":q["independent_handoffs"],"functions":functions,"new_functions":new,"proof":ep,"scope":scopes,"stage_order":["closed-fixed-fields","bounded-role-subgraph","full-private-CFG-and-pure-reanalysis","original-five-classnll-guarded-blocks"],"stats":stats}))
finish_watch();rp=put(O/"REPORT.json",enc({"status":"PASS_WHOLE_NLL_FIELDS_ROLE_CFG_SYMBOLIC_COMPOSITION","derivation":dp,"proof":ep,"transform":tp,"modules":modulepins,"parent_source":q["sources"]["ce_v11"],"functions":{n:{"before":r["before"],"after":r["after"],"owner":r["owner"]}for n,r in functions.items()},"new_functions":new,"cfg_stats":stats,"all82_source14_client_full_read":True,"complete_classnll_F32_gate_dominance":True,"all_original_calls_reads_and_error_paths_preserved_by_ordered_effect_and_CFG_proofs":True,"independent_image_savings_not_added":True,"no_capacity_or_behavior_claim":True,"no_native_Torch_compiler_linker_execution":True,"all_inputs":put(O/"ALL_INPUTS.json",enc(watch))}))
print(json.dumps({"report":rp,"derivation":dp,"proof":ep,"transform":tp,"modules":modulepins,"functions":len(functions),"new_functions":new,"cfg_stats":stats},sort_keys=True),flush=True)
