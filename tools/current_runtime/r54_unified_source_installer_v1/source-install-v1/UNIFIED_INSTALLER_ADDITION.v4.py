
# Exact original filesystem functions and install_main are retained by the builder.
def unified_normalize_inverse(v):
 x=copy.deepcopy(v)
 for side in("before","after"):
  if "whole_utf8"not in x[side]:x[side]["whole_utf8"]=x[side].pop("text")
 return x

def unified_source_inverse(v,before=None,after=None):
 x=unified_normalize_inverse(v);a=x["before"]["whole_utf8"].encode();b=x["after"]["whole_utf8"].encode()
 if before is not None:need(a==before,"entire required original source side")
 if after is not None:need(b==after,"entire required current source side")
 return install_inverse(x,a,b)

def unified_json_inverse(v,before=None,after=None):
 x=unified_normalize_inverse(v);a=x["before"]["whole_utf8"].encode();b=x["after"]["whole_utf8"].encode()
 if before is not None:need(a==before,"whole metadata original endpoint")
 if after is not None:need(b==after,"whole metadata current endpoint")
 need(pin(a)==ident(x["before"])and pin(b)==ident(x["after"]),"complete metadata endpoint hashes")
 first=parse(a);last=parse(b);need(encoded(first)==a and encoded(last)==b,"canonical complete metadata bytes")
 def apply(value,steps,forward):
  value=copy.deepcopy(value)
  for e in steps:
   path=e["path"];old,new=(e.get("before"),e.get("after"))if forward else(e.get("after"),e.get("before"))
   old_exists=e.get("before_exists",True)if forward else e.get("after_exists",True)
   new_exists=e.get("after_exists",True)if forward else e.get("before_exists",True)
   if not path:need(old_exists and new_exists and value==old,"whole root metadata edit");value=copy.deepcopy(new);continue
   parent=value
   for k in path[:-1]:parent=parent[k]
   key=path[-1];exists=(key in parent)if type(parent)is dict else(type(key)is int and 0<=key<len(parent))
   need(exists==old_exists and(not exists or parent[key]==old),"exact metadata path old value")
   if new_exists:parent[key]=copy.deepcopy(new)
   else:del parent[key]
  return value
 need(encoded(apply(first,x["edits"],True))==b and encoded(apply(last,list(reversed(x["edits"])),False))==a,"entire path-based metadata forward and reverse")
 return dict(before=pin(a),after=pin(b),steps=len(x["edits"]),whole_forward_inverse=True)

def unified_function(raw,name,last=False):
 source=raw.decode();nodes=[n for n in ast.parse(source).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))and n.name==name]
 need(nodes and(last or len(nodes)==1),"complete uniquely selected source function "+name)
 n=nodes[-1]if last else nodes[0];lines=source.splitlines(keepends=True)
 return "".join(lines[n.lineno-1:n.end_lineno]).encode()

def unified_producer_inverses(bundle,files,cached,q):
 p={n:parse(s.encode())for n,s in bundle["producer_proofs"].items()};checks=[]
 need(set(p)=={"Core","Task","Manifest","Physical","Shared","QueryIntegration","QueryTask","QueryModel"},"all eight complete producer inverse authorities")
 for name,target,steps in(("Core","FULL_SEMANTIC_CORE_CURRENT.py",6),("Task","CORE_GROUP_TASK_CURRENT.py",4)):
  c,_=unified_source_inverse(p[name],after=files[target]);need(c["steps"]==steps,"all original producer edits");checks.append(dict(name=name,**c))
 c=unified_json_inverse(p["Manifest"],after=files["CURRENT_ASSETS.json"]);need(c["steps"]==3,"all three exact Owner134/Adjoint asset edits");checks.append(dict(name="Manifest",**c))
 for name,target,append_key in(("Physical","CURRENT_PHYSICAL_GATE.py","whole_prefix_append"),("Shared","CURRENT_TARGET_INTEGRATION.py","whole_append")):
  v=p[name];x=unified_normalize_inverse(v);a=x["before"]["whole_utf8"].encode();b=x["after"]["whole_utf8"].encode()
  e=dict(v[append_key],input=pin(a),output=pin(b));c,_=unified_source_inverse(dict(x,edits=[e]),after=files[target])
  need(e["before"]==""and e["offset"]==len(a)and b.startswith(a),"entire original control remains a byte-equal prefix")
  checks.append(dict(name=name+"/complete-prefix",**c))
  functions=[("physical_gate","current_gate_function_before","current_gate_function_after","current_gate_function_edits",8)]if name=="Physical"else[
   ("verify_semantic_construction","semantic_function_before","semantic_function_after","semantic_function_edits",7),
   ("finalize_static_endpoint","finalizer_before","finalizer_after","finalizer_edit",1)]
  for function,bk,ak,ek,count in functions:
   edits=v[ek]if type(v[ek])is list else[v[ek]];fv=dict(before=v[bk],after=v[ak],edits=edits);c,_=unified_source_inverse(fv)
   first=unified_normalize_inverse(fv)["before"]["whole_utf8"].encode();last=unified_normalize_inverse(fv)["after"]["whole_utf8"].encode()
   need(unified_function(a,function,last=True).rstrip(b"\n")==first.rstrip(b"\n")and unified_function(b,function,last=True).rstrip(b"\n")==last.rstrip(b"\n")and c["steps"]==count,"complete original/current function and every producer edit")
   checks.append(dict(name=name+"/"+function,**c))
 query_rel={"QueryIntegration":"query-page-cursor-v1/PAGE_CURSOR_QUERY_INTEGRATION.py","QueryTask":"query-page-cursor-v1/PAGE_CURSOR_QUERY_GROUP_TASK.py","QueryModel":"query-page-cursor-v1/inputs/PAGE_CURSOR_WHOLE_SSA_CONTROL.py"}
 for name,rel in query_rel.items():
  target=cached[q["query_root"]+"/"+rel];c,states=unified_source_inverse(p[name],after=target)
  need(c["steps"]=={"QueryIntegration":36,"QueryTask":18,"QueryModel":3}[name],"all original cumulative Query producer edits")
  if name!="QueryModel":
   n="PAGE_CURSOR_QUERY_INTEGRATION.py"if name=="QueryIntegration"else"PAGE_CURSOR_QUERY_GROUP_TASK.py"
   need(files[n]==target and cached[q["original_stage"][n]["path"]]in states,"actual original stage is a complete cumulative Query state")
  checks.append(dict(name=name,**c))
 return checks

def unified_stable_actual(v,unique_count,ordered_count,runtime_count,extra_rows=()):
 rows=v["whole_input_rows"];ordered=v.get("ordered_whole_reads",v.get("ordered_whole_input_reads"))
 need(len(rows)==unique_count and len({r["path"]for r in rows})==unique_count and len(ordered)==v["whole_reads"]==ordered_count and len(v["runtime_input_readback"])==runtime_count,"every actual full unique/ordered/runtime population")
 expected={r["path"]:row(r)for r in rows};versions={};observed=[]
 for rec in v["runtime_input_readback"]:
  e=row(rec["input"]);version=rec["version"]
  need(expected.get(e["path"])==e and rec["result"]==ident(e),"each actual full read identity belongs to complete unique inputs")
  need(set(version)=={"st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"}and all(type(x)is int for x in version.values())and version["st_size"]==e["bytes"],"all original exact POSIX integer fields")
  need(e["path"]not in versions or versions[e["path"]]==version,"all complete actual before/after versions equal")
  versions[e["path"]]=version;observed.append(dict(input=e,result=ident(e)))
 def normalized(x):return dict(input=x["input"],result=x["result"])if"input"in x else dict(input=x,result=ident(x))
 sequence=[normalized(x)for x in ordered]+[dict(input=r,result=ident(r))for r in extra_rows]+[dict(input=expected[p],result=ident(expected[p]))for p in sorted(expected)]
 need(observed==sequence and set(versions)==set(expected),"all complete actual ordered reads and final sorted rereads")
 return dict(unique_inputs=unique_count,ordered_reads=ordered_count,runtime_reads=runtime_count,all_original_integer_versions_preserved=True,all_ordered_read_identities_equal=True)

def unified_validate_actual(q,files,cached):
 def doc(k):return parse(cached[q["actual_reports"][k]["path"]])
 sr,sh,cr,ch,qr,ow,previous=(doc(k)for k in("source110_report","source110_handoff","client_report","client_handoff","query_report","owner_adjoint_report","previous_install_report"))
 need(sr["status"]=="PASS_COMPLETE110_PREPARED_INPUT_BYTES_ONLY"and sr["source_members"]==110 and sr["unchanged_members"]==109 and sr["all_outputs_whole_readback"]is True,"actual complete unified110 materialization")
 need(sr["output_rows"]==q["source110_outputs"]and len(sr["output_rows"])==120 and sr["source_index"]==q["current_endpoint"]["source_index"],"all120 whole current source payload rows")
 need(sh["report"]==q["actual_reports"]["source110_report"]and sh["source_index"]==sr["source_index"]and sh["status"]==sr["status"]and sh["ready_for_SOURCE_execution"]is False,"actual unqualified source110 handoff")
 need(sr["models_executed"]is False and sr["source_compiler_linker_native_executed"]is False and sr["full_SOURCE_admission"]is None,"current source bytes are not a SOURCE qualification")
 source_review=unified_stable_actual(sr,115,230,345)
 need(cr["status"]=="PASS_COMPLETE_CLIENT_INPUT_DERIVATION_ONLY"and cr["all_complete_inverse_checks_before_creation"]is True and cr["all_outputs_whole_readback"]is True,"actual complete current Client materialization")
 need(cr["output_rows"]==q["client_outputs"]and len(cr["output_rows"])==17 and sorted(cr["output_rows"])==cr["complete_output_names"],"all17 complete actual Client payloads")
 need(ch["report"]==q["actual_reports"]["client_report"]and ch["status"]==cr["status"]and ch["prepared_handoff"]==q["client_outputs"]["CLIENT_INPUT_HANDOFF.prepared.json"]and ch["derivation"]==q["client_outputs"]["CLIENT_INPUT_DERIVATION.json"],"whole actual Client handoff and derivation")
 for key in("SOURCE_executed","model_executed","native_executed","ready_for_SOURCE_execution"):need(cr[key]is False,"Client actual preparation boundary")
 for key in("full_SOURCE_admission","cold_qualification","original32_qualification","full3043_qualification"):need(cr[key]is None and ch[key]is None,"no transferred Client qualification")
 client_review=unified_stable_actual(cr,505,1528,2038,q["client_extra_runtime_reads"])
 need(qr["status"]=="PASS_COMPLETE_CURRENT_QUERY_SOURCE_CONTROL_MATERIALIZATION_ONLY"and qr["written_files"]==q["query_written"]and len(qr["written_files"])==27,"actual complete Query27 payloads")
 need(qr["asset_binding"]==q["query_binding"]and len(qr["all27_complete_readbacks"])==27 and all(r["entire_bytes_read"]is True and q["query_written"][r["name"]]==r["row"]for r in qr["all27_complete_readbacks"]),"all27 complete actual Query readbacks")
 need(len(qr["AST"])==8 and len(qr["inputs"])==31 and qr["resource"]==dict(cpu_seconds=15,timeout_seconds=30,memory_max_bytes=536870912),"all original Query installation inputs/AST/resources")
 need(all(qr[k]is False for k in("SOURCE_executed","model_executed","native_executed"))and qr["full_SOURCE_admission"]is None,"no inherited Query qualification")
 need(ow["status"]=="PASS_TWO_COMPLETE_OWNER_ADJOINT_MODULES_MATERIALIZED_ONLY"and ow["written_files"]==q["owner_adjoint_outputs"]and ow["file_count"]==2 and ow["complete_bytes"]==53594,"actual complete two fixed Owner/Adjoint source modules")
 need(ow["closed_names"]==sorted(q["owner_adjoint_outputs"])and len(ow["all2_complete_readbacks"])==2 and all(r["entire_bytes_read"]is True and q["owner_adjoint_outputs"][r["name"]]==r["row"]for r in ow["all2_complete_readbacks"]),"all two module whole readbacks and closed inventory")
 for k in("all2_AST_compiled_without_execution","all_complete_source_utf8_bytes_preserved","all_validation_before_creation","atomic_directory_publish"):need(ow[k]is True,"complete actual module installation "+k)
 need(all(ow[k]is False for k in("SOURCE_executed","model_executed","native_executed"))and ow["full_SOURCE_admission"]is None,"module preparation is not SOURCE/model execution")
 need(cr["materialization_resource"]==sr["materialization_resource"]==ow["materialization_resource"]==q["resource"],"original15/30/35/256MiB installation budgets")
 need(previous["status"]=="PASS_COMPLETE_SOURCE_CONTROLS_MATERIALIZED_ONLY"and previous["output_rows"]==q["original_stage"]and len(previous["output_rows"])==27 and previous["stage_atomic_publish_completed"]is True and previous["all_outputs_whole_readback"]is True,"whole actual prior27 installation authority")
 need(previous["current_SOURCE_input_count"]==347 and previous["current_SOURCE_input_bytes"]==157860302 and previous["SOURCE_resource"]==q["SOURCE_resource"]and previous["outer_resource"]==q["outer_resource"]and previous["materialization_resource"]==q["resource"],"prior original budgets and complete population retained as historical evidence")
 previous_review=unified_stable_actual(previous,605,613,1218)
 need(all(previous[k]is None for k in("full_SOURCE_admission","cold_qualification","original32_qualification","full3043_qualification"))and all(previous[k]is False for k in("SOURCE_executed","model_executed","native_executed")),"original installation is not current SOURCE acceptance")
 return dict(reports=q["actual_reports"],source110_actual=source_review,Client_actual=client_review,Query_complete_payloads=27,Owner_Adjoint_complete_modules=2,prior_install_actual=previous_review,
  all_complete_actual_report_bytes_pinned=True,all_historical_failure_fields_preserved_in_whole_prior_report=True,historical_failure_controllers_reexecuted=False,qualification_transferred=False)

def unified_validate_preloads(q,cached):
 need(len(q["actual_preloads"])==len(q["bundle_parts"])==5,"all five actual transport closures");checked=[]
 for i,entry in enumerate(q["actual_preloads"]):
  need(set(entry)=={"request","report","part"}and entry["part"]==q["bundle_parts"][i],"exact actual preload role")
  raw=cached[entry["request"]["path"]];x=parse(raw);v=parse(cached[entry["report"]["path"]]);part=entry["part"]
  need(x["schema"]=="r54.unified.complete-source27.one-part-preload.v1"and x["part_index"]==i and x["part_count"]==5 and x["create_only"]is True and x["expected_version"]=="absent"and x["no_overwrite_or_delete"]is True,"complete exact original create-only request")
  need(x["bundle"]==q["complete_bundle"]and x["files"]==[dict(name=Path(part["path"]).name,row=part,utf8=cached[part["path"]].decode())],"whole actual preload payload and full bundle identity")
  need(x["directory"]==str(Path(part["path"]).parent)and x["parent"]==q["parent"]and x["materialization_resource"]==q["resource"],"fixed actual preload namespace/resource")
  need(v["status"]=="PASS_ONE_EXACT_SOURCE_BUNDLE_PART_ONLY"and v["file_count"]==1 and v["complete_bytes"]==part["bytes"]and v["written_files"]=={Path(part["path"]).name:part},"one complete actually published part")
  need(v["request"]==entry["request"]and v["directory"]==x["directory"]and v["closed_names"]==x["closed_names"]==[Path(part["path"]).name],"all actual transport request/report/member links")
  need(v["all1_complete_readbacks"]==[dict(name=Path(part["path"]).name,row=part,entire_bytes_read=True)]and v["part_index"]==i and v["part_count"]==5 and v["complete_bundle"]==q["complete_bundle"],"entire actual postpublication readback and ordered aggregate binding")
  for k in("atomic_directory_publish","all_validation_before_creation","all_complete_part_utf8_bytes_preserved"):need(v[k]is True,"complete actual preload invariant")
  need(v["entire_bundle_decoded"]is False and v["materialization_resource"]==q["resource"]and all(v[k]is False for k in("SOURCE_executed","model_executed","native_executed"))and v["full_SOURCE_admission"]is None,"transport remains exactly part-only and unqualified")
  checked.append(entry)
 return checked

def unified_validate_aliases(q,files,cached):
 io=parse(files["IO_BINDINGS.json"]);a=parse(cached[q["aliases"]["path"]]);d=parse(cached[q["directories"]["path"]])
 need(io["read_aliases"]==q["aliases"]and io["directory_aliases"]==q["directories"]and a["schema"]==io["read_alias_schema"]and d["schema"]==io["directory_alias_schema"],"whole unchanged original alias and directory authorities")
 need(len(a["aliases"])==io["input_count"]==1046 and io["input_bytes"]==249582537 and d["complete_file_aliases"]==q["aliases"]and len(d["directories"])==io["directory_count"]==169,"all original fixed alias and directory populations")
 mapping={};physical={}
 for x in a["aliases"]:
  need(set(x)=={"logical","actual","complete_bytes_equal","evidence"}and x["complete_bytes_equal"]is True,"complete original alias record")
  l,r=row(x["logical"]),row(x["actual"]);need(ident(l)==ident(r)and r["path"]==io["input_root"]+"/logical"+l["path"],"whole exact one-to-one physical alias")
  need(l["path"]not in mapping and r["path"]not in physical,"unique complete original alias keys");mapping[l["path"]]=x;physical[r["path"]]=r
 need(sum(r["bytes"]for r in physical.values())==249582537,"all original alias bytes")
 current=[]
 for e in io["current_inputs"]:
  row(e)
  if e["path"]in mapping:
   x=mapping[e["path"]];need(x["logical"]==e,"logical current input exact original authority");r=x["actual"]
  else:r=e
  need(not r["path"].startswith("/home/qian-qi/"),"every legacy logical input has a recorded exact actual alias");current.append(r)
 need(pin(encoded(current))==q["current_input_actual_identity"]and len(current)==io["current_input_count"]==1191 and sum(r["bytes"]for r in current)==io["current_input_bytes"]==365517152,"all1191 logical/physical input identities and whole byte totals")
 need(pin(encoded(sorted(physical.values(),key=lambda r:r["path"])))==q["original_alias_actual_identity"],"all1046 original physical input rows remain in complete read closure")
 fixed={r["path"]:r for r in q["fixed_inputs"]}
 for r in current+list(physical.values()):need(fixed.get(r["path"])==r,"all full current and original input roles are actually read")
 need(len(d["closed_scopes"])==10 and {r["name"]:r["expected_count"]for r in d["closed_scopes"]}==io["closed_scope_counts"],"all ten whole original directory scopes")
 for scope in d["closed_scopes"]:
  names=scope["expected_relative_files"];need(names==scope["actual_relative_files"]==sorted(set(names))and len(names)==scope["expected_count"]and scope["all_real_rglob_files_checked"]is True,"full unchanged original closed inventory")
  need(q["closed_directories"].get(scope["actual"])==names,"all original whole directories checked by unchanged closed_tree")
 return dict(original_alias_count=1046,original_alias_bytes=249582537,current_input_count=1191,current_input_bytes=365517152,whole_original_directories=169,closed_original_scopes=10,complete_actual_input_alias_rows=current)

def unified_constants(raw):
 result={}
 for n in ast.parse(raw).body:
  if isinstance(n,(ast.Assign,ast.AnnAssign)):
   targets=n.targets if isinstance(n,ast.Assign)else[n.target]
   for target in targets:
    if isinstance(target,ast.Name):
     try:
      value=n.value
      if isinstance(value,ast.Call)and isinstance(value.func,ast.Attribute)and isinstance(value.func.value,ast.Name)and value.func.value.id=="json"and value.func.attr=="loads"and len(value.args)==1 and not value.keywords:
       text=ast.literal_eval(value.args[0]);need(type(text)is str,"literal JSON constant");result[target.id]=parse(text.encode())
      elif isinstance(value,ast.Call)and isinstance(value.func,ast.Name)and value.func.id=="dict"and not value.args and all(k.arg is not None for k in value.keywords):result[target.id]={k.arg:ast.literal_eval(k.value)for k in value.keywords}
      else:result[target.id]=ast.literal_eval(value)
     except(ValueError,TypeError):pass
 return result

def unified_validate_stage(q,files,bundle,cached):
 original={n:cached[r["path"]]for n,r in q["original_stage"].items()};old_manifest=parse(original["CONTROL_MANIFEST.json"]);manifest=parse(files["CONTROL_MANIFEST.json"])
 need(set(files)==set(original)==set(manifest["files"])|{"CONTROL_MANIFEST.json"}==set(old_manifest["files"])|{"CONTROL_MANIFEST.json"}and len(files)==27,"all27 original and current complete stage roles")
 need(all(pin(original[n])==p for n,p in old_manifest["files"].items())and all(pin(files[n])==p for n,p in manifest["files"].items()),"whole original and current manifest payloads")
 changed={n for n in files if files[n]!=original[n]};need(changed==set(bundle["proofs"])and len(changed)==18,"all18 complete declared stage changes")
 checks=[]
 for n,text in sorted(bundle["proofs"].items()):
  v=parse(text.encode())
  if n.endswith(".json"):c=unified_json_inverse(v,original[n],files[n])
  else:c,_=unified_source_inverse(v,original[n],files[n])
  checks.append(dict(name=n,**c))
 need(all(files[n]==original[n]for n in files if n not in changed),"all nine unchanged original controls remain byte exact")
 producer_checks=unified_producer_inverses(bundle,files,cached,q);syntax=[]
 for n,b in sorted(files.items()):
  if n.endswith(".py"):ast.parse(b);compile(b,n,"exec");syntax.append(n)
 need(len(syntax)==16,"all16 full Python AST and compile checks")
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
 return dict(direct=checks,producer=producer_checks,AST=syntax,all_current_consumers_exact=True)

def install_expand(packet,read_row):
 import base64,zlib
 need(type(packet)is dict and set(packet)=={"request"},"complete unified installation packet")
 q=packet["request"];need(pin(encoded(q))==INSTALL_SPEC_PIN and q["ready"]is True and q["schema"]=="r54.unified.complete-source27.install-request.v1","entire ready frozen unified installation authority")
 need(q["resource"]==dict(cpu_seconds=15,alarm_seconds=30,timeout_seconds=35,memory_max_bytes=268435456)and q["SOURCE_resource"]==dict(timeout_seconds=180,memory_max_bytes=2147483648)and q["outer_resource"]==dict(timeout_seconds=420,memory_max_bytes=2147483648,nice=19),"all original installation and complete SOURCE budgets")
 parts=q["bundle_parts"];need(len(parts)==5 and len({r["path"]for r in parts})==5 and all(r in q["fixed_inputs"]for r in parts),"all five distinct fixed whole transport inputs");values=[]
 for r in parts:
  row(r);b=read_row(r);need(type(b)is bytes and pin(b)==ident(r),"whole exact part");values.append(b)
 joined=b"".join(values);need(pin(joined)==q["complete_bundle"]["base64"]and parts==q["complete_bundle"]["parts"],"whole ordered aggregate identity")
 packed=base64.b64decode(joined,validate=True);need(pin(packed)==q["complete_bundle"]["compressed"],"entire compressed SOURCE bundle")
 d=zlib.decompressobj();raw=d.decompress(packed,q["complete_bundle"]["decoded"]["bytes"]+1)
 need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==q["complete_bundle"]["decoded"],"whole bounded single-stream SOURCE bundle")
 bundle=parse(raw);need(set(bundle)=={"stage","proofs","producer_proofs","query_contract","component_contract","stage_declaration"},"all complete source, inverse, contract and declaration roles")
 files={relative(n):s.encode()for n,s in bundle["stage"].items()}
 need(len(files)==27 and set(files)==set(q["output_pins"])and all(pin(b)==q["output_pins"][n]for n,b in files.items()),"all27 frozen complete SOURCE payloads")
 for key in("proofs","producer_proofs"):need(set(bundle[key])==set(q[key+"_pins"])and all(pin(s.encode())==q[key+"_pins"][n]for n,s in bundle[key].items()),"entire exact inverse population "+key)
 for key in("query_contract","component_contract","stage_declaration"):need(pin(bundle[key].encode())==q[key],"whole frozen "+key)
 return q,files,bundle

def derive_install(read_row,packet):
 q,files,bundle=install_expand(packet,read_row);fixed=q["fixed_inputs"]
 need(len(fixed)==q["fixed_input_count"]and [r["path"]for r in fixed]==sorted({r["path"]for r in fixed})and sum(r["bytes"]for r in fixed)==q["fixed_input_bytes"],"finite complete sorted physical input closure")
 keep=set(q["cache_paths"]);need(keep.issubset({r["path"]for r in fixed}),"bounded metadata cache is a fixed-input subset");cached={};reads=[]
 for r in fixed:
  row(r);b=read_row(r);need(type(b)is bytes and pin(b)==ident(r),"every complete physical installation input")
  if r["path"]in keep:cached[r["path"]]=b
  reads.append(r)
 aliases=unified_validate_aliases(q,files,cached);actual=unified_validate_actual(q,files,cached);preloads=unified_validate_preloads(q,cached);stage=unified_validate_stage(q,files,bundle,cached)
 need(pin(encoded(q["outer_args"]))==ident(q["outer_launch"])and q["outer_args"]["args"]==["-I","-S","-B",q["stage"]+"/RUN_SOURCE_CURRENT.py"]and q["outer_args"]["cwd"]==q["stage"]and q["outer_args"]["host"]=="ai395"and q["outer_args"]["executable"]=="/usr/bin/python3","whole exact original-resource outer execution projection")
 proof=dict(schema="r54.unified.complete-source27.install-proof.v1",status="PASS_COMPLETE_SOURCE_CONTROLS_MATERIALIZED_ONLY",complete_files=27,original_execution_roles=23,additional_shared_roles=3,
  whole_inverse_checks=stage["direct"],complete_producer_inverse_checks=stage["producer"],AST=stage["AST"],all_current_consumers_exact=stage["all_current_consumers_exact"],
  predecessor_actuals=actual,actual_preloads=preloads,complete_original_and_current_alias_closure=aliases,whole_input_rows=reads,predecode_bundle_input_rows=q["bundle_parts"],
  ordered_whole_input_reads=q["bundle_parts"]+reads,whole_reads=len(reads)+5,SOURCE_resource=q["SOURCE_resource"],outer_resource=q["outer_resource"],materialization_resource=q["resource"],
  current_endpoint=q["current_endpoint"],current_SOURCE_input_count=1191,current_SOURCE_input_bytes=365517152,full_SOURCE_admission=None,cold_qualification=None,original32_qualification=None,full3043_qualification=None,
  SOURCE_executed=False,model_executed=False,native_executed=False)
 return files,proof
