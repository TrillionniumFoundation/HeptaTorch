"""Original complete physical gate with exact query and four root-body consequences."""
import hashlib
from pathlib import Path
RP="tools/current_runtime/source/runtime.hepta"
FINAL_COUNTS=dict(functions=4460,blocks=44257,instructions=211191)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def physical_gate(C,fixed,base):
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
 need({k:C["physical_parsed"][k]for k in FINAL_COUNTS}==FINAL_COUNTS,"complete parsed physical e09 aggregate counts")
 need(summary["global_exports"]==C["getw"]["donor_summary"]["global_exports"]+1,"one additional helper export")
 ssa=C["SG"].verify(M,raw,units,fixed["SSA_CHECK.original.py"],fixed["SSA_PROFILE.json"])
 need(ssa["status"]=="PASS_ORIGINAL_NATIVE_SSA_CAPACITY"and ssa["maximum_highest_slot"]<=2047 and ssa["aggregate_functions"]==4460 and ssa["unit_function_instances"]==4488,"all unchanged original SSA2047 checks")
 unique=C["DU"].scan(M,raw,units);need(unique["status"]=="PASS_COMPLETE_DECLARATION_UNIQUENESS","all full declarations unique")
 cfg=C["CFG"].all_cfg(M,raw,units);need(cfg["status"]=="PASS_ALL_NATIVE_CFG_REACHABILITY"and cfg["aggregate_functions"]==4460 and cfg["unit_function_instances"]==4488,"all physical native CFGs reachable")
 C.update(units=units,summary=summary,unit_comparisons=rows,ssa=ssa,declarations=unique,cfg=cfg,counts=dict(FINAL_COUNTS,external_calls=external,unit_count=64))
 return dict(schema="r47.e09.physical-source-gates.v1",counts=C["counts"],all64_original14=True,original_limits=M.LIMITS,original_native_ssa_limit=2047,all_declared_names_unique=True,all_CFGs_reachable=True,physical_source_not_projected=True,unit_comparisons=rows,summary=summary,compiler_executed=False,native_executed=False,stack_image_and_machine_frame_qualification=None)
