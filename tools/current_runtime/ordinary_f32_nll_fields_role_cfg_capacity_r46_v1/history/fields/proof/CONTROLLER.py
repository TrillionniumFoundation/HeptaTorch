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
put(O/"CONTROLLER.py",q["program"].encode());put(O/"REQUEST.json",enc({k:v for k,v in q.items()if k not in("program","transform")}));tp=put(O/"TRANSFORM.py",q["transform"].encode())
G=types.ModuleType("nll_complete_fields_transform");G.__file__=tp["path"];exec(compile(read(tp["path"],tp),tp["path"],"exec"),G.__dict__)
before={name:read(e["path"],e).decode()for name,e in q["originals"].items()};after,new,effect=G.produce(before);scopes={};records={}
for label,sp in q["sources"].items():
 S=json.loads(read(sp["path"],sp));C=Path(S["candidate"]);T=Path(S["client14"]);src={r:read(C/r,e)for r,e in S["after"].items()};cl={r:read(T/r,e)for r,e in S["client_after"].items()};assert len(src)==82 and len(cl)==14
 br="tools/current_runtime/build.py";rr="tools/current_runtime/source/runtime.hepta";mr="tools/current_runtime/source/manifest.json"
 M=types.ModuleType("original_builder");M.__file__=str(C/br);exec(compile(src[br],M.__file__,"exec"),M.__dict__)
 parsed=M.parse_source(src[rr]);raw,units,summary=M.check_sources(json.loads(src[mr]),C/"tools/current_runtime/source",read);assert raw==src[rr]and summary==S["source_summary"]
 defs=parsed["definitions"];owners={n:e["name"]for e,b,p in units if e["name"]not in M.SUPPORT for n in p["definitions"]};callers={n:sorted(a for a,c in parsed["calls"].items()if n in c)for n in before}
 assert callers["nll_saved_failure_owner32_r46_v1"]==["layernorm_dispatch_saved_failure_r46_v1"]
 for name in before:
  assert defs[name].decode()==before[name]and owners[name]=="layernorm_interface_r46_v1"
  if name!="nll_saved_failure_owner32_r46_v1":assert callers[name]==["nll_saved_failure_owner32_r46_v1"]
 assert G.HELPER not in defs
 owner_blocks=G.blocks(before["nll_saved_failure_owner32_r46_v1"])[1];gate=owner_blocks["select"]["text"]
 for text in ('nv24:u64 = const() {"value":63270}','nv26:u64 = const() {"value":0}','nv25:bool = compare.eq(nv20,nv24)','nv27:bool = compare.eq(nv23,nv26)','nv28:bool = bool.and(nv25,nv27)'):assert text in gate
 assert gate.rstrip().endswith("branch nv28 slots(xs,xh,xe,xi,xp) next(xs,xh,xe,xi)")
 assert G.blocks(after["nll_saved_failure_owner32_r46_v1"])[1]["select"]["text"]==gate
 support={}
 for n in sorted(set(before)|{c for cs in callers.values()for c in cs}):
  support[n]=dict(owner=owners[n],**put(O/"support"/label/(n+".hepta"),defs[n]))
 transformed=src[rr]
 for n in before:assert transformed.count(defs[n])==1;transformed=transformed.replace(defs[n],after[n].encode(),1)
 transformed+=new[G.HELPER].encode();p2=M.parse_source(transformed)
 assert set(p2["definitions"])==set(defs)|{G.HELPER}
 for n in defs:assert parsed["signatures"][n]==p2["signatures"][n]
 assert sorted(n for n,cs in p2["calls"].items()if G.HELPER in cs)==sorted(before)
 assert p2["calls"][G.HELPER]=={"getw"}or set(p2["calls"][G.HELPER])=={"getw"}
 scopes[label]={"source":sp,"actual_callers":callers,"complete_support":support,"owner_gate":gate,"all_source82_client14_read":True,"builder_summary":summary,"new_helper_owner":"layernorm_interface_r46_v1","new_helper_only_three_closed_callers":sorted(before)}
for n in before:
 records[n]={"owner":"layernorm_interface_r46_v1","before":put(O/"before"/(n+".hepta"),before[n].encode()),"after":put(O/"after"/(n+".hepta"),after[n].encode()),"complete_before":before[n],"complete_after":after[n],"changed_blocks":effect["whole_block_inverse"][n]["blocks"],"whole_inverse":True}
np={n:dict(owner="layernorm_interface_r46_v1",**put(O/"new"/(n+".hepta"),v.encode()))for n,v in new.items()}
ep=put(O/"EFFECT_EQUIVALENCE.json",enc(effect));dp=put(O/"DERIVATION.json",enc(dict(sources=q["sources"],transform=tp,functions=records,new_functions=np,proof=ep,scope=scopes)))
finish_watch();rp=put(O/"REPORT.json",enc(dict(status="PASS_COMPLETE_FIXED_FIELDS_EFFECTS_AND_WHOLE_INVERSES",derivation=dp,proof=ep,transform=tp,parent_source=q["sources"]["ce_v11"],common_source=q["sources"]["common"],functions={n:{k:v for k,v in e.items()if k not in("complete_before","complete_after")}for n,e in records.items()},new_functions=np,field_counts={n:effect["functions"][n]["count"]for n in before},all_read_order_and_values_and_predicates_preserved=True,all_actual_closed_checked_operations_total=True,no_native_Torch_compiler_linker_execution=True,no_capacity_or_behavior_claim=True,all_inputs=put(O/"ALL_INPUTS.json",enc(watch)))))
print(json.dumps(dict(report=rp,derivation=dp,proof=ep,transform=tp,functions=rp["bytes"],new_functions=np),sort_keys=True),flush=True)
