def retry_validate_after(q,files,bundle,cached):
 manifest=parse(files["CONTROL_MANIFEST.json"])
 ci=parse(files["CURRENT_INPUTS.json"]);io=parse(files["IO_BINDINGS.json"]);run=parse(files["RUN_SOURCE_INPUTS.json"]);assets=parse(files["CURRENT_ASSETS.json"]);static=parse(files["CURRENT_STATIC_REQUEST.json"])
 query=parse(bundle["query_contract"].encode());component=parse(bundle["component_contract"].encode());packet=parse(files["PAGE_CURSOR_QUERY_INPUTS.json"]);binding=parse(files["QUERY_ASSET_UNIT_BINDING.json"])
 need(ci["resource"]==io["resource"]==assets["resource"]==manifest["resource"]==query["resource"]==component["source_resource"]==packet["resource"]==q["SOURCE_resource"],"all complete original SOURCE180s/2GiB envelopes")
 need({k:run["stage"][k]for k in q["SOURCE_resource"]}==q["SOURCE_resource"]and {k:q["outer_args"][k]for k in q["outer_resource"]}==q["outer_resource"],"original inner and outer execution budgets")
 need(ci["current_endpoint"]==io["current_endpoint"]==static["current_endpoint"]==query["current_endpoint"]==packet["current_endpoint"]==binding["current_endpoint"]==q["current_endpoint"],"every entire current endpoint consumer agrees")
 need(run["stage"]["unit"]==assets["source_unit"]==query["unit"]==component["source_unit"]==packet["unit"]==binding["unit"]==q["unit"]and run["stage"]["name"]==query["stage_name"]==component["stage_name"]==packet["stage_name"]==q["stage_name"],"all full exact stage/unit identities")
 need(run["actual_output"]==io["actual_output"]==component["source_actual"]==q["actual_output"]and run["proposal_output"]==io["source_output"]==component["source_proposal"]==q["proposal_output"]and io["stage_root"]==component["stage"]==q["stage"],"all fresh independent output namespaces")
 for k,n in(("source","SOURCE_CURRENT.py"),("support","CURRENT_SOURCE_SUPPORT.py"),("core_assets","CURRENT_ASSETS.json"),("static_request","CURRENT_STATIC_REQUEST.json")):need(ci[k]==dict(path=q["stage"]+"/"+n,**pin(files[n])),"whole installed SOURCE interface "+k)
 for k,n in(("core","FULL_SEMANTIC_CORE_CURRENT.py"),("core_task","CORE_GROUP_TASK_CURRENT.py"),("helper","CURRENT_TARGET_INTEGRATION.py")):need(ci["modules"][k]==dict(path=q["stage"]+"/"+n,**pin(files[n])),"whole installed module "+k)
 for k in("query","query_task"):need(ci["modules"][k]==query["modules"][k]and cached[ci["modules"][k]["path"]]==files["PAGE_CURSOR_QUERY_INTEGRATION.py"if k=="query"else"PAGE_CURSOR_QUERY_GROUP_TASK.py"],"complete actual Query module reused")
 need(ci["query_inputs"]==query["query_inputs"]and ci["query_asset_manifest"]==query["query_asset_manifest"]==q["query_binding"],"actual Query input and binding identities")
 need(cached[q["query_binding"]["path"]]==files["QUERY_ASSET_UNIT_BINDING.json"]and cached[ci["query_inputs"]["path"]]==files["PAGE_CURSOR_QUERY_INPUTS.json"],"two complete actual Query metadata copies")
 need(run["io_bindings"]==manifest["explicit_io_settings"]==dict(path=q["stage"]+"/IO_BINDINGS.json",**pin(files["IO_BINDINGS.json"])),"whole installed IO authority")
 need(static["helper"]==ci["modules"]["helper"]and static["physical_gate"]==dict(path=q["stage"]+"/CURRENT_PHYSICAL_GATE.py",**pin(files["CURRENT_PHYSICAL_GATE.py"])),"whole shared and physical gates explicitly bound")
 constants={n:unified_constants(files[n])for n in("RUN_SOURCE_CURRENT.py","AI_SOURCE_IO.py","CURRENT_SOURCE_SUPPORT.py")};outer=constants["RUN_SOURCE_CURRENT.py"]
 need(outer["EP"]==q["current_endpoint"]and outer["COUNTS"]==q["physical_counts"]and outer["SOURCE_CURRENT"]==pin(files["SOURCE_CURRENT.py"])and outer["SUPPORT"]==pin(files["CURRENT_SOURCE_SUPPORT.py"]),"all whole outer control identities")
 need(outer["CONTROL_PINS"]=={k:ident(r)for k,r in ci["modules"].items()}and ci["core_assets"]==dict(path=q["stage"]+"/CURRENT_ASSETS.json",**pin(files["CURRENT_ASSETS.json"])),"all complete outer module/asset identities")
 need(constants["AI_SOURCE_IO.py"]["QUERY_PIN"]==pin(files["PAGE_CURSOR_QUERY_INTEGRATION.py"])and constants["AI_SOURCE_IO.py"]["SSA_PIN"]==ident(q["query_written"]["query-page-cursor-v1/inputs/PAGE_CURSOR_WHOLE_SSA_CONTROL.py"]),"entire Query and SSA adapter bodies")
 need(query["asset_count"]==22 and query["asset_total_bytes"]==705375 and len(query["all26_control_rows"])==26 and query["all26_total_bytes"]==1487648 and len(query["endpoint_read_rows"])==469,"all original Query asset/control/endpoint populations")
 need(component["current_asset_count"]==46 and component["current_asset_bytes"]==106148052 and component["current_collection_roles"]==131 and component["original_base_collection_roles"]==85 and component["owner_function_rows"]==134 and component["owner_helper_rows"]==14,"entire explicit Core/Owner134 collection")
 def collect(v,rows):
  if type(v)is dict:
   if {"path","bytes","sha256"}<=set(v):
    r=row({k:v[k]for k in("path","bytes","sha256")});need(r["path"]not in rows or rows[r["path"]]==r,"one immutable embedded current asset");rows[r["path"]]=r
   for x in v.values():collect(x,rows)
  elif type(v)is list:
   for x in v:collect(x,rows)
 asset_rows={};collect(assets,asset_rows)
 need([asset_rows[k]for k in sorted(asset_rows)]==component["all_current_asset_rows"]and len(asset_rows)==46 and sum(r["bytes"]for r in asset_rows.values())==106148052,"all46 complete Core asset rows")
 need({r["path"]:{k:r[k]for k in("path","bytes","sha256")}for r in component["exact_external_module_rows"]}=={r["path"]:r for r in q["owner_adjoint_outputs"].values()},"two actually materialized modules are exact current Core assets")
 current={r["path"]:r for r in io["current_inputs"]}
 for r in component["all_current_asset_rows"]+query["all26_control_rows"]+query["endpoint_read_rows"]:need(current.get(r["path"])==r,"every Core/Query fixed read remains declared")
 shared=unified_constants(files["CURRENT_TARGET_INTEGRATION.py"])["K"]
 need(pin(encoded(static["matching_revision"]))==shared["matching_revision"]and shared["source_index"]==q["current_endpoint"]["source_index"]and shared["original_index"]==q["current_endpoint"]["original_index"],"entire unified lineage pin consumed by bound original shared gate")
 return dict(all_original_consumer_predicates_reexecuted=True,whole_original_predicate_block={'bytes': 6022, 'sha256': 'd21d8a6073a0f2be5ff8f6878905570148acadde6112b99a9c26f38be0515fc1'},all27_roles=True,Query22_26_469=True,Core46_131_Owner134=True,original180_420_resources=True)
