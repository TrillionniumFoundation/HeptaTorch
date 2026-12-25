import collections,copy,hashlib,json,types
from pathlib import Path
def _pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def _enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def compose(read,q):
 def j(e):return json.loads(read(e["path"],e))
 E=q["parent"];A=types.ModuleType("frozen_leaf_bitmap_parent");A.__file__=E["helper"]["path"];exec(compile(read(A.__file__,E["helper"]),A.__file__,"exec"),A.__dict__)
 PB,PS,PK=A.admit(read,j(E["request"])["admission"]);assert PS==j(E["source"])and PB==j(E["program"])and PK==j(E["cold"])
 C=Path(PS["candidate"]);T=Path(PS["client14"]);before={r:read(C/r,e)for r,e in PS["after"].items()};clients={r:read(T/r,e)for r,e in PS["client_after"].items()}
 assert len(before)==82 and len(clients)==14
 assert {p.relative_to(C).as_posix()for p in C.rglob("*")if p.is_file()}==set(before)and {p.relative_to(T).as_posix()for p in T.rglob("*")if p.is_file()}==set(clients)
 rr="tools/current_runtime/source/runtime.hepta";mr="tools/current_runtime/source/manifest.json";br="tools/current_runtime/build.py";prefix="tools/current_runtime/source/"
 M=types.ModuleType("original_builder");M.__file__=str(C/br);exec(compile(before[br],M.__file__,"exec"),M.__dict__);assert M.LIMITS==q["limits"]==PS["limits"]
 mf=json.loads(before[mr]);raw,units,summary=M.check_sources(mf,C/prefix,read);P=M.parse_source(raw);defs=P["definitions"]
 assert len(defs)==4374 and summary["units_planned"]==64
 owners={n:e["name"]for e,b,p in units if e["name"]not in M.SUPPORT for n in p["definitions"]};um={e["name"]:(e,b,p)for e,b,p in units}
 V=q["transform"];D=j(V["report"]);saved=j(V["proof"])
 assert D["transform"]==V["module"]and D["proof"]==V["proof"]and D["before"]==V["before"]and D["after"]==V["after"]and D["base_source"]==E["source"]
 G=types.ModuleType("complete_leaf_u64_bitmap");G.__file__=V["module"]["path"];exec(compile(read(G.__file__,V["module"]),G.__file__,"exec"),G.__dict__)
 name="normalization_activation_leaf_header32_r46_v1";un="normalization_activation_interop_low_r46_v1";caller="normalization_activation_local32_r46_v1"
 old=read(V["before"]["path"],V["before"]);assert defs[name]==old and owners[name]==un
 new,proof=G.transform(old);assert new==read(V["after"]["path"],V["after"])
 assert _enc(proof)==_enc({k:saved[k]for k in proof})
 assert saved["before"]==V["before"]and saved["after"]==V["after"]and saved["transform"]==V["module"]
 bind=saved["bindings"]["base3e377"];assert bind==D["bindings"]["base3e377"]and bind["source"]==E["source"]
 actual=sorted(n for n,c in P["calls"].items()if name in c);assert actual==[caller]==bind["actual_unique_caller"]
 assert read(bind["caller"]["path"],bind["caller"])==defs[caller]
 assert G.blockmap(old)["leaf32_fields"]==G.blockmap(new)["leaf32_fields"]and G.blockmap(old)["leaf32_gate"]==G.blockmap(new)["leaf32_gate"]
 scope={name:{"whole":_pin(old),"owner":un,"direct_callers":actual,"complete_gate":bind["caller"],"scope":"Existing kind0/dtype0 leaf gate dominates the only changed reserved_classify block."}}
 e,ub,UP=um[un];ur=prefix+e["path"];assert UP["definitions"][name]==old and ub.count(old)==raw.count(old)==1
 after=dict(before);after[rr]=raw.replace(old,new,1);after[ur]=ub.replace(old,new,1)
 NP=M.parse_source(after[rr]);NU=M.parse_source(after[ur],unit=True)
 assert NP["signatures"]==P["signatures"]and NP["calls"]==P["calls"]and set(NP["definitions"])==set(defs)
 assert NU["imports"]==UP["imports"]and NU["exports"]==UP["exports"]and NU["signatures"]==UP["signatures"]and NU["calls"]==UP["calls"]
 assert all(NP["definitions"][n]==(new if n==name else b)for n,b in defs.items())
 assert all(NU["definitions"][n]==(new if n==name else b)for n,b in UP["definitions"].items())
 nm=copy.deepcopy(mf);nm["name"]+="_f32_leaf_bitmap_r46_v1";nm.pop("expected_native_sha256",None)
 for entry in nm["units"]:
  if entry["name"]==un:entry["sha256"]=_pin(after[ur])["sha256"];entry.pop("expected_object_sha256",None)
 nm["runtime"].update({k:NP[k]for k in("functions","blocks","instructions")});nm["runtime"]["sha256"]=_pin(after[rr])["sha256"];after[mr]=_enc(nm)
 inverse=dict(after)
 for r in(rr,ur):assert inverse[r].count(new)==1;inverse[r]=inverse[r].replace(new,old,1)
 im=copy.deepcopy(nm);im["name"]=mf["name"];im["runtime"]=mf["runtime"];im["units"]=mf["units"];im.pop("expected_native_sha256",None)
 if "expected_native_sha256"in mf:im["expected_native_sha256"]=mf["expected_native_sha256"]
 assert _enc(im)==before[mr];inverse[mr]=_enc(im);assert inverse==before
 assert {r for r in after if after[r]!=before[r]}=={rr,mr,ur}
 return dict(PB=PB,PS=PS,PK=PK,M=M,before=before,clients=clients,after=after,inverse=inverse,changes={name:new},added={},proof=proof,parsed=NP,parent_parsed=P,owners=owners,units=um,summary=summary,manifest=nm,scope=scope,definitions=defs,changed_units=[un],typed_imports=[],removed_imports={},new_owner={})
def admit_source(read,q):
 V=compose(read,q);S=json.loads(read(q["source"]["path"],q["source"]));M=V["M"];C=Path(S["candidate"]);T=Path(S["client14"])
 assert S["status"]=="PASS_SOURCE_ONLY"and not S["behavior_qualified"]and S["functions"]==4374 and S["unit_count"]==64
 assert S["after"]=={r:_pin(b)for r,b in V["after"].items()}and S["client_after"]==V["PS"]["client_after"]and S["limits"]==M.LIMITS
 assert {p.relative_to(C).as_posix()for p in C.rglob("*")if p.is_file()}==set(V["after"])and {p.relative_to(T).as_posix()for p in T.rglob("*")if p.is_file()}==set(V["clients"])
 for r,b in V["after"].items():assert read(C/r,S["after"][r])==b
 for r,b in V["clients"].items():assert read(T/r,S["client_after"][r])==b
 D=json.loads(read(S["derivation"]["path"],S["derivation"]));assert D["parent"]==q["parent"]and D["transform"]==q["transform"]
 for r,b in V["inverse"].items():assert read(D["inverse82"][r]["path"],D["inverse82"][r])==b
 for r,b in V["clients"].items():assert read(D["inverse14"][r]["path"],D["inverse14"][r])==b
 assert read(D["proof"]["path"],D["proof"])==_enc(V["proof"])
 for n,b in V["changes"].items():
  row=D["functions"][n];assert row["owner"]==V["owners"][n]and read(row["before"]["path"],row["before"])==V["definitions"][n]and read(row["after"]["path"],row["after"])==b
 assert not D["new_functions"]
 raw,units,summary=M.check_sources(V["manifest"],C/"tools/current_runtime/source",read)
 assert raw==V["after"]["tools/current_runtime/source/runtime.hepta"]and summary==S["source_summary"]and summary["module_dependencies"]==V["summary"]["module_dependencies"]
 owners={n:e["name"]for e,b,p in units if e["name"]not in M.SUPPORT for n in p["definitions"]};assert owners==V["owners"]
 external=0
 for e,b,p in units:
  prior=V["units"][e["name"]][2];assert p["imports"]==prior["imports"]and p["exports"]==prior["exports"]and p["signatures"]==prior["signatures"]and p["calls"]==prior["calls"]
  external+=sum(sum(t.decode()in p["imports"]for t in M.CALL.findall(body))for body in p["definitions"].values())
 assert external==S["external_calls_after"]==V["PS"]["external_calls_after"]
 proof={"status":"PASS_FULL_PARENT82_CLIENT14_INVERSE_AND_F32_LEAF_BITMAP_U64_EQUIVALENCE","transform":q["transform"],"all4374_old_ABIs_owners_preserved":True,"all14limits_and_module_edges_unchanged":True,"all_imports_and_actual_calls_unchanged":True,"all14clients_unchanged":True,"behavior_qualified":False}
 return S,V["PB"],V["PS"],V["PK"],proof
