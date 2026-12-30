"""Current complete physical gate with exact legacy construction and current110 custody."""
import hashlib,json
from pathlib import Path
RP="tools/current_runtime/source/runtime.hepta"
FINAL_COUNTS=dict(functions=4461,blocks=44272,instructions=211637)
LEGACY_COUNTS=dict(functions=4460,blocks=44257,instructions=211191)
CURRENT_COUNTS=dict(FINAL_COUNTS,external_calls=26487,unit_count=64)
GROUPS=(("source82",82),("client14",14),("canonical_client14",14))
LIMITS={"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096}
H="/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1"
SOURCE_INDEX=dict(path=H+"/page-cursor-original65-actual-v1/DIAGNOSTIC_SOURCE_INDEX.json",bytes=41148,sha256="38d66e1833ddf96197e2fd69e2da495cd771ce210c29102babdd801cc25d3b17")
ORIGIN_INDEX=dict(path=H+"/page-cursor-110-prepared-v1/STATIC_SOURCE_INDEX.json",bytes=41471,sha256="5a34f7f0163e344186ab4c9ffc1f2ded0c8ca301ffea6ebe8749ea98c0fe2bba")
MEMBER_MAP=dict(bytes=94135,sha256="0cf8c0a434451d9a50f5a9b25d466021b597538baeca8e3feaa1ac44351d248f")
QUERY="native_f32_graph_external_owner_r46_v1"
CURRENT_QUERY=dict(bytes=13750,sha256="ece5b2455037730992eb4599031d0ffb0fce0cb0d83ab2a205e0778cbe6022f6")
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def legacy_relations(C,fixed,base):
 M,G=C["M"],C["G"];raw,units,summary=G.original_gate(M,C["after"],Path(base))
 need(raw==C["after"]["source82"][RP]and len(units)==64,"complete physical original64 gate")
 old_by={e["name"]:(e,b,p)for e,b,p in C["getw"]["donor_units"]};by={e["name"]:(e,b,p)for e,b,p in units}
 need(list(old_by)==list(by),"original ordered64 owners")
 providers={};sig={}
 for e,b,p in units:
  for n in p["exports"]:
   need(n not in providers,"one complete exported provider");providers[n]=e["name"];sig[n]=p["signatures"][n]
 need(C["root_names"]=={"cast_public_to_copy_r48_v1","normalization_cast_complex_export_r47_v1","normalization_cast_backward_r46_v1","to_tensor"}and C["root_spec"]["delta"]["external_calls"]==1 and C["root_spec"]["delta"]["call_sites"]==4,"exact root component scope and independent call delta")
 rows=[];external=0;fresh=C["S"]["new_functions"][0];changed=C["getter_names"]|set(C["fp8_names"])|C["root_names"]|{"native_f32_graph_external_owner_r46_v1"}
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
 need(external==C["fp8_proof"]["counts_after"]["external_calls"]+3+C["root_spec"]["delta"]["external_calls"]==25246,"independent complete64 imported call census: one new imported dptr and three local getters")
 need({k:C["physical_parsed"][k]for k in LEGACY_COUNTS}==LEGACY_COUNTS,"complete parsed physical e09 aggregate counts")
 need(summary["global_exports"]==C["getw"]["donor_summary"]["global_exports"]+1,"one additional helper export")
 return raw,units,summary,rows,external

def ident(r):return {k:r[k]for k in("bytes","sha256")}
def describe(groups):return {g:{n:pin(b)for n,b in groups[g].items()}for g,_ in GROUPS}
def function_delta(before,after):
 a,b=before["definitions"],after["definitions"];common=set(a)&set(b)
 changed=sorted(n for n in common if a[n]!=b[n])
 return dict(legacy_functions=len(a),current_functions=len(b),added=sorted(set(b)-set(a)),removed=sorted(set(a)-set(b)),changed=changed,unchanged=len(common)-len(changed),
  rows=[dict(function=n,before=pin(a[n])if n in a else None,after=pin(b[n])if n in b else None)for n in sorted(set(a)|set(b))])
def bind_current(C):
 B=C["current_physical_binding"]
 need(type(B)is dict and B["schema"]=="r47.page-cursor.current-physical-binding.v1","exact current physical binding schema")
 ep=B["current_endpoint"];need(set(ep)=={"source_index","original_index","member_path_map"},"three canonical endpoint rows")
 need(ep["source_index"]==SOURCE_INDEX and ep["original_index"]==ORIGIN_INDEX,"actual canonical AI395 source and origin rows")
 need(ident(ep["member_path_map"])==MEMBER_MAP and Path(ep["member_path_map"]["path"]).is_absolute(),"exact materialized member map row")
 for key,expected in(("source_index_raw",SOURCE_INDEX),("origin_index_raw",ORIGIN_INDEX),("member_path_map_raw",MEMBER_MAP)):
  need(type(B[key])is bytes and pin(B[key])==ident(expected),"whole pinned "+key)
 source=json.loads(B["source_index_raw"]);origin=json.loads(B["origin_index_raw"]);mapping=json.loads(B["member_path_map_raw"])
 need(source["limits"]==origin["limits"]==LIMITS==dict(C["M"].LIMITS),"all original14 literal limits")
 need({k:source[k]for k in CURRENT_COUNTS}=={k:origin[k]for k in CURRENT_COUNTS}==B["counts"]==CURRENT_COUNTS,"whole index and requested current counts")
 need(mapping["original_source_index"]==SOURCE_INDEX and mapping["original_origin_index"]==ORIGIN_INDEX,"map canonical originals exact")
 need(ident(mapping["original_index_bytes"])==ident(SOURCE_INDEX)and ident(mapping["original_origin_index_bytes"])==ident(ORIGIN_INDEX),"map whole original local copies exact")
 members=mapping["members"];need(type(members)is list and len(members)==110,"all110 map rows")
 mapped={}
 for row in members:
  key=(row["group"],row["name"]);need(key not in mapped,"one original/local mapping per member");mapped[key]=row
  need(row["original_put_fsync_and_full_readback"]is True and row["whole_utf8_roundtrip"]is True,"retained complete materialization receipt fields")
 after=C["after"];legacy=C["legacy_after"];local=B["actual_local_members"]
 need(set(after)==set(legacy)==set(local)=={g for g,_ in GROUPS},"three complete current and legacy groups")
 checked=[]
 for g,count in GROUPS:
  need(len(source[g])==len(origin[g])==len(after[g])==len(legacy[g])==len(local[g])==count,"full group population "+g)
  need(set(source[g])==set(origin[g])==set(after[g])==set(legacy[g])==set(local[g]),"full group members "+g)
  for name,raw in after[g].items():
   need(type(raw)is bytes and type(legacy[g][name])is bytes,"whole current and legacy member bytes")
   row=mapped[(g,name)]
   need(row["original"]==source[g][name] and ident(origin[g][name])==ident(row["original"]),"complete original row bound to both indexes")
   need(row["desktop"]==local[g][name] and Path(local[g][name]["path"]).is_absolute(),"exact actual local member row")
   need(pin(raw)==ident(source[g][name])==ident(local[g][name]),"whole current member exact")
   checked.append(dict(group=g,name=name,original=row["original"],desktop=local[g][name],current=pin(raw),legacy=pin(legacy[g][name])))
 need(set(mapped)=={(g,n)for g,_ in GROUPS for n in after[g]},"all110 map bijection")
 need(B["legacy_member_pins"]==describe(legacy),"whole legacy110 constructed in this process")
 old=C["M"].parse_source(legacy["source82"][RP]);current=C["M"].parse_source(after["source82"][RP])
 need(old==C["legacy_physical_parsed"] and current==C["physical_parsed"],"both complete runtime parses independently equal supplied objects")
 delta=function_delta(old,current)
 need(delta==B["complete_e09_to_current_function_delta"],"every old/new function body row and complete delta")
 need(delta["legacy_functions"]==4460 and delta["current_functions"]==4461 and len(delta["added"])==1 and not delta["removed"] and len(delta["changed"])==64 and delta["unchanged"]==4396,"complete current47 plus one page-cursor function delta")
 need(QUERY in delta["changed"] and pin(current["definitions"][QUERY])==CURRENT_QUERY,"whole current13750 Query body")
 for n in old["definitions"]:need(old["signatures"][n]==current["signatures"][n],"every retained aggregate complete ABI/effects")
 return dict(schema="r47.page-cursor.current-physical-input-binding.v1",current_endpoint=ep,members=checked,complete_e09_to_current_function_delta=delta,
  every_current_member_bound_to_two_original_indexes=True,legacy_reconstructed_in_current_process=True,historical_SOURCE_or_machine_qualification_transferred=False)

def physical_gate(C,fixed,base):
 binding=bind_current(C);M,G=C["M"],C["G"]
 raw,units,summary=G.original_gate(M,C["after"],Path(base))
 need(raw==C["after"]["source82"][RP]and len(units)==64,"complete current physical original64 gate")
 need(dict(M.LIMITS)==LIMITS,"all original14 limits unchanged")
 legacy_context=dict(C);legacy_context.update(after=C["legacy_after"],physical_parsed=C["legacy_physical_parsed"])
 legacy_raw,legacy_units,legacy_summary,legacy_rows,legacy_external=legacy_relations(legacy_context,fixed,base)
 need(legacy_raw==C["legacy_after"]["source82"][RP]and legacy_external==25246,"newly constructed complete legacy corner only")
 old_by={e["name"]:(e,b,p)for e,b,p in legacy_units};by={e["name"]:(e,b,p)for e,b,p in units}
 need(len(old_by)==len(by)==64 and list(old_by)==list(by),"all64 original ordered owners")
 providers={};sig={}
 for e,b,p in units:
  for n in p["exports"]:
   need(n not in providers,"one complete current exported provider");providers[n]=e["name"];sig[n]=p["signatures"][n]
 need(len(providers)==summary["global_exports"]==4472==legacy_summary["global_exports"]+1,"complete current provider census and one current helper")
 rows=[];external=0;instances=0
 for owner,(e,b,p)in old_by.items():
  ne,nb,np=by[owner];path=C["owner_paths"][owner]
  need(ne["name"]==e["name"]and ne["path"]==e["path"],"same original owner and physical path")
  need(C["after"]["source82"][path]==nb and C["legacy_after"]["source82"][path]==b,"both complete owner sources exact")
  defs=set(np["definitions"]);imports=dict(np["imports"]);exports=list(np["exports"])
  need(set(np["signatures"])==defs|set(imports),"no hidden current signature")
  need(len(exports)==len(set(exports))and set(exports)<=defs and not(defs&set(imports)),"current complete definition/export/import population")
  for n,v in imports.items():need(n in providers and v==sig[n],"every current imported full provider ABI/effects")
  for n in set(p["signatures"])&set(np["signatures"]):need(np["signatures"][n]==p["signatures"][n],"all retained original full owner ABI/effects")
  for n,body in np["definitions"].items():
   want=p["definitions"][n]if owner in M.SUPPORT else C["physical_parsed"]["definitions"][n]
   need(body==want,"all current aggregate/owner bodies exact")
   if n in p["definitions"]and body==p["definitions"][n]:need(np["calls"][n]==p["calls"][n],"unchanged complete function call order")
  if owner in M.SUPPORT:need(nb==b,"all original complete support owners unchanged")
  need(set(summary["module_dependencies"][owner])=={providers[n]for n in imports},"exact current physical dependency DAG")
  unit_external=sum(n.decode()in imports for n in M.CALL.findall(nb));external+=unit_external;instances+=len(defs)
  rows.append(dict(owner=owner,before=pin(b),after=pin(nb),signatures_before=len(p["signatures"]),signatures_after=len(np["signatures"]),definitions_before={n:pin(x)for n,x in p["definitions"].items()},definitions_after={n:pin(x)for n,x in np["definitions"].items()},imports_before=G.plain(p["imports"]),imports_after=G.plain(np["imports"]),exports_before=p["exports"],exports_after=np["exports"],blocks=np["blocks"],instructions=np["instructions"],
   definitions_added=sorted(defs-set(p["definitions"])),definitions_removed=sorted(set(p["definitions"])-defs),imports_added=sorted(set(imports)-set(p["imports"])),imports_removed=sorted(set(p["imports"])-set(imports)),all_calls_before=G.plain(p["calls"]),all_calls_after=G.plain(np["calls"]),imported_call_occurrences=unit_external))
 need(external==26487==C["current_physical_binding"]["counts"]["external_calls"],"independent complete64 imported call census")
 need(instances==4489,"all64 current defined function instances")
 need({k:C["physical_parsed"][k]for k in FINAL_COUNTS}==FINAL_COUNTS,"complete parsed current physical aggregate counts")
 ssa=C["SG"].verify(M,raw,units,fixed["SSA_CHECK.original.py"],fixed["SSA_PROFILE.json"])
 need(ssa["status"]=="PASS_ORIGINAL_NATIVE_SSA_CAPACITY"and ssa["maximum_highest_slot"]<=2047 and ssa["aggregate_functions"]==4461 and ssa["unit_function_instances"]==4489,"all unchanged original SSA2047 checks")
 unique=C["DU"].scan(M,raw,units);need(unique["status"]=="PASS_COMPLETE_DECLARATION_UNIQUENESS"and unique["aggregate_functions"]==4461 and unique["unit_function_instances"]==4489 and unique["unit_count"]==64,"all full declarations unique")
 cfg=C["CFG"].all_cfg(M,raw,units);need(cfg["status"]=="PASS_ALL_NATIVE_CFG_REACHABILITY"and cfg["aggregate_functions"]==4461 and cfg["unit_function_instances"]==4489,"all physical native CFGs reachable")
 C.update(units=units,summary=summary,unit_comparisons=rows,ssa=ssa,declarations=unique,cfg=cfg,counts=dict(FINAL_COUNTS,external_calls=external,unit_count=64))
 return dict(schema="r47.page-cursor.current-physical-source-gates.v1",counts=C["counts"],all64_original14=True,original_limits=M.LIMITS,original_native_ssa_limit=2047,all_declared_names_unique=True,all_CFGs_reachable=True,physical_source_not_projected=True,unit_comparisons=rows,summary=summary,compiler_executed=False,native_executed=False,stack_image_and_machine_frame_qualification=None,complete_current_input_binding=binding,legacy_construction=dict(runtime=pin(legacy_raw),counts=dict(LEGACY_COUNTS,external_calls=legacy_external,unit_count=64),unit_comparisons=legacy_rows,qualification_transferred=False),all_current_gate_inputs_physical=True)

# The original R47 gate above remains the complete unchanged implementation.
# This entry executes it on the explicit prior47 endpoint, then verifies c8fd.
ORIGINAL_R47_PHYSICAL_GATE=physical_gate
R54_FINAL_COUNTS=dict(functions=4470,blocks=44361,instructions=211340)
R54_CURRENT_COUNTS=dict(R54_FINAL_COUNTS,external_calls=26478,unit_count=64)
R54_INSTANCES=4498
R54_ENDPOINT=json.loads("{\"source_index\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-canonical16-source-v2/CANONICAL_SOURCE_INDEX.json\",\"bytes\":41463,\"sha256\":\"e04b67b7dacf2ccb79d0c651e6be942b0d3a00c0db2690d82da5201fb602a672\"},\"original_index\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-canonical16-source-v2/ORIGIN_SOURCE_INDEX.json\",\"bytes\":41460,\"sha256\":\"0dd9e43aae796df57d0469b4817ad83385351ab8da82d34f75885e708214273e\"},\"member_path_map\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-canonical16-source-v2/MEMBER_PATH_MAP.json\",\"bytes\":96385,\"sha256\":\"60ccb3bdcd74ff4d55f79be3ac76faa6f442eaebb7916162557a890020f6a22d\"}}")
R54_SELECTED_INDEX=json.loads("{\"bytes\":22939,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-module80-candidate-source-v5b/SOURCE_INDEX.json\",\"sha256\":\"c8fd9ba14e923944698af07fe164892645bd7074c628b1cf19a483e5ead4e98a\"}")
R54_BINDING_KEYS={"schema","current_endpoint","source_index_raw","origin_index_raw","member_path_map_raw","actual_local_members","legacy_member_pins","counts","complete_e09_to_current_function_delta","complete_prior47_to_current_function_delta"}
def prior47_context(C):
 need(type(C)is dict,"complete current physical context")
 for key in("after","physical_parsed","legacy_after","legacy_physical_parsed","prior47_after","prior47_physical_parsed","prior47_physical_binding","current_physical_binding"):
  need(key in C,"explicit complete current/legacy/prior47 context field "+key)
 prior=dict(C);prior.update(after=C["prior47_after"],physical_parsed=C["prior47_physical_parsed"],current_physical_binding=C["prior47_physical_binding"])
 need(prior["legacy_after"]is C["legacy_after"]and prior["legacy_physical_parsed"]is C["legacy_physical_parsed"],"fresh e09 context retained independently of prior47")
 return prior
def c8fd_delta_relations(old,prior,current,B):
 need({k:old[k]for k in LEGACY_COUNTS}==LEGACY_COUNTS,"complete fresh e09 aggregate counts")
 need({k:prior[k]for k in FINAL_COUNTS}==FINAL_COUNTS,"complete explicit prior47 aggregate counts")
 need({k:current[k]for k in R54_FINAL_COUNTS}==R54_FINAL_COUNTS,"complete current4470 aggregate counts")
 prior_delta=function_delta(prior,current);e09_delta=function_delta(old,current)
 need(prior_delta==B["complete_prior47_to_current_function_delta"],"every prior47/current body row and complete delta")
 need(prior_delta["legacy_functions"]==4461 and prior_delta["current_functions"]==4470 and len(prior_delta["changed"])==65 and len(prior_delta["added"])==9 and not prior_delta["removed"]and prior_delta["unchanged"]==4396,"complete prior47/current65+9 function population")
 need(e09_delta==B["complete_e09_to_current_function_delta"],"every independently recomputed fresh e09/current body row")
 need(e09_delta["legacy_functions"]==4460 and e09_delta["current_functions"]==4470 and not e09_delta["removed"],"fresh e09/current retained complete function population")
 for label,before in(("e09",old),("prior47",prior)):
  need(set(before["definitions"])<=set(current["definitions"]),"every "+label+" aggregate function retained")
  for n in before["definitions"]:
   need(before["signatures"][n]==current["signatures"][n],"every retained "+label+" aggregate complete ABI/effects")
   if before["definitions"][n]==current["definitions"][n]:need(before["calls"][n]==current["calls"][n],"every unchanged "+label+" aggregate call order")
 need(current["definitions"][QUERY]==prior["definitions"][QUERY]and pin(current["definitions"][QUERY])==CURRENT_QUERY,"exact prior page-cursor Query body retained")
 return prior_delta,e09_delta
def bind_c8fd_current(C):
 B=C["current_physical_binding"]
 need(type(B)is dict and set(B)==R54_BINDING_KEYS and B["schema"]=="r54.c8fd.current-physical-binding.v1","exact complete current4470 physical binding schema")
 ep=B["current_endpoint"];need(ep==R54_ENDPOINT,"three exact current4470 canonical endpoint rows")
 for key,row in(("source_index_raw",ep["source_index"]),("origin_index_raw",ep["original_index"]),("member_path_map_raw",ep["member_path_map"])):
  need(type(B[key])is bytes and pin(B[key])==ident(row),"whole current4470 pinned "+key)
 source=json.loads(B["source_index_raw"]);origin=json.loads(B["origin_index_raw"]);mapping=json.loads(B["member_path_map_raw"])
 need(len(source)==len(origin)==16 and set(source)==set(origin),"entire current canonical16 and origin16 fields")
 need(source["schema"]=="r54.canonical110.physical-source-input-index.v1"and origin["schema"]=="r54.normalized110.original-source-input-index.v1","explicit current canonical16 and origin16 schemas")
 need(source["original_index"]==ep["original_index"]and origin["original_index"]==source["parent_index"]==origin["parent_index"]==R54_SELECTED_INDEX,"complete actual current canonical/origin/selected ancestry")
 need(source["limits"]==origin["limits"]==LIMITS==dict(C["M"].LIMITS),"all current original14 literal limits")
 need({k:source[k]for k in R54_CURRENT_COUNTS}=={k:origin[k]for k in R54_CURRENT_COUNTS}==B["counts"]==R54_CURRENT_COUNTS,"whole current4470 index and requested counts")
 for key in("qualification","full_SOURCE_admission","actual_native"):
  need(source[key]is None and origin[key]is None,"no index qualification transferred "+key)
 need(mapping["schema"]=="r54.canonical110.complete-path-identity-map.v1"and mapping["normalization_preserves_all110_member_bytes"]is True,"exact full current110 materialization map")
 need(mapping["original_source_index"]==mapping["original_index_bytes"]==ep["source_index"]and mapping["original_origin_index"]==mapping["original_origin_index_bytes"]==ep["original_index"],"map complete current canonical/origin index rows")
 need(mapping["member_counts"]=={g:n for g,n in GROUPS}and mapping["full_SOURCE_admission"]is None and mapping["actual_native"]is None,"complete source-only current110 map scope")
 members=mapping["members"];need(type(members)is list and len(members)==110,"all110 current map rows")
 mapped={}
 for row in members:
  key=(row["group"],row["name"]);need(key not in mapped,"one current original/local mapping per member");mapped[key]=row
  need(row["original_put_fsync_and_full_readback"]is True and row["whole_utf8_roundtrip"]is True,"retained complete current materialization receipt fields")
 after=C["after"];legacy=C["legacy_after"];prior=C["prior47_after"];local=B["actual_local_members"];groups={g for g,n in GROUPS}
 need(set(after)==set(legacy)==set(prior)==set(local)==groups,"three complete current/prior47/fresh e09 groups")
 checked=[]
 for g,count in GROUPS:
  need(len(source[g])==len(origin[g])==len(after[g])==len(prior[g])==len(legacy[g])==len(local[g])==count,"complete current/prior47/e09 group population "+g)
  need(set(source[g])==set(origin[g])==set(after[g])==set(prior[g])==set(legacy[g])==set(local[g]),"complete current/prior47/e09 group members "+g)
  for name,raw in after[g].items():
   need(type(raw)is bytes and type(prior[g][name])is bytes and type(legacy[g][name])is bytes,"whole three-endpoint member bytes")
   row=mapped[(g,name)]
   need(row["original"]==row["desktop"]==local[g][name]==source[g][name]==origin[g][name]and Path(local[g][name]["path"]).is_absolute(),"actual current source/local rows exactly bound to both full indexes")
   need(pin(raw)==ident(source[g][name]),"whole current4470 member exact")
   checked.append(dict(group=g,name=name,original=row["original"],desktop=local[g][name],current=pin(raw),prior47=pin(prior[g][name]),legacy=pin(legacy[g][name])))
 need(set(mapped)=={(g,n)for g,count in GROUPS for n in after[g]},"complete current110 map bijection")
 need(B["legacy_member_pins"]==describe(legacy),"whole fresh e09 constructed legacy110 pins")
 BP="tools/current_runtime/build.py"
 need(after["source82"][BP]==prior["source82"][BP]==legacy["source82"][BP],"all three whole original parser sources identical")
 M=C["M"];old=M.parse_source(legacy["source82"][RP]);previous=M.parse_source(prior["source82"][RP]);current=M.parse_source(after["source82"][RP])
 need(old==C["legacy_physical_parsed"]and previous==C["prior47_physical_parsed"]and current==C["physical_parsed"],"three independent complete runtime parses equal supplied objects")
 prior_delta,e09_delta=c8fd_delta_relations(old,previous,current,B)
 return dict(schema="r54.c8fd.current-physical-input-binding.v1",current_endpoint=ep,members=checked,
  complete_prior47_to_current_function_delta=prior_delta,complete_e09_to_current_function_delta=e09_delta,
  every_current_member_bound_to_two_original_indexes=True,legacy_reconstructed_in_current_process=True,
  prior47_binding_reexecuted_in_current_process=True,historical_SOURCE_or_machine_qualification_transferred=False)
def physical_gate(C,fixed,base):
 prior=prior47_context(C)
 prior_shape=ORIGINAL_R47_PHYSICAL_GATE(prior,fixed,base)
 need(prior_shape["counts"]==CURRENT_COUNTS and prior_shape["legacy_construction"]["counts"]==dict(LEGACY_COUNTS,external_calls=25246,unit_count=64),"whole original prior47 and fresh e09 gates executed")
 binding=bind_c8fd_current(C);M,G=C["M"],C["G"]
 raw,units,summary=G.original_gate(M,C["after"],Path(base))
 need(raw==C["after"]["source82"][RP]and len(units)==64,"complete current4470 physical original64 gate")
 need(dict(M.LIMITS)==LIMITS,"all original14 limits unchanged at current4470 gate")
 old_by={e["name"]:(e,b,p)for e,b,p in prior["units"]};by={e["name"]:(e,b,p)for e,b,p in units}
 need(len(old_by)==len(by)==64 and list(old_by)==list(by),"all64 prior47/current ordered owners")
 providers={};sig={};prior_providers={};prior_sig={}
 for e,b,p in prior["units"]:
  for n in p["exports"]:
   need(n not in prior_providers,"one complete prior47 exported provider");prior_providers[n]=e["name"];prior_sig[n]=p["signatures"][n]
 for e,b,p in units:
  for n in p["exports"]:
   need(n not in providers,"one complete current4470 exported provider");providers[n]=e["name"];sig[n]=p["signatures"][n]
 need(len(providers)==summary["global_exports"]and len(prior_providers)==prior["summary"]["global_exports"],"full64 actual current and prior47 provider census")
 for n in set(prior_sig)&set(sig):need(prior_sig[n]==sig[n],"every retained complete provider ABI/effects")
 provider_relation=dict(before=prior_providers,after=providers,added=sorted(set(providers)-set(prior_providers)),
  removed=sorted(set(prior_providers)-set(providers)),changed_owner=sorted(n for n in set(providers)&set(prior_providers)if providers[n]!=prior_providers[n]),
  count_before=len(prior_providers),count_after=len(providers),counts_derived_from_all64_actual_exports=True)
 rows=[];external=0;instances=0
 for owner,(e,b,p)in old_by.items():
  ne,nb,np=by[owner];path=C["owner_paths"][owner]
  need(ne["name"]==e["name"]and ne["path"]==e["path"],"same prior47/current owner and physical path")
  need(C["after"]["source82"][path]==nb and C["prior47_after"]["source82"][path]==b,"both complete prior47/current owner sources exact")
  defs=set(np["definitions"]);imports=dict(np["imports"]);exports=list(np["exports"])
  need(set(np["signatures"])==defs|set(imports),"no hidden current4470 signature")
  need(len(exports)==len(set(exports))and set(exports)<=defs and not(defs&set(imports)),"current4470 complete definition/export/import population")
  for n,v in imports.items():need(n in providers and v==sig[n],"every current4470 imported full provider ABI/effects")
  for n in set(p["signatures"])&set(np["signatures"]):need(np["signatures"][n]==p["signatures"][n],"all retained prior47 full owner ABI/effects")
  for n,body in np["definitions"].items():
   want=p["definitions"][n]if owner in M.SUPPORT else C["physical_parsed"]["definitions"][n]
   need(body==want,"all current4470 aggregate/core-owner and original support-owner bodies exact")
   if n in p["definitions"]and body==p["definitions"][n]:need(np["calls"][n]==p["calls"][n],"unchanged complete prior47/current function call order")
  if owner in M.SUPPORT:need(nb==b,"all original complete support owners unchanged at current4470")
  need(set(summary["module_dependencies"][owner])=={providers[n]for n in imports},"exact current4470 physical dependency DAG")
  unit_external=sum(n.decode()in imports for n in M.CALL.findall(nb));external+=unit_external;instances+=len(defs)
  rows.append(dict(owner=owner,before=pin(b),after=pin(nb),signatures_before=len(p["signatures"]),signatures_after=len(np["signatures"]),
   definitions_before={n:pin(x)for n,x in p["definitions"].items()},definitions_after={n:pin(x)for n,x in np["definitions"].items()},
   imports_before=G.plain(p["imports"]),imports_after=G.plain(np["imports"]),exports_before=p["exports"],exports_after=np["exports"],
   blocks=np["blocks"],instructions=np["instructions"],definitions_added=sorted(defs-set(p["definitions"])),definitions_removed=sorted(set(p["definitions"])-defs),
   imports_added=sorted(set(imports)-set(p["imports"])),imports_removed=sorted(set(p["imports"])-set(imports)),
   all_calls_before=G.plain(p["calls"]),all_calls_after=G.plain(np["calls"]),imported_call_occurrences=unit_external))
 need(external==R54_CURRENT_COUNTS["external_calls"]==C["current_physical_binding"]["counts"]["external_calls"],"independent complete current64 imported call census")
 need(instances==R54_INSTANCES,"all64 current4470 defined function instances")
 need({k:C["physical_parsed"][k]for k in R54_FINAL_COUNTS}==R54_FINAL_COUNTS,"complete parsed current4470 physical aggregate counts")
 ssa=C["SG"].verify(M,raw,units,fixed["SSA_CHECK.original.py"],fixed["SSA_PROFILE.json"])
 need(ssa["status"]=="PASS_ORIGINAL_NATIVE_SSA_CAPACITY"and ssa["maximum_highest_slot"]<=2047 and ssa["aggregate_functions"]==4470 and ssa["unit_function_instances"]==R54_INSTANCES,"all unchanged original current4470 SSA2047 checks")
 unique=C["DU"].scan(M,raw,units)
 need(unique["status"]=="PASS_COMPLETE_DECLARATION_UNIQUENESS"and unique["aggregate_functions"]==4470 and unique["unit_function_instances"]==R54_INSTANCES and unique["unit_count"]==64,"all full current4470 declarations unique")
 cfg=C["CFG"].all_cfg(M,raw,units)
 need(cfg["status"]=="PASS_ALL_NATIVE_CFG_REACHABILITY"and cfg["aggregate_functions"]==4470 and cfg["unit_function_instances"]==R54_INSTANCES,"all current4470 physical native CFGs reachable")
 prior_results=dict(physical=prior_shape,ssa=prior["ssa"],declarations=prior["declarations"],cfg=prior["cfg"])
 C.update(units=units,summary=summary,unit_comparisons=rows,ssa=ssa,declarations=unique,cfg=cfg,counts=dict(R54_FINAL_COUNTS,external_calls=external,unit_count=64))
 return dict(schema="r54.c8fd.current-physical-source-gates.v1",counts=C["counts"],all64_original14=True,original_limits=M.LIMITS,
  original_native_ssa_limit=2047,all_declared_names_unique=True,all_CFGs_reachable=True,physical_source_not_projected=True,
  unit_comparisons=rows,summary=summary,complete_provider_relation=provider_relation,compiler_executed=False,native_executed=False,
  stack_image_and_machine_frame_qualification=None,complete_current_input_binding=binding,
  legacy_construction=prior_shape["legacy_construction"],complete_prior47_gate_results=prior_results,
  original_prior47_gate_reexecuted=True,all_current_gate_inputs_physical=True)

MATCHING_BINDING_K=json.loads('{"derivation":{"bytes":90642,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-matching-inspection-source110-v1/COMPLETE110_DERIVATION.json","sha256":"82d83fc199dc49b36de20185233640c8ccd916838d948e0d42b8de288d93ad96"},"endpoint":{"member_path_map":{"bytes":90130,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-matching-inspection-source110-v1/MEMBER_PATH_MAP.prepared.json","sha256":"26361323c57c4b6111d17174ddae686e19b542d5e9f0a034436e72faa9ab8e4d"},"original_index":{"bytes":42147,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-matching-inspection-source110-v1/ORIGIN_SOURCE_INDEX.prepared.json","sha256":"d64fe938807288533dd238c32d2e4e7b81a08f23bd942fa1f1b0a2c210766fc3"},"source_index":{"bytes":42152,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-matching-inspection-source110-v1/SOURCE_INDEX.prepared.json","sha256":"8a60cb3b905d62d7540d62e9cfbc815c3b170f40a741fc2236b8a7c1aa65d4dc"}},"tensor_after":{"bytes":199341,"sha256":"71dff499c6218fca7ae4c9e7afa3d1e4481c8249e270894fef8ab9791d30686d"},"tensor_before":{"bytes":196346,"sha256":"48347eabb21713742b59a20d36c93fce0cb24964ad8465580c29e6765f3f3fa8"},"tensor_inverse":{"bytes":418678,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-matching-inspection-source110-v1/CLIENT_PATCH_WHOLE_INVERSE.json","sha256":"fa62ed8acaa9730dc5a88d5a12a10e19f0522cf109c41a0039bf49656e50460f"},"tensor_manifest":{"bytes":6115,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-matching-inspection-source110-v1/MATCHING_CLIENT_CANDIDATE.json","sha256":"a596abdf71816b504a67a1442c7769fe844cbd3fd130b77103df7cd9ec80353b"}}')

# Keep the complete original R47 and c8fd physical algorithms above unchanged.
# Reexecute the old canonical binding on its actual bytes, then independently
# bind the matching endpoint before the original physical gate checks new bytes.
ORIGINAL_C8FD_INPUT_BINDING=bind_c8fd_current
def matching_binding_inputs(C):
 B=C['current_physical_binding'];old=C['matching_original_current_endpoint']
 need(type(B)is dict and set(B)==R54_BINDING_KEYS and B['schema']=='r54.c8fd.current-physical-binding.v1','complete matching physical binding roles')
 ep=B['current_endpoint'];need(ep==MATCHING_BINDING_K['endpoint'],'three exact new matching endpoint rows')
 need(type(old)is dict and set(old)=={'endpoint','index','origin','index_raw','origin_raw','map','map_raw','actual_local_members','after'},'entire original canonical endpoint and all110 original bytes')
 need(old['endpoint']==R54_ENDPOINT,'original canonical authority remains separate')
 for key,rawkey,parsedkey in(('source_index','source_index_raw','index'),('original_index','origin_index_raw','origin'),('member_path_map','member_path_map_raw','map')):
  need(type(B[rawkey])is bytes and pin(B[rawkey])==ident(ep[key]),'entire matching '+key)
  oldkey={'source_index_raw':'index_raw','origin_index_raw':'origin_raw','member_path_map_raw':'map_raw'}[rawkey]
  need(type(old[oldkey])is bytes and pin(old[oldkey])==ident(R54_ENDPOINT[key])and json.loads(old[oldkey])==old[parsedkey],'entire preserved original canonical '+key)
 source=json.loads(B['source_index_raw']);origin=json.loads(B['origin_index_raw']);mapping=json.loads(B['member_path_map_raw'])
 need(len(source)==len(origin)==16 and set(source)==set(origin),'all16 complete new source and origin fields')
 need(source['schema']=='r54.matching-inspection.complete110-input-index.v1'and origin['schema']=='r54.matching-inspection.complete110-origin-input-index.v1','explicit new matching source/origin schemas')
 need(source['original_index']==ep['original_index']and source['parent_index']==origin['parent_index']==origin['original_index']==R54_ENDPOINT['source_index'],'complete new16/new16/old16 ancestry')
 need(source['limits']==origin['limits']==old['index']['limits']==old['origin']['limits']==LIMITS==dict(C['M'].LIMITS),'all original14 limits unchanged across matching lineage')
 need({k:source[k]for k in R54_CURRENT_COUNTS}=={k:origin[k]for k in R54_CURRENT_COUNTS}==B['counts']==R54_CURRENT_COUNTS,'complete matching4470 counts')
 for key in('qualification','full_SOURCE_admission','actual_native'):
  need(source[key]is None and origin[key]is None,'new index carries no qualification '+key)
 need(mapping['schema']=='r54.matching-inspection.complete110-path-and-byte-relation.v1'and mapping['normalization_preserves_all110_member_bytes']is False,'explicit one-change source mapping')
 need(mapping['source_index']==ep['source_index']and mapping['origin_index']==ep['original_index']and mapping['original_source_index']==R54_ENDPOINT['source_index']and mapping['original_origin_index']==R54_ENDPOINT['original_index']and mapping['original_member_map']==R54_ENDPOINT['member_path_map'],'all five complete old/new mapping authorities')
 need(mapping['member_counts']=={g:n for g,n in GROUPS}and mapping['unchanged_members']==109 and mapping['changed_members']==1 and mapping['whole_derivation']==MATCHING_BINDING_K['derivation'],'exact110 counts and full derivation authority')
 need(mapping['full_SOURCE_admission']is None and mapping['actual_native']is None,'input map remains unqualified')
 members=mapping['members'];need(type(members)is list and len(members)==110,'all110 matching mapping rows')
 mapped={}
 for row in members:
  need(type(row)is dict and set(row)=={'group','name','before','after','byte_equal'},'complete exact matching map row')
  key=(row['group'],row['name']);need(key not in mapped,'one matching before/after row');mapped[key]=row
 after=C['after'];previous=old['after'];local=B['actual_local_members'];groups={g for g,n in GROUPS}
 need(set(after)==set(previous)==set(local)==groups,'all three complete old/new source groups')
 checked=[];changed=[]
 for g,count in GROUPS:
  need(len(source[g])==len(origin[g])==len(after[g])==len(previous[g])==len(local[g])==count,'complete matching/current group population '+g)
  need(set(source[g])==set(origin[g])==set(after[g])==set(previous[g])==set(local[g])==set(old['index'][g])==set(old['origin'][g]),'all original and new member names '+g)
  for name,raw in after[g].items():
   before=previous[g][name];row=mapped[(g,name)];need(type(raw)is bytes and type(before)is bytes,'complete matching and previous member bytes')
   need(row['before']==old['index'][g][name]==old['origin'][g][name]==old['actual_local_members'][g][name],'entire old canonical member authority')
   need(row['after']==source[g][name]==origin[g][name]==local[g][name]and Path(local[g][name]['path']).is_absolute(),'entire new member bound to both indexes and actual local row')
   need(pin(raw)==ident(row['after'])and pin(before)==ident(row['before'])and row['byte_equal']is(raw==before),'whole old/new member bytes and actual equality')
   if raw!=before:changed.append(dict(group=g,name=name,before=pin(before),after=pin(raw)))
   checked.append(dict(group=g,name=name,before=row['before'],after=row['after'],whole_bytes_equal=raw==before))
 need(set(mapped)=={(g,n)for g,count in GROUPS for n in after[g]},'all110 matching map bijection')
 need(changed==[dict(group='client14',name='heptatorch/_tensor.py',before=MATCHING_BINDING_K['tensor_before'],after=MATCHING_BINDING_K['tensor_after'])],'one complete Tensor revision and all109 unchanged bytes')
 need(after['source82']==previous['source82']and after['canonical_client14']==previous['canonical_client14'],'all82 physical HIA/source files and canonical14 are identical')
 lineage=C['matching_inspection_lineage']
 need(lineage['current_endpoint']==ep and lineage['original_endpoint']==R54_ENDPOINT and lineage['unchanged_members']==109 and lineage['changed_members']==changed,'independently reconstructed matching lineage')
 need(lineage['whole_four_step_client_inverse']==MATCHING_BINDING_K['tensor_inverse']and lineage['client_candidate']==MATCHING_BINDING_K['tensor_manifest']and lineage['source110_derivation']==MATCHING_BINDING_K['derivation'],'fixed four-step inverse and complete110 derivation identities')
 for key in('all110_original_members_read','all110_current_members_read','complete_query_endpoint_reexecuted','complete_original_source_endpoint_reexecuted','all_original14_limits_unchanged','original_HIA82_and_canonical14_bytes_unchanged','matching_other13_bytes_unchanged'):
  need(lineage[key]is True,'full matching lineage predicate '+key)
 for key in('inherited_SOURCE_qualification','model_executed','compiler_executed','native_executed'):need(lineage[key]is False,'matching preparation boundary '+key)
 need(lineage['full_SOURCE_admission']is None,'no lineage qualification transfer')
 old_binding=dict(B,current_endpoint=old['endpoint'],source_index_raw=old['index_raw'],origin_index_raw=old['origin_raw'],member_path_map_raw=old['map_raw'],actual_local_members=old['actual_local_members'])
 prior=dict(C,after=previous,current_physical_binding=old_binding)
 return prior,dict(current_endpoint=ep,members=checked,changed_members=changed,unchanged_members=109,matching_inspection_lineage=lineage)

def bind_c8fd_current(C):
 previous,matching=matching_binding_inputs(C)
 original=ORIGINAL_C8FD_INPUT_BINDING(previous)
 need(original['current_endpoint']==R54_ENDPOINT and original['every_current_member_bound_to_two_original_indexes']is True,'whole original canonical binding actually recomputed')
 return dict(schema='r54.matching-inspection.current-physical-input-binding.v2',**matching,
  complete_original_c8fd_input_binding=original,
  complete_prior47_to_current_function_delta=original['complete_prior47_to_current_function_delta'],
  complete_e09_to_current_function_delta=original['complete_e09_to_current_function_delta'],
  every_current_member_bound_to_two_original_indexes=True,all109_original_members_whole_byte_equal=True,
  all82_HIA_source_files_whole_byte_equal=True,complete_original_binding_reexecuted=True,
  legacy_reconstructed_in_current_process=True,prior47_binding_reexecuted_in_current_process=True,
  historical_SOURCE_or_machine_qualification_transferred=False)
