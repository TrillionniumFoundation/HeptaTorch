# Appended current147 adapter. The complete original59166-byte helper stays above.
CI147_PREVIOUS_K=copy.deepcopy(K)
K=copy.deepcopy(K)
K.update(source_index=CI147_REVISION["current_endpoint"]["source_index"],
 original_index=CI147_REVISION["current_endpoint"]["original_index"],
 counts=dict(functions=4470,blocks=44441,instructions=210404,external_calls=26562,unit_count=64),
 factory=ident(CI147_REVISION["semantic_bridge"]),semantic=ident(CI147_REVISION["current_semantic"]),
 union=ident(CI147_REVISION["current_union"]))

def ci147_delta_counts(delta):
 need(type(delta)is dict and set(delta)=={"legacy_functions","current_functions","added","removed","changed","unchanged","rows"},"complete original function-delta schema")
 return dict(changed=len(delta["changed"]),added=len(delta["added"]),removed=len(delta["removed"]),unchanged=delta["unchanged"])

def ci147_previous_environment(q,read):
 need(type(q)is dict and q.get("ci_revision")==CI147_REVISION and pin(enc(q["ci_revision"]))==CI147_REVISION_PIN,"entire explicit source147 revision")
 raw=read_pin(read,CI147_REVISION["previous_request"],CI147_OLD_REQUEST);old_q=parse(raw)
 helper=read_pin(read,CI147_REVISION["previous_helper"],CI147_OLD_HELPER)
 need(old_q["helper"]==CI147_REVISION["previous_helper"] and old_q["physical_gate"]==CI147_REVISION["previous_physical_gate"],"entire previous unified request/helper/gate identities")
 expected=copy.deepcopy(old_q)
 expected["helper"]=q["helper"];expected["current_endpoint"]=CI147_REVISION["current_endpoint"]
 expected["physical_gate"]=CI147_REVISION["current_physical_gate"];expected["ci_revision"]=CI147_REVISION
 expected["physical_base"]=CI147_REVISION["current_physical_base"]
 for key in("factory","semantic","union"):
  expected["current_relation"][key]=CI147_REVISION[{"factory":"semantic_bridge","semantic":"current_semantic","union":"current_union"}[key]]
 need(q==expected,"only explicit new helper/source/semantic/gate fields change; all original obligations retained")
 need(pin(enc(old_q["matching_revision"]))==CI147_PREVIOUS_K["matching_revision"]==K["matching_revision"],"entire original unified revision remains unchanged")
 return module("_source147_complete_original_unified_helper",helper,old_q["helper"]["path"]),old_q

def ci147_canonical_metadata(q,read):
 e=q["current_endpoint"];rev=q["ci_revision"]
 raws={key:read_pin(read,e[key])for key in("source_index","original_index","member_path_map")}
 pr=read_pin(read,rev["canonical_profile"]);I,O,mapping=(parse(raws[k])for k in("source_index","original_index","member_path_map"));profile=parse(pr)
 need(e==rev["current_endpoint"] and set(e)=={"source_index","original_index","member_path_map"},"three exact canonical147 endpoint roles")
 need(profile["source_counts"]==dict(functions=4470,blocks=44441,instructions=210404,external_calls=26562,units_planned=64),"all actual source147 counts")
 need(profile["expected_native_sha256"]is None and profile["runtime_qualified"]is False and profile["full_pytorch_rewrite_complete"]is False,"no inherited native or full rewrite qualification")
 need(profile["source_origin_index"]==pin(raws["original_index"]) and profile["original14_limits"]==I["limits"]==O["limits"],"entire original index and fourteen limits")
 need(profile["source_roots"]=={"canonical":"canonical-client14","matching":"client14","source82":"source82"},"three canonical source roots")
 need(set(mapping)=={"schema","original_source_index","canonical_profile","members","full_SOURCE_admission"} and mapping["schema"]=="heptatorch.current110.ci-source110-logical-path-map.v1","exact source110 path-map schema")
 need(mapping["original_source_index"]==pin(raws["original_index"]) and mapping["canonical_profile"]==pin(pr) and mapping["full_SOURCE_admission"]is None,"exact profile/origin map without transferred qualification")
 need(type(mapping["members"])is list and len(mapping["members"])==110,"all110 complete map rows")
 by={}
 for row in mapping["members"]:
  need(type(row)is dict and set(row)=={"group","name","before","after","whole_bytes_equal"},"complete original/current path row")
  key=(row["group"],row["name"]);need(key not in by,"one full source map member");by[key]=row
 expected=copy.deepcopy(O);current={g:{}for g,d,n in GROUPS};members=[];names=set()
 for g,d,n in GROUPS:
  need(len(I[g])==len(O[g])==n and set(I[g])==set(O[g]),"all original/current "+g+" names")
  for name,row in I[g].items():
   need(type(row)is dict and set(row)=={"path","bytes","sha256"} and Path(row["path"]).is_absolute(),"one exact explicit source path")
   body=read_pin(read,row);key=(g,name);relative=d+"/"+name;names.add(relative)
   need(pin(body)==profile["files"][relative]==ident(O[g][name]),"entire canonical source byte identity")
   relation=by[key];need(relation["before"]==O[g][name] and relation["after"]==row and relation["whole_bytes_equal"]is True,"exact path-only source translation")
   current[g][name]=body;members.append(dict(group=g,name=name,original=O[g][name],local=row,whole_bytes_equal=True))
  expected[g]=dict(I[g])
 need(I==expected and set(profile["files"])==names and len(names)==110 and set(by)=={(g,n)for g in current for n in current[g]},"complete110 source/profile/map bijection with other index fields unchanged")
 need(len({r["local"]["path"]for r in members}|{r["path"]for r in e.values()})==113,"all source and endpoint paths distinct")
 need(sum(len(b)for group in current.values()for b in group.values())==rev["complete_current_byte_count"]==32967803,"all110 complete actual bytes")
 return dict(endpoint=e,index=I,origin=O,index_raw=raws["source_index"],origin_raw=raws["original_index"],
  map=mapping,map_raw=raws["member_path_map"],profile=profile,profile_raw=pr,after=current,
  actual_local_members={g:dict(I[g])for g,d,n in GROUPS},complete_member_relations=members)

def load_endpoint(q,read,previous_unified=None):
 Old,old_q=ci147_previous_environment(q,read)
 old=Old.load_endpoint(old_q,read)if previous_unified is None else previous_unified
 need(old["endpoint"]==old_q["current_endpoint"],"separate complete previous unified endpoint")
 endpoint=ci147_canonical_metadata(q,read);rev=q["ci_revision"]
 for g in("client14","canonical_client14"):need(endpoint["after"][g]==old["after"][g],"all28 current client bytes remain original unified bytes")
 need(endpoint["after"]["source82"][BP]==old["after"]["source82"][BP],"complete original source parser unchanged")
 original_plan=Old.static_input_plan(old_q,old);rows={r["path"]:dict(r)for r in original_plan}
 def add(row):
  r=dict(path=row["path"],**ident(row));need(r["path"]not in rows or rows[r["path"]]==r,"one exact source147 input identity");rows[r["path"]]=r
 for key in("previous_request","previous_helper","previous_physical_gate","canonical_profile","semantic_bridge","semantic_relation","current_semantic","current_union","current_physical_gate"):add(rev[key])
 for row in q["current_endpoint"].values():add(row)
 for group in endpoint["actual_local_members"].values():
  for row in group.values():add(row)
 bridge_raw=read_pin(read,rev["semantic_relation"])
 factory_raw=read_pin(read,old_q["current_relation"]["factory"])
 client_z=read_pin(read,old_q["current_relation"]["client_relation"]["compressed"]);decoder=zlib.decompressobj()
 client_raw=decoder.decompress(client_z,CI147_PREVIOUS_K["client_relation"]["bytes"]+1)
 need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and pin(client_raw)==CI147_PREVIOUS_K["client_relation"]==ident(old_q["current_relation"]["client_relation"]["decoded"]),"entire bounded original28 client relation")
 client_current,client_inverse=ci147_client_metadata_relation(client_raw,endpoint["index_raw"],old["index_raw"])
 endpoint.update(original_static_plan=original_plan,matching_inspection_input_rows=[rows[p]for p in sorted(rows)],
  selected_index=old["selected_index"],selected_index_raw=old["selected_index_raw"],selected_index_row=old["selected_index_row"],
  original_current_endpoint=old["original_current_endpoint"],previous_matching_endpoint=old["previous_matching_endpoint"],
  numeric_endpoint=old["numeric_endpoint"],unified_lineage_raws=old["unified_lineage_raws"],unified_semantic_inputs=old["unified_semantic_inputs"],
  ci_previous_unified_endpoint=old,ci_previous_unified_request=old_q,ci_previous_unified_helper=Old,
  ci_previous_factory_raw=factory_raw,ci_semantic_bridge_raw=bridge_raw,
  ci_client_relation_inverse=client_inverse,ci_current_client_relation_raw=client_current)
 endpoint["matching_inspection_lineage"]=dict(schema="heptatorch.current110.source147.complete-source-lineage.v1",
  current_endpoint=endpoint["endpoint"],canonical_profile=pin(endpoint["profile_raw"]),
  previous_unified_endpoint=old["endpoint"],complete_previous_unified_lineage=old["matching_inspection_lineage"],
  entire_previous_static_inputs=original_plan,complete_current110_members=endpoint["complete_member_relations"],
  complete_source147_revision=rev,all28_client_bytes_identical=True,all_original14_limits_unchanged=True,
  complete_client28_selected_index_inverse=client_inverse,
  previous_source_input_relation_reexecuted=True,current_physical_gate_reexecuted=False,
  full_SOURCE_admission=None,historical_qualification_transferred=False,model_executed=False,native_executed=False)
 return endpoint

def ci147_client_metadata_relation(old_raw,index_raw,old_index_raw):
 old=parse(old_raw)
 need(old["selected_current_index"]==pin(old_index_raw),"entire original current28 client relation selected index")
 value=copy.deepcopy(old);value["selected_current_index"]=pin(index_raw);raw=enc(value)
 inverse=copy.deepcopy(value);inverse["selected_current_index"]=old["selected_current_index"]
 need(enc(inverse)==old_raw and {k:v for k,v in value.items()if k!="selected_current_index"}=={k:v for k,v in old.items()if k!="selected_current_index"},"only full selected-index pin changes; all28 client bodies and predicates identical")
 return raw,dict(schema="heptatorch.current110.complete-client28-selected-index-inverse.v1",
  original=pin(old_raw),current=pin(raw),before=old["selected_current_index"],after=value["selected_current_index"],
  all_other_fields_equal=True,complete_forward_inverse=True)

def prepare_physical_binding(q,read,legacy=None):
 Old,old_q=ci147_previous_environment(q,read);old_prepared=Old.prepare_physical_binding(old_q,read,legacy)
 endpoint=load_endpoint(q,read,old_prepared["endpoint"]);current=endpoint["after"];previous=old_prepared["prior47"];L=old_prepared["legacy"];M=L["context"]["M"]
 need(current["source82"][BP]==previous["endpoint"]["after"]["source82"][BP] and M.LIMITS==endpoint["index"]["limits"],"whole original parser and fourteen limits")
 cp=M.parse_source(current["source82"][RP]);pp=previous["parsed"];ap=old_prepared["legacy_parsed"]
 need({k:cp[k]for k in("functions","blocks","instructions")}=={k:K["counts"][k]for k in("functions","blocks","instructions")},"complete current147 physical counts")
 prior_delta=function_delta(pp,cp);e09_delta=function_delta(ap,cp)
 for parsed in(pp,ap):
  need(set(parsed["definitions"])<=set(cp["definitions"]) and all(parsed["signatures"][n]==cp["signatures"][n]for n in parsed["definitions"]),"all historical names ABIs and effects retained")
 need(cp["definitions"][TARGET]==pp["definitions"][TARGET]==previous["fixed"]["query_after"],"entire original Query target body")
 r=q["current_relation"];factory_raw=read_pin(read,r["factory"],K["factory"]);Factory=module("_source147_complete_semantic_factory",factory_raw,r["factory"]["path"])
 need(factory_raw[:CI147_PREVIOUS_K["factory"]["bytes"]]==endpoint["ci_previous_factory_raw"],"complete original54235 semantic factory remains byte-exact prefix")
 semantic=read_pin(read,r["semantic"],K["semantic"]);union_raw=read_pin(read,r["union"],K["union"])
 old_client=old_prepared["expected_client_relation_raw"]
 need(pin(old_client)==CI147_PREVIOUS_K["client_relation"],"whole original current28 client relation")
 client_raw,client_inverse=ci147_client_metadata_relation(old_client,endpoint["index_raw"],old_prepared["endpoint"]["index_raw"])
 old=L["root_joint"]["after"]
 binding=dict(schema="r54.c8fd.current-physical-binding.v1",current_endpoint=endpoint["endpoint"],source_index_raw=endpoint["index_raw"],
  origin_index_raw=endpoint["origin_raw"],member_path_map_raw=endpoint["map_raw"],actual_local_members=endpoint["actual_local_members"],
  legacy_member_pins={g:{n:pin(b)for n,b in old[g].items()}for g,d,c in GROUPS},counts=dict(K["counts"]),
  complete_e09_to_current_function_delta=e09_delta,complete_prior47_to_current_function_delta=prior_delta)
 C=dict(old_prepared["physical_context"]);C.update(after=current,physical_parsed=cp,current_physical_binding=binding,
  ci_previous_unified_context=old_prepared["physical_context"],
  ci_semantic_bridge_raw=endpoint["ci_semantic_bridge_raw"])
 C["ci_source_endpoint"]=dict(profile_raw=endpoint["profile_raw"],source_index_raw=endpoint["index_raw"],origin_index_raw=endpoint["origin_raw"],
  member_path_map_raw=endpoint["map_raw"],endpoint=endpoint["endpoint"],actual_local_members=endpoint["actual_local_members"])
 PG=module("_source147_complete_physical_relation",read_pin(read,q["physical_gate"]),q["physical_gate"]["path"])
 prior_context=PG.ci_previous_unified_context(C);members=PG.ci_canonical_source_endpoint(C);delta=PG.ci_complete_physical_delta(C,prior_context)
 need(delta["complete_prior47_to_current_function_delta"]==prior_delta and delta["complete_e09_to_current_function_delta"]==e09_delta,"full current deltas agree across independent physical relations")
 endpoint["prior_endpoint"]={k:previous["endpoint"][k]for k in("endpoint","index","origin","index_raw","origin_raw","map","map_raw","actual_local_members")}
 endpoint["ci_client_relation_inverse"]=client_inverse
 need(endpoint["matching_inspection_lineage"]["complete_client28_selected_index_inverse"]==client_inverse,"pure endpoint and physical preparation use the same exact client28 index relation")
 fixed=dict(previous["fixed"]);fixed["semantic_reference"]=semantic;fixed["union_spec"]=union_raw
 return dict(q=q,legacy=L,endpoint=endpoint,fixed=fixed,parsed=cp,legacy_parsed=ap,physical_context=C,physical_binding=binding,
  prior47=previous,Prior=old_prepared["Prior"],previous_matching=old_prepared,Factory=Factory,factory_raw=factory_raw,
  current_function_delta=e09_delta,prior47_function_delta=prior_delta,expected_semantic=semantic,expected_union_raw=union_raw,
  expected_client_relation_raw=client_raw,ci_previous_unified=old_prepared)

def unified_semantic_product(Factory,F,endpoint,prior_after):
 Old=endpoint["ci_previous_unified_helper"];previous=endpoint["ci_previous_unified_endpoint"]
 previous_factory=module("_source147_original134_semantic_factory",endpoint["ci_previous_factory_raw"],endpoint["ci_previous_unified_request"]["current_relation"]["factory"]["path"])
 old=Old.unified_semantic_product(previous_factory,F,previous,prior_after)
 need(pin(old["semantic"])==CI147_PREVIOUS_K["semantic"] and pin(enc(old["union"]))==CI147_PREVIOUS_K["union"],"complete original134 semantic and union freshly regenerated")
 inputs=dict(factory=endpoint["ci_previous_factory_raw"],parser=endpoint["after"]["source82"][BP],baseline=F["owner_baseline"],
  prior_physical=previous["after"]["source82"][RP],prior_semantic=old["semantic"],current_physical=endpoint["after"]["source82"][RP],
  prior_union=enc(old["union"]),projection=F["projection"],query_after=F["query_after"])
 product=Factory.ci_derive_semantic(inputs);cache_controls=Factory.ci_semantic_cache_controls()
 need(enc(product["proof"])==endpoint["ci_semantic_bridge_raw"],"complete actual source147 semantic relation independently regenerated")
 M=module("_source147_complete_parser",inputs["parser"],endpoint["index"]["source82"][BP]["path"])
 parsed=M.parse_source(product["semantic"]);baseline_parsed=M.parse_source(inputs["baseline"])
 prior_parsed=M.parse_source(prior_after["source82"][RP]);physical_parsed=M.parse_source(inputs["current_physical"])
 delta=function_delta(prior_parsed,physical_parsed)
 need(delta["legacy_functions"]==4461 and delta["current_functions"]==4470 and len(delta["added"])==9 and not delta["removed"],"entire original prior47/current function population retained")
 rows=delta["rows"]
 proof=dict(schema="heptatorch.current110.complete-current147-static-semantic-relation.v1",
  previous134_relation=old["proof"],current147_relation=product["proof"],physical_delta_counts=ci147_delta_counts(delta),
  complete_prior_to_current_physical_rows=rows,whole_current_function_rows=product["proof"]["whole_current_function_rows"],
  complete_client28_selected_index_inverse=endpoint["ci_client_relation_inverse"],
  all_original24_construction_negatives_reexecuted=True,all_current147_seventeen_construction_negatives_reexecuted=True,
  all_current147_twelve_pin_cache_controls_reexecuted=True,original134_semantic=pin(old["semantic"]),current147_semantic=pin(product["semantic"]),
  model_executed=False,native_executed=False,full_SOURCE_admission=None,original32_admission=None)
 return dict(semantic=product["semantic"],parsed=parsed,baseline_parsed=baseline_parsed,union=product["union"],proof=proof,
  negative_controls=old["negative_controls"],current147_negative_controls=product["negative_controls"],current147_pin_cache_controls=cache_controls)
