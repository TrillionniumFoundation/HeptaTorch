"""Exact ten-function ordinary-F32 transparent CFG composition and full admission."""
import copy,hashlib,json,types
from pathlib import Path
RR="tools/current_runtime/source/runtime.hepta"
MR="tools/current_runtime/source/manifest.json"
PREFIX="tools/current_runtime/source/"
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def j(read,e):return json.loads(read(e["path"],e))
def mod(read,e,name):
 b=read(e["path"],e);m=types.ModuleType(name);m.__file__=e["path"];exec(compile(b,e["path"],"exec"),m.__dict__);return m
def owner_map(M,units):
 out={}
 for u,b,p in units:
  if u["name"]in M.SUPPORT:continue
  for n in p["definitions"]:
   assert n not in out;out[n]=u["name"]
 return out
def memcheck(M,files,root):
 root=Path(root)
 def bind(path,expected=None):
  rel=PREFIX+str(Path(path).relative_to(root));b=files[rel]
  if expected is not None:assert pin(b)["sha256"]==expected,rel
  return b
 return M.check_sources(json.loads(files[MR]),root,bind)
def external_count(M,units):
 return sum(sum(t.decode()in p["imports"]for b in p["definitions"].values()for t in M.CALL.findall(b))for u,raw,p in units)
def compose(read,q):
 P=j(read,q["parent_source"]);K=j(read,q["parent_cold"])
 assert K["source"]==q["parent_source"]and K["status"]=="PASS_NATIVE_BUILD_ONLY"
 assert P["functions"]==K["functions"]==4374 and K["units"]==64 and K["external_calls"]==24053
 assert K["native"]["bytes"]==16777216 and K["native"]["sha256"]=="3e37724f2177ac83ffc66906804d98a7b6471cab836352fd853ac98eab404753"
 assert len(P["after"])==82 and len(P["client_after"])==14 and len(K["products"])==65
 old={p:read(Path(P["candidate"])/p,e)for p,e in P["after"].items()}
 clients={p:read(Path(P["client14"])/p,e)for p,e in P["client_after"].items()}
 M=types.ModuleType("ten_F32_cfg_fixed_builder");M.__file__=str(Path(P["candidate"])/"tools/current_runtime/build.py")
 exec(compile(old["tools/current_runtime/build.py"],M.__file__,"exec"),M.__dict__)
 assert pin(old["tools/current_runtime/build.py"])=={"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"}
 assert M.LIMITS==P["limits"]==K["limits"]and len(M.LIMITS)==14
 root=Path(P["candidate"])/PREFIX;raw,units,summary=memcheck(M,old,root)
 parsed=M.parse_source(raw);defs=parsed["definitions"];owners=owner_map(M,units)
 assert set(defs)==set(owners)and len(defs)==4374 and len(units)==64
 T=mod(read,q["transform"],"ten_F32_cfg_transform");D=j(read,q["proof_delta"]);R=j(read,q["proof_report"]);F=j(read,q["scope"]);Q=j(read,q["proof_request"])
 assert D["transform"]==q["transform"]and D["scope"]==q["scope"]and R["delta"]==q["proof_delta"]
 assert D["parent_source"]==F["parent_source"]==Q["source"]==q["parent_source"]
 assert D["parent_cold"]==F["parent_cold"]==Q["cold"]==q["parent_cold"]
 assert F["status"]=="PASS_TEN_EXPLICIT_VALID_F32_GATES_AND_COMPLETE_ACTUAL_CALLER_SCOPE"
 assert R["status"]=="PASS_TEN_F32_TRANSPARENT_CFG_STATIC_PROOF_ONLY"and D["new_functions"]==D["new_imports"]==[]
 assert Q["transform_text"].encode()==read(q["transform"]["path"],q["transform"])
 specs={s["name"]:s for s in Q["functions"]};names=list(specs)
 assert len(names)==10 and set(names)==set(D["functions"])==set(F["targets"])
 assert not(set(names)&set(F["explicitly_excluded"]))
 for n,e in F["complete_guard_functions"].items():
  assert read(e["path"],e)==defs[n]and pin(defs[n])==Q["guards"][n],n
 new=dict(old);effects={};scopes={};before={};after={};actual_callers={};unit_paths={};changed_units=set()
 ou={u["name"]:(u,b,p)for u,b,p in units};removed_external_calls=0
 for n in names:
  item=D["functions"][n];assert item==F["targets"][n]
  before[n]=defs[n];after[n],effects[n]=T.apply(before[n],specs[n])
  assert enc(effects[n])==read(item["effect"]["path"],item["effect"])
  assert before[n]==read(item["before"]["path"],item["before"])and after[n]==read(item["after"]["path"],item["after"])
  assert owners[n]==item["owner"]and owners[n]!="scan3920v1_20"
  scopes[n]=j(read,item["scope"]);sc=scopes[n]
  assert sc["target"]==n and sc["owner"]==owners[n]and sc["typed_ABI"]==repr(parsed["signatures"][n])
  assert sc["gate_proof"]==effects[n]["F32_gate"]
  caller={}
  for u,ub,up in units:
   for cn,cb in up["definitions"].items():
    calls=M.CALL.findall(cb)
    if n.encode()in calls:caller[u["name"]+"::"+cn]={"body":cb,"call_count":calls.count(n.encode()),"typed_ABI":repr(up["signatures"][cn])}
  assert set(caller)==set(sc["all_actual_unit_callers"])
  for cn,ce in sc["all_actual_unit_callers"].items():
   assert read(ce["function"]["path"],ce["function"])==caller[cn]["body"]
   assert ce["call_count"]==caller[cn]["call_count"]and ce["typed_ABI"]==caller[cn]["typed_ABI"]
  actual_callers[n]={cn:{"body":pin(ce["body"]),"call_count":ce["call_count"],"typed_ABI":ce["typed_ABI"]}for cn,ce in caller.items()}
  u,ub,up=ou[owners[n]];path=PREFIX+u["path"];unit_paths[n]=path;changed_units.add(owners[n])
  assert new[RR].count(before[n])==new[path].count(before[n])==1
  new[RR]=new[RR].replace(before[n],after[n],1);new[path]=new[path].replace(before[n],after[n],1)
  assert set(M.CALL.findall(before[n]))==set(M.CALL.findall(after[n]))
  removed_external_calls+=sum(t.decode()in up["imports"]for line in effects[n]["shared_terminal_call_lines"]for t in M.CALL.findall(line.encode()))
 mf=json.loads(old[MR]);assert "expected_native_sha256"not in mf and all("expected_object_sha256"not in u for u in mf["units"])
 nd=M.parse_source(new[RR]);mf["runtime"]["sha256"]=pin(new[RR])["sha256"]
 for f in("functions","blocks","instructions"):mf["runtime"][f]=nd[f]
 for u in mf["units"]:
  if u["name"]in changed_units:u["sha256"]=pin(new[PREFIX+u["path"]])["sha256"]
 new[MR]=enc(mf);nr,nu,ns=memcheck(M,new,root)
 assert owner_map(M,nu)==owners and parsed["signatures"]==nd["signatures"]and set(nd["definitions"])==set(defs)
 assert {n for n in defs if defs[n]!=nd["definitions"][n]}==set(names)
 assert all(defs[n]==nd["definitions"][n]for n in defs if n not in names)
 assert ns["module_dependencies"]==summary["module_dependencies"]
 expected_external=external_count(M,units)-removed_external_calls
 assert external_count(M,units)==24053 and external_count(M,nu)==expected_external
 nunits={u["name"]:(b,p)for u,b,p in nu}
 for name,(u,b,p)in ou.items():
  nb,np=nunits[name]
  assert p["imports"]==np["imports"]and p["exports"]==np["exports"]and p["signatures"]==np["signatures"],name
  if name not in changed_units:assert b==nb,name
 changed=[p for p in old if old[p]!=new[p]]
 assert set(changed)=={RR,MR,*unit_paths.values()}
 inverse=dict(new)
 for n in reversed(names):
  path=unit_paths[n];assert inverse[RR].count(after[n])==inverse[path].count(after[n])==1
  inverse[RR]=inverse[RR].replace(after[n],before[n],1);inverse[path]=inverse[path].replace(after[n],before[n],1)
 inverse[MR]=old[MR];assert inverse==old
 return dict(P=P,K=K,M=M,old=old,new=new,clients=clients,parsed=parsed,parsed_after=nd,owners=owners,old_units=units,new_units=nu,summary=ns,old_summary=summary,before=before,after=after,effects=effects,scopes=scopes,actual_callers=actual_callers,inverse=inverse,changed=changed,names=names,changed_units=sorted(changed_units),unit_paths=unit_paths,external_calls=expected_external,removed_external_calls=removed_external_calls,proof_delta=D,proof_scope=F)
def admit_source(read,q):
 V=compose(read,q);S=j(read,q["source"])
 assert S["status"]=="PASS_TEN_F32_TRANSPARENT_CFG_SOURCE_ONLY"
 assert S["parent_source"]==q["parent_source"]and S["parent_cold"]==q["parent_cold"]
 assert S["functions"]==4374 and S["unit_count"]==64 and S["external_calls_after"]==V["external_calls"]and S["limits"]==V["M"].LIMITS
 assert S["before"]==V["P"]["after"]and S["client_before"]==V["P"]["client_after"]==S["client_after"]
 assert S["after"]=={p:pin(b)for p,b in V["new"].items()}and S["source_summary"]==V["summary"]
 assert S["changed_functions"]==V["names"]and S["new_functions"]==[]and S["changed_units"]==V["changed_units"]and S["client_changed"]==[]
 for p,b in V["new"].items():assert read(Path(S["candidate"])/p,S["after"][p])==b
 for p,b in V["clients"].items():assert read(Path(S["client14"])/p,S["client_after"][p])==b
 D=j(read,S["derivation"]);assert D["proof_delta"]==q["proof_delta"]and D["scope"]==q["scope"]and D["transform"]==q["transform"]
 assert set(D["whole_source_file_inverse"])==set(V["changed"])
 for p,e in D["whole_source_file_inverse"].items():
  assert read(e["before"]["path"],e["before"])==V["old"][p]and read(e["after"]["path"],e["after"])==V["new"][p]
 assert set(D["source_function_copies"])==set(V["names"])
 for n,e in D["source_function_copies"].items():
  assert read(e["before"]["path"],e["before"])==V["before"][n]and read(e["after"]["path"],e["after"])==V["after"][n]
 for p,b in V["old"].items():assert read(Path(D["source_inverse"]["root"])/p,D["source_inverse"]["files"][p])==b
 for p,b in V["clients"].items():assert read(Path(D["client_inverse"]["root"])/p,D["client_inverse"]["files"][p])==b
 assert D["source_inverse"]["files"]==V["P"]["after"]and D["client_inverse"]["files"]==V["P"]["client_after"]
 rows=j(read,D["all_function_owners_ABIs_and_whole_pins"]);assert set(rows)==set(V["owners"])
 for n,e in rows.items():
  assert e["owner"]==V["owners"][n]and e["typed_ABI"]==repr(V["parsed"]["signatures"][n])
  assert e["before"]==pin(V["parsed"]["definitions"][n])and e["after"]==pin(V["parsed_after"]["definitions"][n])
 assert D["all_actual_unit_callers"]==V["actual_callers"]
 return S,V["P"],V["K"],{"status":"PASS_COMPLETE_TEN_F32_TRANSPARENT_CFG_SOURCE_ADMISSION","source_files":82,"client_files":14,"functions":4374,"units":64,"external_calls":V["external_calls"],"complete82_source_inverse":True,"complete14_client_inverse":True,"all4374_ABI_owner_and_call_graph_unchanged":True,"all4364_other_bodies_and60_units_unchanged":True,"original14_limits_imports_exports_and_dependencies_unchanged":True,"ten_typed_boundary_bisimulations_and_exact_terminal_effects_recomputed":True,"all_non_F32_and_invalid_prefix_whole_bytes_preserved":True,"no_dynamic_opaque_effect_removed_or_reordered":True,"bounded_F32_scope_and_all_actual_unit_callers_read":True,"static_external_call_sites_removed_by_terminal_sharing":V["removed_external_calls"],"behavior_qualification_not_inherited":True}
