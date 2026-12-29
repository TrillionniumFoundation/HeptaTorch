"""Independent exact32 + FP8 composition on ef9b. No process or native execution.
Both complete110 orders are checked; physical original64/14/SSA/CFG checks are
separate from the explicitly named original-P8 semantic model projection.
"""
import ast,copy,hashlib,json,types
from pathlib import Path
RP="tools/current_runtime/source/runtime.hepta"
MP="tools/current_runtime/source/manifest.json"
BP="tools/current_runtime/build.py"
PREFIX="tools/current_runtime/source/"
GROUPS=("source82","client14","canonical_client14")
PARENT={"bytes":38888,"sha256":"ef9b0c8cc9a6d20bef33ce8efd7723c95d0ce69bede922f3af3e8562e31b4243"}
BUILDER={"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"}
FINAL_COUNTS={"functions":4460,"blocks":44254,"instructions":211075}
CONTROL_PINS={
  "COMMON_SOURCE.original.py": {
    "bytes": 24886,
    "sha256": "e1392c237a7cd42d98fa8ab545dc222e023a2008d8f268b36b5dedf38e1a8a98"
  },
  "GETW32_INTEGRATION.py": {
    "bytes": 21841,
    "sha256": "c75a0c51611fee6beb9963c52cb78946bb1897419743f2a7b28255add954ce82"
  },
  "GETW25_TRANSFORM.py": {
    "bytes": 6165,
    "sha256": "dd672fa22cf9c06178921c02cb8ee891a0f138de01a7bd374ca0af8c4ca7dd41"
  },
  "GETW7_TRANSFORM.py": {
    "bytes": 6163,
    "sha256": "eaa791a5360b28a61231686334460e972fef14beb12ae3e4b3aceb0ebc400e3c"
  },
  "GETW25_SPEC.json": {
    "bytes": 53831,
    "sha256": "847b429953d39f41c3c14251696fd768827787e574e7711bdcec1bc8efa37cdc"
  },
  "GETW7_SPEC.json": {
    "bytes": 21468,
    "sha256": "a14072187b59407da189a6c2e7cbd25e18e07888e3a0eb51d34e04067b2bd547"
  },
  "GETW32_EF9B_INDEX.original.json": {
    "bytes": 38888,
    "sha256": "ef9b0c8cc9a6d20bef33ce8efd7723c95d0ce69bede922f3af3e8562e31b4243"
  },
  "GETW32_ACTUAL25_INDEX.original.json": {
    "bytes": 37677,
    "sha256": "f774b5acfd11bdeacd0eb37eca6d37406defb42797ec3ed778b4d1d5faff0d1d"
  },
  "GETW32_ACTUAL_SOURCE_INDEX.original.json": {
    "bytes": 37985,
    "sha256": "9f517e52a81604fb7284a33b7626accece58b1018b37e36ceab34a57b6705b59"
  },
  "GETW32_SEVEN_ACTUAL_BINDING.original.json": {
    "bytes": 3019,
    "sha256": "90e6618392554632a7dc70f58b31f3b689856dc89d29a8b1974cd0395c4e9393"
  },
  "FP8_COMPOSE.original.py": {
    "bytes": 14574,
    "sha256": "5328e853c1cc2b65332c8d4f4a2cb96e1a39100bf5bc1bc8d0ffd479973d6143"
  },
  "FP8_TRANSFORM.py": {
    "bytes": 5089,
    "sha256": "6c2b6e56a1667365a4fb30ff3b3e8157db9139f2104cd9602489a3ba5149a30f"
  },
  "FP8_SPEC.json": {
    "bytes": 133751,
    "sha256": "6344b5bd1e18aaaabf034c35add12f782cb9f0121c57c961d2659ab2bddaca81"
  },
  "FP8_CLIENT_SPEC.json": {
    "bytes": 689714,
    "sha256": "137c3d2940d114c193eafb2e9dbda4ea75f50bfd8c93cc89d40c8d1fc60e2286"
  },
  "NATIVE_SSA_CAPACITY_GUARD.py": {
    "bytes": 3996,
    "sha256": "20480b5205a4bbce56182b97c389f8fe8dec176e60716b6f47e0229c9cb9337f"
  },
  "SSA_DECLARATION_UNIQUENESS.py": {
    "bytes": 6089,
    "sha256": "327c9000da85b879589a2553f80bb96a3050bfa881950228797c2a94cfa99ba3"
  },
  "CFG_EQUIVALENCE.py": {
    "bytes": 7827,
    "sha256": "ffdb77de03e9f1c25380d86dfe10fae242b5ce4b5fe7a9a3444b7c6df81940fd"
  },
  "SSA_CHECK.original.py": {
    "bytes": 3762,
    "sha256": "512b3ae595821ba00ad3229407495352390ae18e96e29189baa057a95fdedae7"
  },
  "SSA_PROFILE.json": {
    "bytes": 12361,
    "sha256": "c09ea156d0c5f52c4e71ed2dd8d5457acb34339575b174fcb8ca993d633bbcd3"
  },
  "NAMESPACE_PRIMITIVES_V8.original.py": {
    "bytes": 24626,
    "sha256": "6beba9395add5723eb524b2ee94dced31a1b5e53c9c94f3dd25ae79ea62af5d5"
  },
  "SOURCE_MODEL.original.py": {
    "bytes": 16098,
    "sha256": "cb9740d5d275e52399b8c7a82809b6069138617bfca3acf2ab336f02f04fccf3"
  }
}
SHARED={"scan3920v1_04","f32_f64_fill_joint_partition_r40_v1_extra_1","scan3920v1_11"}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):
 need(type(b)is bytes,"whole bytes required")
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(x):return {k:x[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def clone(g):return {k:dict(v)for k,v in g.items()}
def describe(g):return {k:{n:pin(b)for n,b in v.items()}for k,v in g.items()}
def once(raw,before,after):
 need(before and before!=after and raw.count(before)==1,"unique exact whole span")
 at=raw.index(before);need(after not in raw[:at]and after not in raw[at+len(before):],"new span absent outside original")
 value=raw[:at]+after+raw[at+len(before):];need(value.count(after)==1 and value.replace(after,before,1)==raw,"unique complete inverse");return value
def module(name,raw):
 m=types.ModuleType("_getw32_fp8_"+name);m.__file__=name+".py"
 exec(compile(raw,m.__file__,"exec"),m.__dict__);return m
def load_modules(fixed,parent):
 requirements=CONTROL_PINS
 need(set(fixed)==set(requirements),"closed control membership")
 for n,p in requirements.items():need(pin(fixed[n])==ident(p),"complete frozen control "+n)
 need(pin(parent["source82"][BP])==BUILDER and pin(fixed["GETW32_EF9B_INDEX.original.json"])==PARENT,"original builder and donor index")
 keys={"U":"COMMON_SOURCE.original.py","G":"GETW32_INTEGRATION.py","T25":"GETW25_TRANSFORM.py","T7":"GETW7_TRANSFORM.py","F":"FP8_COMPOSE.original.py","T":"FP8_TRANSFORM.py","SG":"NATIVE_SSA_CAPACITY_GUARD.py","DU":"SSA_DECLARATION_UNIQUENESS.py","CFG":"CFG_EQUIVALENCE.py"}
 result={k:module(k,fixed[n])for k,n in keys.items()};result["M"]=module("builder",parent["source82"][BP]);return result
def manifest(M,parent,groups,name):
 old_raw=parent["source82"][MP];old=json.loads(old_raw);need(enc(old)==old_raw,"whole canonical parent manifest")
 need("expected_native_sha256"not in old and all("expected_object_sha256"not in e for e in old["units"]),"no inherited native/object identity")
 result=copy.deepcopy(old);result["name"]=name;p=M.parse_source(groups["source82"][RP])
 result["runtime"].update(sha256=pin(groups["source82"][RP])["sha256"],**{k:p[k]for k in("functions","blocks","instructions")})
 for e in result["units"]:e["sha256"]=pin(groups["source82"][PREFIX+e["path"]])["sha256"]
 back=copy.deepcopy(result);back["name"]=old["name"];back["runtime"]=copy.deepcopy(old["runtime"])
 for e,b in zip(back["units"],old["units"]):
  need({k:v for k,v in e.items()if k!="sha256"}=={k:v for k,v in b.items()if k!="sha256"},"all ordered unit fields retained")
  e["sha256"]=b["sha256"]
 need(enc(back)==old_raw,"whole manifest inverse");return enc(result)
def getter_runtime(C,raw,reverse=False):
 if reverse:
  raw,_=C["T7"].apply_runtime(raw,C["S7"],reverse=True)
  raw,_=C["T25"].apply_bodies(raw,C["S25"],reverse=True)
 else:
  raw,_=C["T25"].apply_bodies(raw,C["S25"])
  raw,_=C["T7"].apply_runtime(raw,C["S7"])
 return raw
def getter_unit(C,raw,owner,reverse=False):
 if owner in C["S25"]["owners"]:
  e=C["S25"]["owners"][owner];can=C["S25"]["canonical"]["whole_utf8"].encode()
  declaration=can.split(b"\n",1)[0].replace(b"entry(b0)",b"external()")+b"\n"
  if reverse and e["append_getw_import"]:
   need(raw.endswith(declaration)and raw.count(declaration)==1,"exact appended getter import inverse");raw=raw[:-len(declaration)]
  raw,_=C["T25"].apply_bodies(raw,C["S25"],owner=owner,reverse=reverse)
  if not reverse and e["append_getw_import"]:
   need(declaration not in raw,"no duplicate getter import");raw+=declaration
  return raw
 name="r43_local_getw_"+owner;e=C["S7"]["functions"][name]
 a,b=(e["after"],e["before"])if reverse else(e["before"],e["after"])
 raw=once(raw,a["whole_utf8"].encode(),b["whole_utf8"].encode())
 if e["removed_import"]is not None:
  a,b=(e["added_import"],e["removed_import"])if reverse else(e["removed_import"],e["added_import"])
  raw=once(raw,a["whole_utf8"].encode(),b["whole_utf8"].encode())
 return raw
def fp8_unit(C,raw,owner,reverse=False):
 path=C["owner_paths"][owner];e=C["fp8_proof"]["owner_envelope_edits"][path]
 imports=e["added_imports_utf8"].encode();at=e["imports_offset"]
 old=e["exports_before_utf8"].encode();new=e["exports_after_utf8"].encode()
 names=[r["name"]for r in C["S"]["functions"]if r["owner"]==owner]
 helper=any(r["owner"]==owner for r in C["S"]["new_functions"])
 if reverse:
  if imports:
   need(raw[at:at+len(imports)]==imports and raw.count(imports)==1,"whole FP8 declaration inverse")
   raw=raw[:at]+raw[at+len(imports):]
  if old!=new:raw=once(raw,new,old)
  return C["T"].transform_container(raw,C["S"],names,add_helper=helper,reverse=True)
 raw=C["T"].transform_container(raw,C["S"],names,add_helper=helper)
 if old!=new:raw=once(raw,old,new)
 if imports:
  need(raw.index(b")\n",raw.index(b"exports("))+2==at and imports not in raw,"same complete FP8 import boundary")
  raw=raw[:at]+imports+raw[at:]
 return raw
def fp8_clients(C,groups,reverse=False):
 for r in C["CLIENT"]["clients"]:
  g=r["role"];n=r["logical_path"];raw=groups[g][n]
  a=r["whole_after"if reverse else"whole_before"].encode();b=r["whole_before"if reverse else"whole_after"].encode()
  need(raw==a and pin(raw)==ident(r["after"if reverse else"before"]),"whole explicit client endpoint")
  for e in (list(reversed(r["exact_edits"]))if reverse else r["exact_edits"]):
   raw=once(raw,e["after"if reverse else"before"].encode(),e["before"if reverse else"after"].encode())
  need(raw==b and pin(raw)==ident(r["before"if reverse else"after"]),"all exact client spans/whole inverse");groups[g][n]=raw
def apply_fp8(C,groups,reverse=False):
 value=clone(groups)
 value["source82"][RP]=C["T"].transform_container(value["source82"][RP],C["S"],C["fp8_names"],add_helper=True,reverse=reverse)
 for owner in C["fp8_owners"]:
  path=C["owner_paths"][owner];value["source82"][path]=fp8_unit(C,value["source82"][path],owner,reverse)
 fp8_clients(C,value,reverse)
 return value
def apply_getters(C,groups,reverse=False):
 value=clone(groups);value["source82"][RP]=getter_runtime(C,value["source82"][RP],reverse)
 for owner in C["getter_owners"]:
  path=C["owner_paths"][owner];value["source82"][path]=getter_unit(C,value["source82"][path],owner,reverse)
 return value
def assemble(parent,fixed,base):
 need(set(parent)==set(GROUPS),"complete82+14+14 input roles")
 C=load_modules(fixed,parent);U,M,G,F,T=C["U"],C["M"],C["G"],C["F"],C["T"]
 I=json.loads(fixed["GETW32_EF9B_INDEX.original.json"])
 G.check_groups(U,parent,I);S=json.loads(fixed["FP8_SPEC.json"]);CLIENT=json.loads(fixed["FP8_CLIENT_SPEC.json"]);T.verify(S)
 need(ident(S["parent_source_index"])==ident(CLIENT["parent_source_index"])==PARENT,"same fixed full parent")
 gp=G.prepare(U,M,Path(base),parent,fixed,C["T25"],C["T7"])
 actual32=json.loads(fixed["GETW32_ACTUAL_SOURCE_INDEX.original.json"]);G.check_groups(U,gp["after"],actual32)
 need(actual32["schema"]=="r47.getw32.complete-physical-semantic-source.static-source-index.v1"and actual32["actual_source"]is True and actual32["actual_cold"]is None and actual32["actual_native"]is None,"fixed actual32 source-only scope, without qualification transfer")
 need(actual32["limits"]==M.LIMITS and {k:actual32[k]for k in("functions","blocks","instructions","external_calls","unit_count")}==dict(functions=4459,blocks=44228,instructions=210797,external_calls=25197,unit_count=64),"exact actual32 endpoint counts")
 fp,fp_proof=F.compose(M,T,S,CLIENT,parent,I,gp["donor_units"],gp["donor_summary"])
 C.update(parent=clone(parent),index=I,S=S,CLIENT=CLIENT,S25=gp["S25"],S7=gp["S7"],getw=gp,fp8=fp,fp8_proof=fp_proof,owner_paths=fp_proof["owner_paths"],fp8_names=[r["name"]for r in S["functions"]],fp8_owners={r["owner"]for r in S["functions"]+S["new_functions"]},getter_names=set(gp["names"]),getter_owners=set(gp["owners"]))
 need(len(C["getter_names"])==32 and len(C["fp8_names"])==7 and not(C["getter_names"]&set(C["fp8_names"])),"all32/seven whole functions disjoint")
 need(not(C["getter_names"]&{r["name"]for r in S["new_functions"]}),"fresh helper is not a getter")
 need(C["getter_owners"]&C["fp8_owners"]==SHARED,"exact three shared physical owners")
 for owner in SHARED:
  if owner in C["S25"]["owners"]:
   e=C["S25"]["owners"][owner];need(not e["append_getw_import"]and e["already_declares_getw"],"shared25 owner has no envelope change")
  else:
   e=C["S7"]["functions"]["r43_local_getw_"+owner];need(e["removed_import"]is None and e["added_import"]is None,"shared7 owner has no envelope change")
  path=C["owner_paths"][owner]
  need(getter_unit(C,parent["source82"][path],owner)==gp["after"]["source82"][path],"complete shared getter-only owner corner")
 name=json.loads(fp["source82"][MP])["name"];old_name=json.loads(parent["source82"][MP])["name"]
 left=apply_fp8(C,gp["after"]);left["source82"][MP]=manifest(M,parent,left,name)
 right=apply_getters(C,fp);right["source82"][MP]=manifest(M,parent,right,name)
 need(left==right,"both complete110 physical composition orders")
 C["after"]=left
 p=M.parse_source(left["source82"][RP]);old=gp["donor_parsed"]
 need({k:p[k]for k in FINAL_COUNTS}==FINAL_COUNTS,"exact independent aggregate deltas")
 fresh=S["new_functions"][0]["name"];changed=C["getter_names"]|set(C["fp8_names"])
 need(set(p["definitions"])==set(old["definitions"])|{fresh}and len(changed)==39,"all old functions plus one exact helper")
 for n,b in old["definitions"].items():
  need(p["signatures"][n]==old["signatures"][n],"every original aggregate ABI/effect unchanged")
  if n not in changed:need(p["definitions"][n]==b and p["calls"][n]==old["calls"][n],"all4420 other complete bodies/calls unchanged")
 need(p["definitions"][fresh]==S["new_functions"][0]["whole_after"].encode(),"exact new FP8 helper body")
 for r in S["functions"]:need(p["definitions"][r["name"]]==r["whole_after"].encode(),"every exact FP8 final body")
 for n in C["getter_names"]:need(p["definitions"][n]==gp["physical_parsed"]["definitions"][n],"every exact getter final body")
 expected_files={RP,MP}|{C["owner_paths"][o]for o in C["getter_owners"]|C["fp8_owners"]}
 need(len(expected_files)==37 and {n for n,b in parent["source82"].items()if b!=left["source82"][n]}==expected_files,"exact37 changed source files")
 for g in GROUPS[1:]:
  need(left[g]==fp[g]and {n for n,b in parent[g].items()if b!=left[g][n]}=={"heptatorch/_tensor.py"},"exact two original FP8 client changes; other26 unchanged")
 back_g=apply_fp8(C,left,True);back_g["source82"][MP]=manifest(M,parent,back_g,old_name)
 need(back_g==gp["after"],"complete110 inverse FP8 to frozen getter32 corner")
 back=apply_getters(C,back_g,True);back["source82"][MP]=manifest(M,parent,back,old_name)
 need(back==parent,"complete110 inverse FP8 then getter32")
 back_f=apply_getters(C,left,True);back_f["source82"][MP]=manifest(M,parent,back_f,name)
 need(back_f==fp,"complete110 inverse getter32 to exact FP8-only corner")
 need(F.restore(M,T,S,CLIENT,back_f,fp_proof)==parent,"unchanged original FP8 full110 inverse")
 C["physical_parsed"]=p
 C["composition"]={"schema":"r47.getw32-fp8.complete110-composition.v1","parent_index":PARENT,"before_files":describe(parent),"after_files":describe(left),"getter32_corner":describe(gp["after"]),"fp8_corner":describe(fp),"both_complete110_orders_equal":True,"both_complete110_inverses_equal_parent":True,"getter_functions":sorted(C["getter_names"]),"fp8_functions":C["fp8_names"],"new_helper":fresh,"shared_owners":sorted(SHARED),"shared_getter_owner_envelopes_unchanged":True,"unchanged_original_functions":4420,"changed_source_files":sorted(expected_files),"changed_clients":[g+"/heptatorch/_tensor.py"for g in GROUPS[1:]],"other26_clients_unchanged":True,"counts":dict(FINAL_COUNTS),"old_model_SOURCE_cold_native_qualification_transferred":False}
 return C
def physical_gate(C,fixed,base):
 M,G=C["M"],C["G"];raw,units,summary=G.original_gate(M,C["after"],Path(base))
 need(raw==C["after"]["source82"][RP]and len(units)==64,"complete physical original64 gate")
 old_by={e["name"]:(e,b,p)for e,b,p in C["getw"]["donor_units"]};by={e["name"]:(e,b,p)for e,b,p in units}
 need(list(old_by)==list(by),"original ordered64 owners")
 providers={};sig={}
 for e,b,p in units:
  for n in p["exports"]:
   need(n not in providers,"one complete exported provider");providers[n]=e["name"];sig[n]=p["signatures"][n]
 rows=[];external=0;fresh=C["S"]["new_functions"][0];changed=C["getter_names"]|set(C["fp8_names"])
 for owner,(e,b,p)in old_by.items():
  ne,nb,np=by[owner];defs=set(p["definitions"]);exports=list(p["exports"]);imports=dict(p["imports"]);removed=[]
  if owner==fresh["owner"]:defs.add(fresh["name"]);exports.append(fresh["name"])
  if owner in C["S25"]["owners"]and C["S25"]["owners"][owner]["append_getw_import"]:
   need("getw"not in imports,"new complete getter declaration");imports["getw"]=sig["getw"]
  name="r43_local_getw_"+owner
  if name in C["S7"]["functions"]:
   r=C["S7"]["functions"][name]
   if r["removed_import"]is not None:
    before=r["removed_import"]["whole_utf8"];target=before.split("(",1)[0].split(" ",1)[1]
    need(target in imports and "getw"not in imports,"exact unused declaration exchange")
    del imports[target];imports["getw"]=sig["getw"];removed.append(target)
  path=C["owner_paths"][owner]
  if path in C["fp8_proof"]["owner_envelope_edits"]:
   for r in C["fp8_proof"]["owner_envelope_edits"][path]["added_provider_rows"]:
    n=r["name"];need(n not in imports and providers[n]==r["owner"]and C["F"].abi(sig[n])==r["abi"],"exact FP8 full provider ABI");imports[n]=sig[n]
  need(set(np["definitions"])==defs and np["exports"]==exports and np["imports"]==imports,"exact physical definition/export/import population")
  need(set(np["signatures"])==defs|set(imports),"no hidden signature")
  for n,v in p["signatures"].items():
   if n not in removed:need(np["signatures"][n]==v,"all retained original full ABI/effects")
  for n,body in np["definitions"].items():
   want=p["definitions"][n]if owner in M.SUPPORT else C["physical_parsed"]["definitions"][n]
   need(body==want,"all aggregate/owner bodies exact")
   if n not in changed and n!=fresh["name"]:need(np["calls"][n]==p["calls"][n],"unchanged function call order")
  if owner not in C["getter_owners"]|C["fp8_owners"]:need(nb==b,"all other complete owners unchanged")
  need(set(summary["module_dependencies"][owner])=={providers[n]for n in imports},"exact physical dependency DAG")
  external+=sum(n.decode()in imports for n in M.CALL.findall(nb))
  rows.append(dict(owner=owner,before=pin(b),after=pin(nb),signatures_before=len(p["signatures"]),signatures_after=len(np["signatures"]),definitions_before={n:pin(x)for n,x in p["definitions"].items()},definitions_after={n:pin(x)for n,x in np["definitions"].items()},imports_before=C["G"].plain(p["imports"]),imports_after=C["G"].plain(np["imports"]),exports_before=p["exports"],exports_after=np["exports"],blocks=np["blocks"],instructions=np["instructions"]))
 need(external==C["fp8_proof"]["counts_after"]["external_calls"]+4,"independent exact cross-unit call count")
 need(summary["global_exports"]==C["getw"]["donor_summary"]["global_exports"]+1,"one additional helper export")
 ssa=C["SG"].verify(M,raw,units,fixed["SSA_CHECK.original.py"],fixed["SSA_PROFILE.json"])
 need(ssa["status"]=="PASS_ORIGINAL_NATIVE_SSA_CAPACITY"and ssa["maximum_highest_slot"]<=2047 and ssa["aggregate_functions"]==4460 and ssa["unit_function_instances"]==4488,"all unchanged original SSA2047 checks")
 unique=C["DU"].scan(M,raw,units);need(unique["status"]=="PASS_COMPLETE_DECLARATION_UNIQUENESS","all full declarations unique")
 cfg=C["CFG"].all_cfg(M,raw,units);need(cfg["status"]=="PASS_ALL_NATIVE_CFG_REACHABILITY"and cfg["aggregate_functions"]==4460 and cfg["unit_function_instances"]==4488,"all physical native CFGs reachable")
 C.update(units=units,summary=summary,unit_comparisons=rows,ssa=ssa,declarations=unique,cfg=cfg,counts=dict(FINAL_COUNTS,external_calls=external,unit_count=64))
 return dict(schema="r47.getw32-fp8.physical-source-gates.v1",counts=C["counts"],all64_original14=True,original_limits=M.LIMITS,original_native_ssa_limit=2047,all_declared_names_unique=True,all_CFGs_reachable=True,physical_source_not_projected=True,unit_comparisons=rows,summary=summary,compiler_executed=False,native_executed=False,stack_image_and_machine_frame_qualification=None)
def model_view(C,fixed,physical_runtime):
 need(physical_runtime==C["after"]["source82"][RP],"entire fixed physical runtime only")
 p8=fixed["NAMESPACE_PRIMITIVES_V8.original.py"];tree=ast.parse(p8)
 entries=[n for n in tree.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=="EXPECTED"for t in n.targets)]
 need(len(entries)==1 and len(entries[0].targets)==1,"one exact original EXPECTED literal")
 expected=ast.literal_eval(entries[0].value);need(type(expected)is dict and len(expected)==36,"unchanged complete original P8 table")
 middle,p7=C["T7"].model_projection(physical_runtime,C["S7"])
 semantic,p25=C["T25"].project_model_runtime(middle,C["S25"])
 need(semantic==C["fp8"]["source82"][RP],"whole semantic runtime equals independently composed FP8 corner")
 alternate,_=C["T25"].apply_bodies(physical_runtime,C["S25"],reverse=True)
 alternate,_=C["T7"].apply_runtime(alternate,C["S7"],reverse=True)
 need(alternate==semantic and getter_runtime(C,semantic)==physical_runtime,"both whole runtime inverse orders and full forward")
 model=C["M"].parse_source(semantic);rows=[]
 for name in sorted(C["getter_names"]):
  original=C["getw"]["donor_parsed"]["definitions"][name];actual=C["physical_parsed"]["definitions"][name]
  need(model["definitions"][name]==original,"one exact complete old getter body")
  key="runtime__"+name;row=expected[key]
  need(row["name"]==name and row["canonical"]=="getw"and row["source_pin"]==pin(original),"one enumerated original P8 full-body binding")
  rows.append(dict(name=name,p8_key=key,p8_expected=row,physical=pin(actual),semantic=pin(original),whole_physical_utf8=actual.decode(),whole_semantic_utf8=original.decode()))
 for name,body in C["physical_parsed"]["definitions"].items():
  if name not in C["getter_names"]:
   need(model["definitions"][name]==body and model["calls"][name]==C["physical_parsed"]["calls"][name],"every other complete function and call sequence unchanged")
 need(len(model["definitions"])==4460 and len(model["definitions"])-32==4428,"all4428 other bodies including FP8 seven+helper retained")
 for row in C["S"]["functions"]:need(model["definitions"][row["name"]]==row["whole_after"].encode(),"no ordinary FP8 HIA projected or shortcut")
 fresh=C["S"]["new_functions"][0];need(model["definitions"][fresh["name"]]==fresh["whole_after"].encode(),"complete new Owner/gradient helper retained")
 original7=json.loads(fixed["GETW32_SEVEN_ACTUAL_BINDING.original.json"])
 need(original7["all1302_and8_executed"]is True and original7["all_original_VM_methods_unchanged"]is True and original7["original_VM"]==pin(fixed["SOURCE_MODEL.original.py"]),"complete original seven-body binding")
 for name,row in original7["executed_physical_bodies"].items():need(pin(C["physical_parsed"]["definitions"][name])==row,"all seven exact physical model bodies retained")
 for name,row in original7["executed_physical_dependencies"].items():need(pin(C["physical_parsed"]["definitions"][name])==row,"all four exact physical model dependencies retained")
 proof=dict(schema="r47.getw32-fp8.exact-original-p8-model-view.v1",physical_runtime=pin(physical_runtime),semantic_runtime=pin(semantic),fp8_independent_corner=pin(C["fp8"]["source82"][RP]),original_p8_code=pin(p8),original_p8_expected_table_entries=36,whole32=rows,other4428_bodies_and_calls_identical=True,both_full_runtime_inverse_orders_equal=True,original_EXPECTED_table_unmodified=True,no_namespace_or_suffix_acceptance_added=True,ordinary_FP8_Owner_gradient_HIA_unmodified=True,projection7=p7,projection25=p25,physical_source_units_ABI_DAG_SSA_CFG_not_projected=True,model_view_must_not_be_written_to_compiler_inputs=True,seven_physical_full_HIA_1302_plus8_replay_still_required=True,original_V10_not_rerun_here=True,new_model_SOURCE_cold_native_qualification=None)
 return semantic,proof
def projection_negative_controls(C,fixed):
 physical=C["after"]["source82"][RP];rows=[]
 semantic,p=model_view(C,fixed,physical);need(semantic==C["fp8"]["source82"][RP],"positive whole model relation")
 getter=sorted(C["getter_names"])[0];actual=C["physical_parsed"]["definitions"][getter]
 mutations=[
  ("unprojected_original_getters",semantic),
  ("one_unknown_complete_getter_callee",once(physical,actual,actual.replace(b'"function":"getw"',b'"function":"getw_unapproved"',1))if b'"function":"getw"'in actual else physical+b"\n"),
  ("altered_FP8_helper",physical.replace(C["S"]["new_functions"][0]["whole_after"].encode(),C["S"]["new_functions"][0]["whole_after"].encode()+b"\n",1)),
  ("extra_namespace_alias",physical+b"fn runtime__r43_local_getw_unapproved() -> () effects() entry(b0)\nblock b0()\n  ret()\nend\n")
 ]
 for name,raw in mutations:
  need(raw!=physical,"actual changed complete input")
  try:model_view(C,fixed,raw)
  except AssertionError:rows.append(dict(name=name,rejected=True,input=pin(raw)))
  else:raise AssertionError("accepted unsupported model view "+name)
 return dict(schema="r47.getw32-fp8.model-projection-boundaries.v1",positive_complete_relation=True,negative_controls=rows,original_p8_table_unchanged=True,hia_model_executed=False,native_executed=False)
def full_inverse(C,after_index):
 for g,count in zip(GROUPS,(82,14,14)):
  need(len(C["after"][g])==count and set(after_index[g])==set(C["after"][g]),"all output index members")
  for n,b in C["after"][g].items():need(pin(b)==ident(after_index[g][n]),"all output index byte identities")
 need(after_index["limits"]==C["M"].LIMITS,"unchanged original14 output limits")
 return dict(schema="r47.getw32-fp8.complete110-inverse.v1",before_index=C["index"],after_index=after_index,groups={g:{n:dict(before=pin(b),after=pin(C["after"][g][n]),before_utf8=b.decode(),after_utf8=C["after"][g][n].decode())for n,b in C["parent"][g].items()}for g in GROUPS},both_complete110_orders_equal=True,both_complete110_inverses_equal=True,changed_functions=39,new_functions=1,all_old_ABI_preserved=True,changed_client_modules=2,other26_clients_unchanged=True,compiler_executed=False,native_executed=False)
