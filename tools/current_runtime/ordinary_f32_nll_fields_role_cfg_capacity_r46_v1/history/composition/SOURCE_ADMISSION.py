import collections,copy,hashlib,json,re,types
from pathlib import Path
def _pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def _enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def compose(read,q):
 def j(e):return json.loads(read(e["path"],e))
 E=q["parent"];A=types.ModuleType("frozen_CE_NLL_parent");A.__file__=E["helper"]["path"];exec(compile(read(A.__file__,E["helper"]),A.__file__,"exec"),A.__dict__)
 PB,PS,PK=A.admit(read,j(E["request"])["admission"]);assert PS==j(E["source"])and PB==j(E["program"])and PK==j(E["cold"])
 C=Path(PS["candidate"]);T=Path(PS["client14"]);before={r:read(C/r,e)for r,e in PS["after"].items()};clients={r:read(T/r,e)for r,e in PS["client_after"].items()}
 assert len(before)==82 and len(clients)==14
 assert {p.relative_to(C).as_posix()for p in C.rglob("*")if p.is_file()}==set(before)and {p.relative_to(T).as_posix()for p in T.rglob("*")if p.is_file()}==set(clients)
 rr="tools/current_runtime/source/runtime.hepta";mr="tools/current_runtime/source/manifest.json";br="tools/current_runtime/build.py";prefix="tools/current_runtime/source/"
 M=types.ModuleType("original_builder");M.__file__=str(C/br);exec(compile(before[br],M.__file__,"exec"),M.__dict__);assert M.LIMITS==q["limits"]==PS["limits"]
 mf=json.loads(before[mr]);raw,units,summary=M.check_sources(mf,C/prefix,read);P=M.parse_source(raw);defs=P["definitions"]
 assert len(defs)==4368 and summary["units_planned"]==64
 owners={n:e["name"]for e,b,p in units if e["name"]not in M.SUPPORT for n in p["definitions"]};um={e["name"]:(e,b,p)for e,b,p in units}
 V=q["transform"];R=j(V["report"]);D=j(V["derivation"]);saved=j(V["proof"])
 assert R["status"]=="PASS_WHOLE_NLL_FIELDS_ROLE_CFG_SYMBOLIC_COMPOSITION"and R["derivation"]==V["derivation"]and R["proof"]==D["proof"]==V["proof"]
 assert R["parent_source"]==D["sources"]["ce_v11"]==E["source"]and D["transform"]==V["module"]and D["modules"]==V["modules"]and D["root_proof"]==V["root_proof"]
 G=types.ModuleType("complete_NLL_composition");G.__file__=V["module"]["path"];exec(compile(read(G.__file__,V["module"]),G.__file__,"exec"),G.__dict__)
 mods={}
 for name,e in V["modules"].items():
  z=types.ModuleType(name);z.__file__=e["path"];exec(compile(read(e["path"],e),e["path"],"exec"),z.__dict__);mods[name]=z
 root=j(V["root_proof"]);rootafter=read(root["after"]["path"],root["after"]).decode();assert defs[G.ROOT]==read(root["before"]["path"],root["before"])
 names=set(G.PRIVATE)|{G.ROOT};assert set(D["functions"])==names
 sd=D["scope"]["ce_v11"];assert sd["source"]==E["source"]
 for n,e in sd["complete_support"].items():assert defs[n]==read(e["path"],e)and owners[n]==e["owner"]
 for n in names:assert sorted(a for a,c in P["calls"].items()if n in c)==sd["actual_callers"][n]
 texts={n:defs[n].decode()for n in names};produced,added_text,proof,stats=G.produce(texts,mods["fields"],mods["role"],mods["cfg"],rootafter)
 assert _enc(proof)==read(V["proof"]["path"],V["proof"])and stats==D["stats"]==R["cfg_stats"]
 changes={};scope={};added={n:b.encode()for n,b in added_text.items()};new_owner={n:"layernorm_interface_r46_v1"for n in added}
 for n in sorted(names):
  row=D["functions"][n];old=defs[n];new=produced[n].encode()
  assert old==read(row["before"]["path"],row["before"])and old.decode()==row["whole_before"]and owners[n]==row["owner"]
  assert new==read(row["after"]["path"],row["after"])and new.decode()==row["whole_after"]
  changes[n]=new;scope[n]={"owner":owners[n],"direct_callers":sd["actual_callers"][n],"scope":"original_NLL_dtype0_entry_and_bounded_classnll_guard","all_effects_and_error_paths_preserved":True}
 for n,b in added.items():assert D["new_functions"][n]==R["new_functions"][n]and D["new_functions"][n]["owner"]==new_owner[n]and read(D["new_functions"][n]["path"],D["new_functions"][n])==b
 gate=mods["fields"].blocks(texts[G.OWNER])[1]["select"]["text"];assert gate==sd["owner_gate"]==mods["fields"].blocks(produced[G.OWNER])[1]["select"]["text"]
 targetblocks=mods["cfg"].split_function(texts[G.ROOT])[1];edges={n:[m[1]for m in re.finditer(r"(\w+)\([^()]*\)",ls[-1])]if not ls[-1].startswith("  ret(")else[]for n,ps,ls in targetblocks}
 assert edges["nll_contiguous_start"]==["nll_order_outer","done"];seen=set();todo=["start"]
 while todo:
  n=todo.pop()
  if n in seen:continue
  seen.add(n);todo.extend(t for t in edges[n]if(n,t)!=("nll_contiguous_start","nll_order_outer"))
 assert not set(G.ROOT_BLOCKS)&seen
 for line in ('nv24:u64 = const() {"value":63270}','nv26:u64 = const() {"value":0}','nv25:bool = compare.eq(nv20,nv24)','nv27:bool = compare.eq(nv23,nv26)','nv28:bool = bool.and(nv25,nv27)'):assert line in gate
 changed_units=sorted({owners[n]for n in changes}|set(new_owner.values()));assert changed_units==["layernorm_interface_r46_v1","scan3920v1_15"];after=dict(before)
 for n,new in changes.items():
  old=defs[n];ur=prefix+um[owners[n]][0]["path"]
  for r in(rr,ur):assert after[r].count(old)==1;after[r]=after[r].replace(old,new,1)
 export_delta={}
 for n,b in added.items():
  ur=prefix+um[new_owner[n]][0]["path"];old_export=re.search(rb"^exports\([^\n]*\)\n",after[ur],re.M).group()
  new_export=old_export[:-2]+b","+n.encode()+b")\n";assert after[ur].count(old_export)==1
  if ur not in export_delta:export_delta[ur]={"before":old_export.decode()}
  export_delta[ur]["after"]=new_export.decode()
  after[ur]=after[ur].replace(old_export,new_export,1)+b;after[rr]+=b
 NP=M.parse_source(after[rr]);assert set(NP["definitions"])==set(defs)|set(added)
 assert all(NP["signatures"][n]==P["signatures"][n]for n in defs)and all(NP["definitions"][n]==changes.get(n,b)for n,b in defs.items())
 for n in defs:
  if n not in changes:assert NP["calls"][n]==P["calls"][n]
 assert NP["calls"][mods["fields"].HELPER]=={"getw"}
 assert all(NP["definitions"][n]==b for n,b in added.items())
 nm=copy.deepcopy(mf);nm["name"]+="_f32_nll_composed_fields_role_cfg_r46_v1";nm.pop("expected_native_sha256",None)
 for entry in nm["units"]:
  if entry["name"]in changed_units:
   ur=prefix+entry["path"];UP=um[entry["name"]][2];NU=M.parse_source(after[ur],unit=True)
   assert NU["imports"]==UP["imports"]and all(NU["signatures"][n]==v for n,v in UP["signatures"].items())
   assert NU["exports"]==UP["exports"]+[n for n in added if new_owner[n]==entry["name"]]
   for n in UP["definitions"]:assert NU["calls"][n]==NP["calls"][n]
   entry["sha256"]=_pin(after[ur])["sha256"];entry.pop("expected_object_sha256",None)
 nm["runtime"].update({k:NP[k]for k in("functions","blocks","instructions")});nm["runtime"]["sha256"]=_pin(after[rr])["sha256"];after[mr]=_enc(nm)
 inverse=dict(after)
 for n in reversed(list(added)):
  b=added[n];ur=prefix+um[new_owner[n]][0]["path"]
  for r in(rr,ur):assert inverse[r].endswith(b)and inverse[r].count(b)==1;inverse[r]=inverse[r][:-len(b)]
 for ur,d in export_delta.items():assert inverse[ur].count(d["after"].encode())==1;inverse[ur]=inverse[ur].replace(d["after"].encode(),d["before"].encode(),1)
 for n,new in changes.items():
  ur=prefix+um[owners[n]][0]["path"]
  for r in(rr,ur):assert inverse[r].count(new)==1;inverse[r]=inverse[r].replace(new,defs[n],1)
 im=copy.deepcopy(nm);im["name"]=mf["name"];im["runtime"]=mf["runtime"];im["units"]=mf["units"];im.pop("expected_native_sha256",None)
 if "expected_native_sha256"in mf:im["expected_native_sha256"]=mf["expected_native_sha256"]
 assert _enc(im)==before[mr];inverse[mr]=_enc(im);assert inverse==before
 return dict(PB=PB,PS=PS,PK=PK,M=M,before=before,clients=clients,after=after,inverse=inverse,changes=changes,added=added,proof=proof,parsed=NP,parent_parsed=P,owners=owners,units=um,summary=summary,manifest=nm,scope=scope,definitions=defs,changed_units=changed_units,typed_imports=[],removed_imports={},new_owner=new_owner,export_delta=export_delta)
def admit_source(read,q):
 V=compose(read,q);S=json.loads(read(q["source"]["path"],q["source"]));M=V["M"];C=Path(S["candidate"]);T=Path(S["client14"])
 assert S["status"]=="PASS_SOURCE_ONLY"and not S["behavior_qualified"]and S["functions"]==4370 and S["unit_count"]==64
 assert S["after"]=={r:_pin(b)for r,b in V["after"].items()}and S["client_after"]==V["PS"]["client_after"]and S["limits"]==M.LIMITS
 assert {p.relative_to(C).as_posix()for p in C.rglob("*")if p.is_file()}==set(V["after"])and {p.relative_to(T).as_posix()for p in T.rglob("*")if p.is_file()}==set(V["clients"])
 for r,b in V["after"].items():assert read(C/r,S["after"][r])==b
 for r,b in V["clients"].items():assert read(T/r,S["client_after"][r])==b
 D=json.loads(read(S["derivation"]["path"],S["derivation"]));assert D["parent"]==q["parent"]and D["transform"]==q["transform"]and D["export_header_delta"]==V["export_delta"]
 for r,b in V["inverse"].items():assert read(D["inverse82"][r]["path"],D["inverse82"][r])==b
 for r,b in V["clients"].items():assert read(D["inverse14"][r]["path"],D["inverse14"][r])==b
 assert read(D["proof"]["path"],D["proof"])==_enc(V["proof"])
 for n,b in V["changes"].items():
  row=D["functions"][n];assert row["owner"]==V["owners"][n]and read(row["before"]["path"],row["before"])==V["definitions"][n]and read(row["after"]["path"],row["after"])==b
 assert set(D["new_functions"])==set(V["added"])
 for n,b in V["added"].items():
  row=D["new_functions"][n];assert row["owner"]==V["new_owner"][n]and read(row["path"],row)==b
 raw,units,summary=M.check_sources(V["manifest"],C/"tools/current_runtime/source",read)
 assert raw==V["after"]["tools/current_runtime/source/runtime.hepta"]and summary==S["source_summary"]and summary["module_dependencies"]==V["summary"]["module_dependencies"]
 owners={n:e["name"]for e,b,p in units if e["name"]not in M.SUPPORT for n in p["definitions"]};assert owners==dict(V["owners"],**V["new_owner"])
 external=0
 for e,b,p in units:
  prior=V["units"][e["name"]][2];assert p["imports"]==prior["imports"]
  assert p["exports"]==prior["exports"]+[n for n,u in V["new_owner"].items()if u==e["name"]]
  assert all(p["signatures"][n]==v for n,v in prior["signatures"].items())
  for n,cs in prior["calls"].items():assert p["calls"][n]==(V["parsed"]["calls"][n]if n in V["changes"]else cs)
  external+=sum(sum(t.decode()in p["imports"]for t in M.CALL.findall(body))for body in p["definitions"].values())
 assert external==S["external_calls_after"]==24143
 proof={"status":"PASS_FULL_PARENT82_CLIENT14_INVERSE_AND_NLL_COMPOSED_EFFECTS","transform":q["transform"],"all4368_old_ABIs_owners_preserved":True,"two_new_same_owner_helpers":True,"all14limits_and_module_edges_unchanged":True,"all_imported_ABIs_unchanged":True,"all14clients_unchanged":True,"all_stages_whole_inverses_and_effects_replayed":True,"no_behavior_or_capacity_inheritance":True,"behavior_qualified":False}
 return S,V["PB"],V["PS"],V["PK"],proof
