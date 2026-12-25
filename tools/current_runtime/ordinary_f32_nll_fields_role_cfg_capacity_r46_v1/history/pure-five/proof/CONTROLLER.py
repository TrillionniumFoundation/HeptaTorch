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
G=types.ModuleType("original_pure_effect_transform");G.__file__=q["transform"]["path"];exec(compile(read(G.__file__,q["transform"]),G.__file__,"exec"),G.__dict__)
root=json.loads(read(q["root_proof"]["path"],q["root_proof"]));rinv=json.loads(read(root["inverse"]["path"],root["inverse"]));read(root["proof"]["path"],root["proof"])
assert root["transform"]==q["transform"]and root["target"]=="classnll3410_backward_check"and root["status"]=="PASS_SCOPED_F32_RANK4_COMPLETE_FUNCTION_PURE_EQUIVALENCE"
names=list(q["private_four"])+[root["target"]];functions={};scopes={};trees={}
for label,sp in q["sources"].items():
 S=json.loads(read(sp["path"],sp));C=Path(S["candidate"]);T=Path(S["client14"]);src={r:read(C/r,e)for r,e in S["after"].items()};cl={r:read(T/r,e)for r,e in S["client_after"].items()}
 assert len(src)==82 and len(cl)==14
 br="tools/current_runtime/build.py";rr="tools/current_runtime/source/runtime.hepta";mr="tools/current_runtime/source/manifest.json"
 M=types.ModuleType("original_builder");M.__file__=str(C/br);exec(compile(src[br],M.__file__,"exec"),M.__dict__)
 whole=M.parse_source(src[rr]);raw,units,summary=M.check_sources(json.loads(src[mr]),C/"tools/current_runtime/source",read);assert raw==src[rr]and summary==S["source_summary"]
 defs=whole["definitions"];owners={n:e["name"]for e,b,p in units if e["name"]not in M.SUPPORT for n in p["definitions"]}
 callers={n:sorted(a for a,c in whole["calls"].items()if n in c)for n in names}
 for name in q["private_four"]:
  assert defs[name]==read(q["private_four"][name]["path"],q["private_four"][name])and owners[name]=="layernorm_interface_r46_v1"
 assert callers["nll_saved_failure_owner32_r46_v1"]==["layernorm_dispatch_saved_failure_r46_v1"]
 for name in q["private_four"]:
  if name!="nll_saved_failure_owner32_r46_v1":assert callers[name]==["nll_saved_failure_owner32_r46_v1"]
 assert defs[root["target"]]==read(root["before"]["path"],root["before"])and owners[root["target"]]==root["owner"]=="scan3920v1_15"
 assert callers[root["target"]]==root["original_direct_callers"]
 for name in names:
  if label=="common":functions[name]=defs[name]
  else:assert defs[name]==functions[name]
 owner_blocks={bn:"\n".join(lines)+"\n"for bn,p,lines in G.split_function(defs["nll_saved_failure_owner32_r46_v1"].decode())[1]}
 gate=owner_blocks["select"];assert 'nv24:u64 = const() {"value":63270}'in gate and 'nv26:u64 = const() {"value":0}'in gate and 'nv25:bool = compare.eq(nv20,nv24)'in gate and 'nv27:bool = compare.eq(nv23,nv26)'in gate and 'nv28:bool = bool.and(nv25,nv27)'in gate
 assert gate.rstrip().endswith("branch nv28 slots(xs,xh,xe,xi,xp) next(xs,xh,xe,xi)")
 support={}
 for name in sorted(set([c for cs in callers.values()for c in cs]+names)):
  support[name]=dict(owner=owners[name],**put(O/"support"/label/(name+".hepta"),defs[name]))
 scopes[label]=dict(source=sp,actual_callers=callers,complete_support=support,nll_owner_kind63270_dtype0_gate=gate,all_source82_client14_read=True,original_builder_summary=summary)
 trees[label]=(S,whole,owners)
target=root["target"];before=functions[target].decode();all_after,all_changes,_=G.transform_function(before)
bh,bb=G.split_function(before);ah,ab=G.split_function(all_after);assert bh==ah
chosen=set(root["changed_blocks"]);bmap={n:"\n".join(lines)+"\n"for n,p,lines in bb};amap={n:"\n".join(lines)+"\n"for n,p,lines in ab}
selected=before
for name in chosen:assert selected.count(bmap[name])==1;selected=selected.replace(bmap[name],amap[name],1)
assert selected.encode()==read(root["after"]["path"],root["after"])and rinv["whole_before"]==before and rinv["whole_after"]==selected
gate=bmap["nll_contiguous_start"];assert gate==rinv["complete_guard"]
assert 'nv16:u64 = const() {"value":63270}'in gate and 'nv18:u64 = const() {"value":0}'in gate and 'nv20:u64 = const() {"value":4}'in gate
assert 'nv17:bool = compare.eq(nv4,nv16)'in gate and 'nv19:bool = compare.eq(nv12,nv18)'in gate and 'nv21:bool = compare.eq(nv9,nv20)'in gate and 'nv23:bool = compare.ne(nv15,nv22)'in gate
assert 'nv24:bool = bool.and(nv17,nv19)'in gate and 'nv25:bool = bool.and(nv24,nv21)'in gate and 'nv26:bool = bool.and(nv25,nv23)'in gate
edges={n:[m[1]for m in re.finditer(r"(\w+)\([^()]*\)",lines[-1])]if not lines[-1].startswith("  ret(")else[]for n,p,lines in bb}
assert edges["nll_contiguous_start"]==["nll_order_outer","done"]
def reach(blocked):
 seen=set();todo=["start"]
 while todo:
  x=todo.pop()
  if x in seen:continue
  seen.add(x)
  todo += [y for y in edges[x]if (x,y)!=blocked]
 return seen
assert chosen<=reach(None)and not(chosen&reach(("nll_contiguous_start","nll_order_outer")))
records={};effects={};total=0
for name,raw in functions.items():
 old=raw.decode()
 if name==target:new=selected;changes=[x for x in all_changes if x["block"]in chosen]
 else:new,changes,_=G.transform_function(old)
 proof=G.verify_pair(old,new);old_blocks={n:"\n".join(ls)+"\n"for n,p,ls in G.split_function(old)[1]};new_blocks={n:"\n".join(ls)+"\n"for n,p,ls in G.split_function(new)[1]}
 changed=sorted(n for n in old_blocks if old_blocks[n]!=new_blocks[n])
 reverse=new
 for n in changed:assert reverse.count(new_blocks[n])==1;reverse=reverse.replace(new_blocks[n],old_blocks[n],1)
 assert reverse==old
 removed=old.count(" = ")-new.count(" = ");assert removed>=0;total+=removed
 records[name]=dict(owner=trees["common"][2][name],before=put(O/"before"/(name+".hepta"),raw),after=put(O/"after"/(name+".hepta"),new.encode()),changed_blocks=changed,removed_instructions=removed,whole_inverse=True,complete_before=old,complete_after=new,block_inverses={n:dict(before=old_blocks[n],after=new_blocks[n])for n in changed},changes=changes,scope="only_original_F32_gate_dominated_five_order_blocks"if name==target else"private_NLL_validator_from_original_kind63270_dtype0_owner_gate")
 effects[name]=proof
 assert trees["common"][1]["signatures"][name]==trees["ce_v11"][1]["signatures"][name]
ep=put(O/"EFFECT_EQUIVALENCE.json",enc(effects));dp=put(O/"DERIVATION.json",enc(dict(sources=q["sources"],transform=q["transform"],root_proof=q["root_proof"],functions=records,proof=ep,scope=scopes,complete_all_five_whole_inverses=True,guard_true_edge_dominates_root_changed_blocks=True,guard_full_bytes=gate,removed_instructions=total)))
finish_watch()
rp=put(O/"REPORT.json",enc(dict(status="PASS_FIVE_NLL_SCOPED_PURE_EFFECTS_WHOLE_INVERSES",derivation=dp,proof=ep,source=q["sources"]["common"],parent_source=q["sources"]["ce_v11"],transform=q["transform"],root_proof=q["root_proof"],functions={n:{k:v for k,v in row.items()if k in("owner","before","after","changed_blocks","removed_instructions","scope")}for n,row in records.items()},total_removed_instructions=total,all_source82_client14_read=True,no_source_candidate_or_native_Torch_compiler_linker_execution=True,no_capacity_or_behavior_claim=True,all_inputs=put(O/"ALL_INPUTS.json",enc(watch)))))
print(json.dumps(dict(report=rp,derivation=dp,proof=ep,total_removed_instructions=total,functions={n:row["removed_instructions"]for n,row in records.items()}),sort_keys=True),flush=True)
