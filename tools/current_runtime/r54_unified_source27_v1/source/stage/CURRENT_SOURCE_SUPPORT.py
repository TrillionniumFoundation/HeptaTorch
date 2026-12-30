"""Exact current SOURCE input binding, legacy reference and final read coverage.
All content I/O uses the original SOURCE reader and create-only writer supplied by the caller.
"""
import ast,concurrent.futures,copy,hashlib,json,sys,types,zlib
from pathlib import Path
GROUPS=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
RESOURCE=dict(timeout_seconds=180,memory_max_bytes=2147483648)
UNIT="heptatorch-r47-c188-r54-unified-matching-copy-phase64-source-v1-followupv2.service"
LEGACY_MANIFEST=dict(bytes=72960,sha256="9bae92a11bb0825d7986194c1d8e50d3e41c429d15e007eb621d06a4a98b8317")
CORE_MANIFEST={"bytes":19203,"sha256":"7c787a38e0f5e18e1bdc37869e76e20d220e8b996579bde7408384f13b88014c"}
QUERY_ASSET_REPORT={"bytes":18257,"sha256":"d6793c3bd27b35d998cd2c3a9cafcb5acde2e8f5f8c8e72f2c0a6e9bccd6a450"}
def need(value,message):
 if not value:raise AssertionError(message)
def pin(raw):
 need(type(raw)is bytes,"entire immutable bytes");return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def ident(row):return {k:row[k]for k in("bytes","sha256")}
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pairs(rows):
 result={}
 for k,v in rows:need(k not in result,"unique JSON key");result[k]=v
 return result
def parse(raw):return json.loads(raw,object_pairs_hook=pairs)
def full_row(row):
 need(type(row)is dict and type(row.get("path"))is str and Path(row["path"]).is_absolute()
      and type(row.get("bytes"))is int and row["bytes"]>=0 and type(row.get("sha256"))is str and len(row["sha256"])==64,"complete absolute input identity")
 return dict(path=row["path"],**ident(row))
def row_union(*groups):
 result={}
 for group in groups:
  for row in group:
   value=full_row(row);need(value["path"]not in result or result[value["path"]]==value,"one full identity per actual path")
   result[value["path"]]=value
 return [result[k]for k in sorted(result)]
def embedded_rows(value):
 rows=[]
 def walk(v):
  if type(v)is dict:
   if {"path","bytes","sha256"}<=set(v):rows.append(full_row(v))
   for x in v.values():walk(x)
  elif type(v)is list:
   for x in v:walk(x)
 walk(value);return row_union(rows)
def module(name,raw,row):
 ast.parse(raw);m=types.ModuleType(name);m.__file__=row["path"];sys.modules[name]=m
 exec(compile(raw,m.__file__,"exec"),m.__dict__);return m
def load_inputs(q,qrow,source_path,source_raw,read):
 need(q["schema"]=="r54.c8fd.source-inputs.v1"
      and set(q)=={"schema","legacy_controls","legacy_control_manifest","source","support","static_request","modules",
                   "core_assets","query_inputs","query_asset_manifest","current_endpoint","resource"},"exact complete current SOURCE input fields")
 need(q["resource"]==RESOURCE and set(q["modules"])=={"helper","core","core_task","query","query_task"},"unchanged total resource and complete current module roles")
 need(full_row(q["source"])==dict(path=str(source_path),**pin(source_raw)),"complete current executing SOURCE")
 legacy=Path(q["legacy_controls"]);need(legacy.is_absolute(),"absolute original control directory")
 loaded={}
 def take(row):
  row=full_row(row);raw=read(row["path"],row);need(pin(raw)==ident(row),"whole current input")
  need(row["path"]not in loaded or loaded[row["path"]]==row,"unchanged one current input")
  loaded[row["path"]]=row;return raw
 manifest_raw=take(q["legacy_control_manifest"]);manifest=parse(manifest_raw)
 need(ident(q["legacy_control_manifest"])==LEGACY_MANIFEST
      and q["legacy_control_manifest"]["path"]==str(legacy/"CONTROL_MANIFEST.json")
      and len(manifest["files"])==445,"unchanged full legacy445 plus original manifest")
 original_source=full_row(dict(path=str(legacy/"SOURCE.py"),**manifest["files"]["SOURCE.py"]))
 original_raw=take(original_source)
 original_defs={n.name:ast.dump(n,include_attributes=False)for n in ast.parse(original_raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 current_defs={n.name:ast.dump(n,include_attributes=False)for n in ast.parse(source_raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 need(all(n=="main"or current_defs.get(n)==v for n,v in original_defs.items()),"every original reader writer scheduler tail and other helper retained")
 need({"read","put","final_readback","final_readback_plan","OrderedInitialReads"}<=set(original_defs),"all original complete I/O definitions")
 raw_modules={name:take(row)for name,row in q["modules"].items()}
 modules={name:module("_current_source_"+name,raw_modules[name],q["modules"][name])for name in q["modules"]}
 for name in("source_index","original_index","member_path_map","current_parent_index","current_composition"):
  take(modules["query"].K[name])
 take(q["support"]);take(q["source"])
 static_raw=take(q["static_request"]);static=parse(static_raw)
 need(static["schema"]=="r54.c8fd.current-static-request.v1"and static["helper"]==q["modules"]["helper"]
      and static["current_endpoint"]==q["current_endpoint"],"same complete current shared static request and canonical endpoint")
 core_raw=take(q["core_assets"]);core=parse(core_raw)
 need(ident(q["core_assets"])==CORE_MANIFEST and core["source_unit"]==UNIT and core["resource"]==RESOURCE
      and core["physical_runtime"]=={'bytes': 15711275, 'sha256': '1cf8f396d9e480e1ff2436d54e042daa4ed3f01b18b06ea3abc283431c50a755'}
      and core["preparation_state"]=="PREPARED_INPUTS_ONLY","whole current five-group binding and physical runtime")
 core_rows=embedded_rows(core);need(len(core_rows)==46,"all46 complete current model relation input files")
 packet=parse(take(q["query_inputs"]));assets=parse(take(q["query_asset_manifest"]))
 need(ident(q["query_asset_manifest"])==QUERY_ASSET_REPORT
      and assets["schema"]=="r54.c8fd.complete-query-source-asset-binding.v1"
      and assets["asset_count"]==22 and len(assets["assets"])==22
      and assets["bound_inputs"]==q["query_inputs"],"whole22 source assets and complete actual materialization binding")
 need(packet["schema"]=="r54.c8fd.query-source-inputs.v1"and packet["current_endpoint"]==q["current_endpoint"]==assets["current_endpoint"]
      and packet["page_inputs"]==assets["page_inputs"]and packet["resource"]==assets["original_total_resource"]==RESOURCE
      and packet["unit"]==assets["unit"]==UNIT
      and packet["stage_name"]==assets["stage_name"]=='r54-unified-matching-copy-phase64-source-v1'
      and packet["full_SOURCE_admission"]is None,"same current Query endpoint and unchanged total budget")
 need(assets["original_asset_count"]==17 and assets["original_complete_decoded_bytes"]==290090
      and assets["unchanged_original_assets"]==14 and assets["derived_original_assets"]==3 and assets["added_assets"]==5
      and assets["complete_decoded_bytes"]==705375 and assets["all22_current_final_reads"]is True
      and assets["all_python_ast_parsed"]is True and assets["all_whole_forward_reverse_verified"]is True
      and assets["SOURCE_executed"]is False and assets["model_executed"]is False and assets["native_executed"]is False
      and assets["full_SOURCE_admission"]is None,"entire actual Query22 derivation without SOURCE qualification")
 original_assets=parse(take(assets["original_binding"]))
 need(original_assets["schema"]=="r47.ai-source.query17-explicit-unit-rebinding-actual.v1"
      and original_assets["status"]=="PASS_ALL17_QUERY_ASSETS_REBOUND_AND_SYNTAX_CHECKED"
      and original_assets["asset_count"]==len(original_assets["assets"])==17
      and original_assets["all17_original_final_reads"]is True and original_assets["all17_current_final_reads"]is True
      and original_assets["whole_forward_reverse_verified"]is True,"entire original17 asset and unit-rebinding record retained")
 original_names=set(original_assets["assets"]);current_names=set(assets["assets"])
 derived={"query-page-cursor-v1/PAGE_CURSOR_QUERY_GROUP_TASK.py","query-page-cursor-v1/PAGE_CURSOR_QUERY_INTEGRATION.py",
          "query-page-cursor-v1/inputs/PAGE_CURSOR_WHOLE_SSA_CONTROL.py"}
 added={"query-page-cursor-v1/inputs/"+n for n in("CURRENT_QUERY395_GRAPH.json","CURRENT_QUERY_COMPONENT_RELATION.py",
        "CURRENT_QUERY_SSA_FACTORY.py","ORIGINAL_QUERY14_SPEC.json","ORIGINAL_QUERY_WHOLE_SSA.py")}
 need(original_names<=current_names and current_names-original_names==added
      and {n for n in original_names if ident(original_assets["assets"][n])!=ident(assets["assets"][n])}==derived,
      "all original17 assets retained with exactly three explicit derivations and five new fixed inputs")
 provenance=["query-page-cursor-v1/PAGE_CURSOR_QUERY_GROUP_TASK_ADAPTATION.json",
             "query-page-cursor-v1/PAGE_CURSOR_QUERY_INPUTS.template.json","query-page-cursor-v1/README.md"]
 need(assets["original_provenance_documents_preserved"]==provenance
      and all(ident(original_assets["assets"][n])==ident(assets["assets"][n])for n in provenance),
      "all complete original derivation template and README bytes preserved")
 asset_rows=row_union(assets["assets"].values())
 need(len(asset_rows)==22 and sum(r["bytes"]for r in asset_rows)==705375,"all22 complete Query asset bytes")
 by_path={r["path"]:r for r in asset_rows}
 for row in embedded_rows(packet["page_inputs"]):need(by_path.get(row["path"])==row,"every used Query input is an entire frozen asset")
 need(q["modules"]["query"]==packet["page_inputs"]["integration"]
      and full_row(q["modules"]["query_task"])==by_path[q["modules"]["query_task"]["path"]],"complete current Query callable and child")
 need(set(assets["whole_control_inverses"])=={"WHOLE_INTEGRATION_INVERSE.json","WHOLE_TASK_INVERSE.json","WHOLE_MODEL_INVERSE.json"},
      "all three complete control inverse records")
 query_rows=row_union(asset_rows,[assets["original_binding"]],assets["whole_control_inverses"].values())
 need(len(query_rows)==26 and sum(r["bytes"]for r in query_rows)==1487648,"all22 assets plus full original17 binding and three complete inverses")
 for row in query_rows:take(row)
 return dict(q=q,qrow=full_row(qrow),legacy=legacy,legacy_manifest=manifest,original_source=original_source,
  static=static,modules=modules,raw_modules=raw_modules,core=core,core_rows=core_rows,
  query=packet,query_rows=query_rows,loaded_rows=[loaded[p]for p in sorted(loaded)])
def bind_legacy(current,C,JI,RC,context,joint,root_joint,fixed,query_fixed,root_fixed,physical_parent,blobs,
                base,base_index,physical_base,physical_index,package,here,query_root,root_dir,ix,physical_raw,query_raw,root_raw):
 q=current["static"];c=q["construction"];H=current["modules"]["helper"]
 def match(row,path,raw):
  need(full_row(row)==dict(path=str(path),**pin(raw)),"exact original SOURCE and shared-constructor input locator and bytes")
 need(str(base)==c["base_root"]and str(package)==str(Path(c["component"]["COMPOSE.py"]["path"]).parent),"same complete original constructor roots")
 need(set(blobs)==set(c["component"])and len(blobs)==28,"all original component objects")
 for n,b in blobs.items():match(c["component"][n],package/n,b)
 for key,path,raw in(("base_index",base_index,ix),("physical_parent_index",physical_index,physical_raw),
  ("query_program",here/"FP8_QUERY_INTEGRATION.py",current["legacy_programs"]["query"]),
  ("query_inputs",here/"QUERY_FIXED_INPUTS.json",query_raw),
  ("root_program",here/"ROOT_INTEGRATION.py",current["legacy_programs"]["root"]),
  ("root_inputs",here/"ROOT_INPUTS.json",root_raw)):match(c[key],path,raw)
 for key,values,root in(("base_members",context["parent"],base),("physical_parent_members",physical_parent,physical_base)):
  for g,d,count in GROUPS:
   need(set(c[key][g])==set(values[g])and len(values[g])==count,"all original110 constructor objects")
   for n,b in values[g].items():match(c[key][g][n],root/d/n,b)
 for key,values,root,count in(("query_files",query_fixed,query_root,163),("root_files",root_fixed,root_dir,12)):
  need(set(c[key])==set(values)and len(values)==count,"all original query/root constructor objects")
  for n,b in values.items():match(c[key][n],root/n,b)
 need(context["after"]==physical_parent and root_joint["feature"]["M"].LIMITS==context["M"].LIMITS,"fresh original complete constructor results")
 return dict(C=C,JI=JI,RC=RC,context=context,joint=joint,root_joint=root_joint,fixed=fixed,query_fixed=query_fixed,
  root_fixed=root_fixed,physical_parent=physical_parent,
  original_constructor_sources=dict(compose=H.K["compose"],query=H.K["query_program"],root=H.K["root_program"]),
  original_constructor_inputs=dict(base=pin(ix),physical_parent=pin(physical_raw),query_inputs=pin(query_raw),root_inputs=pin(root_raw)))
def legacy_numeric_scope(L,projection):
 C=L["C"];E=L["root_joint"];now=E["parsed"];base=L["context"]["getw"]["donor_parsed"];fp8=L["context"]["physical_parsed"];c6=L["joint"]["parsed"]
 need(base["functions"]==4459 and fp8["functions"]==c6["functions"]==now["functions"]==4460,"all complete original function populations")
 def changed(a,b):
  need(set(a["definitions"])<=set(b["definitions"]),"complete original function-name inclusion")
  return sorted(n for n,v in a["definitions"].items()if v!=b["definitions"][n])
 from_base=changed(base,now);from_fp8=changed(fp8,now);from_c6=changed(c6,now)
 need(len(from_base)==43 and len(from_fp8)==6 and len(from_c6)==4,"all original exact changed-function populations")
 need(len(set(now["definitions"])-set(base["definitions"]))==1 and set(now["definitions"])==set(fp8["definitions"])==set(c6["definitions"]),"original whole function-name relations")
 for prior,names in((base,from_base),(fp8,from_fp8),(c6,from_c6)):
  for n,b in prior["definitions"].items():
   need(prior["signatures"][n]==now["signatures"][n],"all original retained complete ABI")
   if n not in names:need(b==now["definitions"][n]and prior["calls"][n]==now["calls"][n],"all original unchanged full bodies and calls")
 def files(before,after,g):
  need(set(before[g])==set(after[g]),"complete original member sets")
  return sorted(n for n,b in before[g].items()if b!=after[g][n])
 old=L["context"]["parent"];actual=E["after"];parent=E["parent"]
 need(len(files(old,actual,"source82"))==37 and len(files(parent,actual,"source82"))==5,"all original37/five changed source files")
 for g in("client14","canonical_client14"):
  need(files(old,actual,g)==files(parent,actual,g)==files(L["context"]["after"],actual,g)==["heptatorch/_tensor.py"],"exact original two client changes and complete26 unchanged files")
 need(E["composition"]["all110_forward_inverse"]is True and E["composition"]["both_permitted_query_root_orders_equal"]is True
      and E["composition"]["all103_other_files_byte_equal"]is True,"all complete original root orders and inverse predicates")
 need(L["context"]["composition"]["both_complete110_orders_equal"]is True
      and L["context"]["composition"]["both_complete110_inverses_equal_parent"]is True,"both complete original FP8 orders and inverses")
 need(projection["schema"]=="r47.e09.exact-query32-current-semantic-view.v1"
      and projection["physical_runtime"]==pin(actual["source82"][C.RP])
      and projection["semantic_runtime"]==pin(E["feature"]["fp8"]["source82"][C.RP]),"actual complete legacy model view endpoints")
 for key in("all_four_root_bodies_remain_physical","all4427_nonquery_nongetter_complete_bodies_and_calls_identical",
            "all4460_names_and_ABI_retained","original_complete_P8_36_entry_table_unchanged","whole_query_then32_inverse_verified",
            "whole_forward_regenerates_physical","physical110_64_ABI_DAG_SSA_CFG_never_projected"):need(projection[key]is True,"original complete projection predicate "+key)
 need(E["composition"]["counts"]==L["RC"].COUNTS==dict(functions=4460,blocks=44257,instructions=211191,external_calls=25246,unit_count=64),"actual whole old count correction")
 need(E["model_relation"]["combined_owner19_rows_required"]is True and E["model_relation"]["unchanged_helpers4"]is True,"complete legacy19/four source factory relation")
 return dict(changed_old_functions_from_ef9b=43,changed_functions_from_actual_FP8_parent=6,new_functions_from_ef9b=1,
  new_functions_from_actual_FP8_parent=0,other4416_ef9b_functions_unchanged=True,other4454_FP8_parent_functions_unchanged=True,
  all_original_ABI_preserved=True,changed_source_files=37,changed_client_files_from_ef9b=2,
  other26_clients_unchanged_from_actual_FP8_parent=True,other26_client_files_unchanged_from_ef9b=True,
  all110_both_orders_equal=True,all110_both_inverses_equal_parent=True,exact32_original_P8_table_unchanged=True,
  all4427_nonquery_nongetter_model_bodies_and_calls_unchanged=True,complete_query_whole_body_projection_explicit=True,
  changed_functions_from_c6d8=4,other4456_c6d8_functions_unchanged=True,changed_source_files_from_c6d8=5,
  changed_client_files_from_c6d8=2,all103_other_c6d8_files_unchanged=True,exact_e09_physical110=True,
  original_diagnostic_external_calls=25249,recomputed_all64_external_calls=25246,diagnostic_qualification_transferred=False,
  owner_current_function_rows=19,all_four_root_HIA_bodies_retained_in_models=True,root_after_FP8_dependency_retained=True)
def legacy_reference(L,static,artifacts,projection):
 need(set(artifacts)=={"full_source_inverse","root_component","root_inputs","root_composition","root_model_relation",
                     "original_FP8_inverse","original_query_inverse","original_projection"},"all complete original construction artifacts")
 return dict(schema="r47.page-cursor.complete-legacy-e09-construction-reference.v1",
  status="PASS_COMPLETE_LEGACY_E09_CONSTRUCTION_REFERENCE_ONLY",full_SOURCE_admission=None,
  source_index=static["files"]["e09_index"],counts=dict(L["RC"].COUNTS),
  original_numeric_scope_predicates=legacy_numeric_scope(L,projection),
  original_constructor_sources=L["original_constructor_sources"],original_constructor_inputs=L["original_constructor_inputs"],
  current_source_qualification_transferred=False,**artifacts)
def packed_existing(path,read):
 raw=read(path);d=zlib.decompressobj();decoded=d.decompress(raw,134217729)
 need(d.eof and not d.unused_data and not d.unconsumed_tail and len(decoded)<=134217728,"whole original bounded packed artifact")
 return dict(compressed=dict(path=str(path),**pin(raw)),decoded=pin(decoded)),parse(decoded)
def current_input_plan(current,endpoint):
 H=current["modules"]["helper"];static_rows=H.static_input_plan(current["static"],endpoint)
 return row_union(static_rows,current["loaded_rows"],current["core_rows"],current["query_rows"],[current["qrow"],current["original_source"]])
def final_extra_reads(current,endpoint,original_tail,read):
 need(original_tail["status"]=="PASS_ALL587_ORIGINAL_STABLE_READS"and original_tail["logical_reads"]==587
      and original_tail["all_workers_joined"]is True and original_tail["original_reader_unchanged"]is True
      and original_tail["all_original_byte_comparisons_executed"]is True
      and original_tail["original_complete_tail_returned"]is True,"entire actual original tail returned after every model and comparison")
 rows=original_tail["rows"]
 need(len(rows)==587 and [r["index"]for r in rows]==list(range(587))
      and original_tail["total_read_bytes"]==sum(r["result"]["bytes"]for r in rows)==111614950,"all actual original587 rows and current110 byte sum")
 covered={}
 for row in rows:
  value=full_row(dict(path=row["call"]["path"],**row["result"]))
  need(value["path"]not in covered or covered[value["path"]]==value,"same complete repeated original final-read identity")
  covered[value["path"]]=value
 expected=current_input_plan(current,endpoint)
 jobs=[row for row in expected if row["path"]not in covered]
 for row in expected:
  if row["path"]in covered:need(covered[row["path"]]==row,"original final read exactly covers this immutable input")
 pending={};results=[];maximum=0
 def worker(index,row):
  raw=read(row["path"],row);need(pin(raw)==ident(row),"entire additional post-model input reread")
  return dict(index=index,input=row,result=dict(path=row["path"],**pin(raw)))
 with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:
  def submit(i):
   nonlocal maximum
   need(i not in pending,"one additional final read");pending[i]=pool.submit(worker,i,jobs[i]);maximum=max(maximum,len(pending))
   need(maximum<=4,"at most four pending additional full input reads or results")
  for i in range(min(4,len(jobs))):submit(i)
  for i,row in enumerate(jobs):
   result=pending.pop(i).result();need(result["index"]==i and result["input"]==row and result["result"]==row,"complete ordered additional final result")
   results.append(result);covered[row["path"]]=result["result"]
   if i+4<len(jobs):submit(i+4)
  need(len(results)==len(jobs)and not pending,"all additional final reads and workers joined")
 static_rows=current["modules"]["helper"].static_input_plan(current["static"],endpoint)
 need(all(covered[r["path"]]==r for r in expected),"all complete current input roles freshly read after model collection")
 all_rows=row_union(covered.values())
 return dict(schema="r54.c8fd.complete-post-model-current-readback.v1",status="PASS_ORIGINAL587_AND_ALL_ADDED_CURRENT_INPUTS",
  original_logical_reads=587,original_total_bytes=111614950,additional_logical_reads=len(jobs),maximum_pending=maximum,
  all_workers_joined=True,original_reader_unchanged=True,no_input_or_result_cache=True,all_reads_after_models_and_collection=True,
  additional_rows=results,complete_current_inputs=expected,complete_static_final_input_rows=[covered[r["path"]]for r in static_rows],
  all_complete_input_output_rows=all_rows)
def written_member_map(endpoint,after_rows):
 rows=[]
 for g,d,count in GROUPS:
  need(set(after_rows[g])==set(endpoint["index"][g])and len(after_rows[g])==count,"all110 actual SOURCE output members")
  for n,original in endpoint["index"][g].items():
   local=endpoint["actual_local_members"][g][n];written=after_rows[g][n]
   need(ident(original)==ident(local)==ident(written),"entire canonical, materialized and SOURCE-written member bytes")
   rows.append(dict(group=g,name=n,canonical=original,materialized=local,source_written=written))
 return dict(schema="r54.c8fd.current-source-written-member-map.v1",source_index=endpoint["endpoint"]["source_index"],
  original_index=endpoint["endpoint"]["original_index"],member_path_map=endpoint["endpoint"]["member_path_map"],
  members=rows,member_counts={g:c for g,d,c in GROUPS},total_bytes=sum(r["source_written"]["bytes"]for r in rows),only_locator_changes=True)
