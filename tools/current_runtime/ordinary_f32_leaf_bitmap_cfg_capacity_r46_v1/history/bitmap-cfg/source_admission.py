import collections,copy,hashlib,json,struct,types
from pathlib import Path
def _pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def _enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def admit_cold(read,K,S):
 def j(e):return json.loads(read(e["path"],e))
 B=j(K["build"]);assert K["status"]==B["status"]=="PASS_NATIVE_BUILD_ONLY"
 assert K["functions"]==B["functions"]==S["functions"]and K["external_calls"]==S["external_calls_after"]and K["limits"]==B["limits"]==S["limits"]
 assert len(K["products"])==65 and len(B["units"])==64 and len(B["processes"])==65 and not B["objects_reused"]
 C=Path(S["candidate"]);D=Path(K["native"]["path"]).parent;entries={x["name"]:x for x in json.loads(read(C/"tools/current_runtime/source/manifest.json",S["after"]["tools/current_runtime/source/manifest.json"]))["units"]}
 processes={p["name"]:p for p in B["processes"]};assert len(processes)==65;objects=[];calls=0
 for u in B["units"]:
  name=u["name"];e=K["products"][name+".o"];b=read(e["path"],e);assert _pin(b)=={"bytes":u["object_bytes"],"sha256":u["object_sha256"]}
  r="tools/current_runtime/source/"+entries[name]["path"];src=read(C/r,S["after"][r]);assert read(D/(name+".hepta"))==src
  p=processes[name];assert p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and p["stderr_bytes"]==0
  assert p["input_bytes"]==len(src)and p["input_sha256"]==_pin(src)["sha256"]and p["stdout_bytes"]==len(b)and p["stdout_sha256"]==_pin(b)["sha256"]and read(D/(name+".stderr"))==b""
  off=struct.unpack_from("<Q",b,40)[0];stride,count=struct.unpack_from("<HH",b,58)
  for i in range(count):
   h=struct.unpack_from("<IIQQQQIIQQ",b,off+i*stride)
   if h[1]==4:assert h[9]==24 and h[5]%24==0;calls+=h[5]//24
  objects.append(b)
 request=b"HIACGS01"+struct.pack("<3Q",64,4,0)+b"step"+b"".join(struct.pack("<Q",len(b))+b for b in objects)
 assert read(D/"link.request.bin")==request and calls==K["external_calls"]
 image=read(K["native"]["path"],K["native"]);assert _pin(image)=={"bytes":B["native_bytes"],"sha256":B["native_sha256"]}and len(image)<=S["limits"]["image_bytes"]
 p=processes["link"];assert p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and p["stderr_bytes"]==0 and read(D/"link.stderr")==b""
 assert p["input_bytes"]==len(request)and p["input_sha256"]==_pin(request)["sha256"]and p["stdout_bytes"]==len(image)and p["stdout_sha256"]==_pin(image)["sha256"]
 assert read(D/"runtime.hepta")==read(C/"tools/current_runtime/source/runtime.hepta",S["after"]["tools/current_runtime/source/runtime.hepta"])
 assert read(D/"manifest.json")==read(C/"tools/current_runtime/source/manifest.json",S["after"]["tools/current_runtime/source/manifest.json"])
 return {"all65_actual_products":True,"all65_processes":True,"all64_source_inputs":True,"complete_link_request":True,"external_calls":calls}

def compose(read,q):
 def j(e):return json.loads(read(e["path"],e))
 E=q["parent"];A=types.ModuleType("frozen_leaf_bitmap_parent");A.__file__=E["helper"]["path"];exec(compile(read(A.__file__,E["helper"]),A.__file__,"exec"),A.__dict__)
 PS,PB,previous_source,previous_cold,parent_replay=A.admit_source(read,j(E["request"]));assert PS==j(E["source"]);PK=j(E["cold"]);parent_cold_proof=admit_cold(read,PK,PS)
 assert PK["source"]==E["source"]
 authority=E["cold_authority"];assert authority["exit_code"]==0 and authority["output_complete"]and authority["output_durable"]and authority["terminal_publication_confirmed"]and not authority["cancelled"]and not authority["timed_out"]
 C=Path(PS["candidate"]);T=Path(PS["client14"]);before={r:read(C/r,e)for r,e in PS["after"].items()};clients={r:read(T/r,e)for r,e in PS["client_after"].items()}
 assert len(before)==82 and len(clients)==14
 assert {p.relative_to(C).as_posix()for p in C.rglob("*")if p.is_file()}==set(before)and {p.relative_to(T).as_posix()for p in T.rglob("*")if p.is_file()}==set(clients)
 rr="tools/current_runtime/source/runtime.hepta";mr="tools/current_runtime/source/manifest.json";br="tools/current_runtime/build.py";prefix="tools/current_runtime/source/"
 M=types.ModuleType("original_builder");M.__file__=str(C/br);exec(compile(before[br],M.__file__,"exec"),M.__dict__);assert M.LIMITS==q["limits"]==PS["limits"]
 mf=json.loads(before[mr]);raw,units,summary=M.check_sources(mf,C/prefix,read);P=M.parse_source(raw);defs=P["definitions"]
 assert len(defs)==4374 and summary["units_planned"]==64
 owners={n:e["name"]for e,b,p in units if e["name"]not in M.SUPPORT for n in p["definitions"]};um={e["name"]:(e,b,p)for e,b,p in units}
 V=q["transform"];R=j(V["report"]);D=j(V["derivation"]);saved=j(V["proof"])
 assert R["status"]=="PASS_FULL_F32_LEAF_CFG_EFFECT_AND_CONTROL_PROJECTION"and R["source"]==D["source"]==E["source"]and R["derivation"]==V["derivation"]and R["proof"]==D["proof"]==V["proof"]
 assert D["transform"]==V["module"]and D["cfg_transform"]==V["cfg_module"]
 G=types.ModuleType("complete_F32_leaf_CFG");G.__file__=V["module"]["path"];exec(compile(read(G.__file__,V["module"]),G.__file__,"exec"),G.__dict__)
 Z=types.ModuleType("original_complete_CFG_verifier");Z.__file__=V["cfg_module"]["path"];exec(compile(read(Z.__file__,V["cfg_module"]),Z.__file__,"exec"),Z.__dict__)
 name="normalization_activation_leaf_header32_r46_v1";un="normalization_activation_interop_low_r46_v1";caller="normalization_activation_local32_r46_v1"
 old=read(D["before"]["path"],D["before"]);assert defs[name]==old and owners[name]==un
 produced,proof,stats=G.produce(old.decode(),Z);new=produced.encode();assert new==read(D["after"]["path"],D["after"])and R["stats"]==stats and _enc(proof)==read(V["proof"]["path"],V["proof"])
 actual=sorted(n for n,c in P["calls"].items()if name in c);assert actual==[caller]and D["unique_actual_caller"]==caller and read(D["complete_actual_caller"]["path"],D["complete_actual_caller"])==defs[caller]
 original=j(D["original_bitmap_proof"]);bind=original["bindings"]["base3e377"];assert bind["actual_unique_caller"]==actual and read(bind["caller"]["path"],bind["caller"])==defs[caller]
 scope={name:{"whole":_pin(old),"owner":un,"direct_callers":actual,"complete_gate":D["complete_actual_caller"],"scope":"Complete kind0/dtype0 and rank<=4 private leaf path with original memory/check/call events and fixed-point CFG equivalence preserved."}}
 e,ub,UP=um[un];ur=prefix+e["path"];assert UP["definitions"][name]==old and ub.count(old)==raw.count(old)==1
 after=dict(before);after[rr]=raw.replace(old,new,1);after[ur]=ub.replace(old,new,1)
 NP=M.parse_source(after[rr]);NU=M.parse_source(after[ur],unit=True)
 assert NP["signatures"]==P["signatures"]and NP["calls"]==P["calls"]and set(NP["definitions"])==set(defs)
 assert NU["imports"]==UP["imports"]and NU["exports"]==UP["exports"]and NU["signatures"]==UP["signatures"]and NU["calls"]==UP["calls"]
 assert all(NP["definitions"][n]==(new if n==name else b)for n,b in defs.items())
 assert all(NU["definitions"][n]==(new if n==name else b)for n,b in UP["definitions"].items())
 nm=copy.deepcopy(mf);nm["name"]+="_f32_leaf_CFG_projection_r46_v1";nm.pop("expected_native_sha256",None)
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
 proof={"status":"PASS_FULL_PARENT82_CLIENT14_INVERSE_AND_F32_LEAF_COMPLETE_CFG_EQUIVALENCE","transform":q["transform"],"all4374_old_ABIs_owners_preserved":True,"all14limits_and_module_edges_unchanged":True,"all_imports_and_actual_calls_unchanged":True,"all14clients_unchanged":True,"behavior_qualified":False}
 return S,V["PB"],V["PS"],V["PK"],proof
