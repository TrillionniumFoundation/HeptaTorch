def _verify_current4483(context,semantic,after_rows,fixed,root,out,read,put,packed,mark,tasks,before_models):
 out=Path(out);out.mkdir(parents=True,exist_ok=False)
 current_semantic=semantic;semantic=context["fp8"]["source82"][RP]
 M=context["M"];physical=context["physical_parsed"];parent=context["parent"][ "source82"][RP]
 current=M.parse_source(semantic);parent_parsed=context["getw"]["donor_parsed"]
 need(semantic==context["fp8"]["source82"][RP]and len(current["definitions"])==4460,"complete exact32 projected current endpoint")
 need(set(physical["definitions"])==set(current["definitions"]),"same physical/model function set")
 for n,b in physical["definitions"].items():
  if n not in context["getter_names"]:need(b==current["definitions"][n]and physical["calls"][n]==current["calls"][n],"all4428 ordinary bodies and calls remain physical")
 F=context["S"];frows={r["name"]:r for r in F["functions"]};fresh=F["new_functions"][0]
 need(len(frows)==10 and len(F["new_functions"])==1 and set(frows)==context["ordinary_feature_names"]and set(context["root_names"])=={"cast_public_to_copy_r48_v1","normalization_cast_complex_export_r47_v1","normalization_cast_backward_r46_v1","to_tensor"}and context["root_component"]["combined_functions"]==10,"original FP8 seven with public whole-body composition and exactly three added root rows")
 parent_report=json.loads(fixed["PARENT_REPORT.json"]);me=parent_report["model_proof"]
 original_models=unpack(fixed["PARENT_MODELS.json.zlib.b64"],me["file"],me["decoded"]);previous=json.loads(original_models)
 del original_models,parent_report,me
 old_owner=previous["owner"];old_adjoint=previous["adjoint"]
 O=json.loads(fixed["MODEL_OWNER_EFFECTIVE_SPEC.original.json"]);A=json.loads(fixed["MODEL_ADJOINT_EFFECTIVE_SPEC.original.json"]);dead=json.loads(fixed["DEAD_BLOCK_SPEC.json"])
 leaf=dead["function"];need(leaf=="native_complex_named_leaf_valid_r47_v1"and O["new_helpers"][leaf]["text"]==dead["before"]["whole_utf8"],"exact prior unreachable-block correction")
 O["new_helpers"][leaf].update(text=dead["after"]["whole_utf8"],**pin(dead["after"]["whole_utf8"].encode()))
 need(pin(enc(O))==ident(previous["owner_effective_spec"]),"complete original effective Owner spec")
 need(len(O["functions"])==9 and len(O["new_helpers"])==3 and not(set(O["functions"])&set(frows))and fresh["name"]not in O["new_helpers"],"disjoint original nine/current ten and original three/one helpers")
 HS=json.loads(fixed["component/HIA_PATCH_SPEC.json"]);getter_before=HS["before"]["whole_utf8"].encode();getter_after=HS["after"]["whole_utf8"].encode()
 need(current["definitions"][TARGET]==parent_parsed["definitions"][TARGET]==getter_after,"complete actual integer getter identity")
 owner_base=inverse_functions(parent,O,True);base_parsed=M.parse_source(owner_base)
 need(len(base_parsed["definitions"])==4456,"complete original Owner baseline population")
 old_base=once(owner_base,getter_after,getter_before)
 old_base_pin=pin(old_base)
 need(old_base_pin==ident(O["parent_runtime"])==old_owner["runtime"],"whole historical baseline differs only by the already modeled getter")
 del old_base
 combined=copy.deepcopy(O);combined["parent_runtime"]=pin(owner_base)
 for n,row in frows.items():
  combined["functions"][n]=dict(before=dict(text=row["whole_before"],**row["before"]),after=dict(text=row["whole_after"],**row["after"]),exact_edits=copy.deepcopy(row["edits"]))
 combined["new_helpers"][fresh["name"]]=dict(text=fresh["whole_after"],**fresh["after"])
 combined_raw=enc(combined)
 produced=apply_dictionary(base_parsed["definitions"],combined)
 need(produced==current["definitions"]and len(produced)==4460,"every current projected definition equals complete original-baseline composition")
 need(inverse_functions(semantic,combined,True)==owner_base,"whole current semantic runtime inverses exactly to the 4456 baseline")
 del base_parsed,produced
 abi=[]
 for r in F["new_functions"]:
  owner=r["owner"];path=context["owner_paths"][owner];unit=M.parse_source(context["after"]["source82"][path],unit=True)
  need(unit["definitions"][r["name"]]==current["definitions"][r["name"]]==r["whole_after"].encode()and r["name"]in unit["exports"],"physical helper owner and exact export")
  need(unit["signatures"][r["name"]]==physical["signatures"][r["name"]],"physical helper ABI")
  abi.append(dict(name=r["name"],owner=owner,source_path=path,body=pin(current["definitions"][r["name"]]),signature=context["G"].plain(physical["signatures"][r["name"]])))
 del unit
 owner_spec_entry=put(out/"OWNER_CURRENT_COMPOSED_SPEC.json",combined_raw)
 owner_relation=packed(out/"OWNER_COMPLETE_SOURCE_SPEC_RELATION.json.zlib",dict(schema="r47.getw32-fp8.complete-owner-source-spec-relation.v1",historical_owner_spec=dict(pin(fixed["MODEL_OWNER_EFFECTIVE_SPEC.original.json"]),whole_utf8=fixed["MODEL_OWNER_EFFECTIVE_SPEC.original.json"].decode()),effective_original_spec=dict(pin(enc(O)),whole_utf8=enc(O).decode()),current_spec=dict(pin(combined_raw),whole_utf8=combined_raw.decode()),baseline=dict(pin(owner_base),whole_utf8=owner_base.decode()),complete_current_semantic_runtime=dict(pin(semantic),whole_utf8=semantic.decode()),all4456_baseline_definitions=True,all4460_new_definitions_equal_current=True,all19_old_function_inverses=True,original9_rows_unchanged=True,original7_FP8_rows_composed_with_exact_root4=True,root_component=context["root_component"],new4_helper_definitions=True,physical_FP8_helper_ABI_and_owner=abi,original_verifier=pin(fixed["OWNER_MODEL.py"]),getter32_projection_is_complete_body_only=True))
 binding=bind_current4483(context,current_semantic,after_rows,fixed,root,out,read,put,packed,M,owner_base,combined_raw,current)
 current_owner_source_relation=packed(out/"CURRENT_OWNER4483_COMPLETE_SOURCE_SPEC_RELATION.json.zlib",binding["owner_source_relation"])
 del binding["owner_source_relation"]
 current_context=dict(context);current_context["current_binding"]=binding
 before_models()
 expected=binding["manifest"]["physical_expected"]
 need(all(context["counts"][key]==expected[key]for key in("functions","blocks","instructions","external_calls","unit_count")),"actual current physical gate count authority")
 current_context["counts"]=dict(context["counts"]);graph_context=dict(current_context);graph_context["after"]=binding["groups"]
 graph_task=GraphTaskCurrent4483(graph_context,after_rows,fixed,root,out,read,put,packed,mark);tasks.append(graph_task)
 mark("original_graph40and4_child_started_same180s2GiB_cgroup")
 three_task=ThreeGroupTaskCurrent4483(lambda child_mark:three_original_groups_current4483(current_context,current_semantic,after_rows,fixed,root,out,read,put,packed,child_mark,M,binding["current"],A,parent,getter_after,getter_before,old_adjoint,previous),current_context,current_semantic,after_rows,fixed,root,out,read,put,mark);tasks.append(three_task)
 OM=module("_joint_original_owner_model",fixed["OWNER_MODEL.py"],root/"OWNER_MODEL.py")
 mark("full_original_owner_callable_start")
 current_om=OM.verify(owner_base,binding["union_raw"],fixed["SOURCE_MODEL.original.py"],fixed["ACTUAL_CASE991_SNAPSHOT.json"],fixed["ACTUAL_CASE991_WIRE.json"],fixed["ACTUAL_NAMED_CASES.json"])
 mark("full_original_owner_callable_return")
 owner_raw=packed(out/"COMPLETE_ORIGINAL_OWNER_CURRENT_RESULT.json.zlib",current_om)
 prior47_om,current134_proof=binding["Owner4483Relation"].verify_current4483(
  current_om,binding["current_owner_reference"]["current"],binding["owner_reference"]["current"],binding["current_owner_reference"]["difference"],
  binding["current_owner_reference"]["union"],binding["prior47_union_raw"],binding["prior47_current"]["definitions"],
  binding["reference147_current"]["definitions"],binding["owner_bridge"],binding["owner4483_bridge"])
 e09_om,prior70_proof=binding["OwnerRelation"].verify(
  prior47_om,binding["owner_reference"]["current"],binding["owner_reference"]["old"],binding["owner_reference"]["difference"],
  binding["prior47_union_raw"],binding["old_spec_raw"],current["definitions"],binding["prior47_current"]["definitions"])
 current_owner_proof=dict(schema="heptatorch.current4483.complete-original-owner-prior147-prior134-prior130-prior70-e09-relation.v1",
  current4483_to_prior70=current134_proof,prior70_to_e09=prior70_proof,
  all_complete_source_step_call_memory_error_lifetime_fields_compared=True)
 om,restored_integer_keys=restore_original_owner_integer_keys(e09_om,binding["owner_reference"]["old"])
 current_owner_proof["exact_original_integer_key_restoration"]=restored_integer_keys
 current_owner_relation=packed(out/"CURRENT_OWNER4483_TO_E09_COMPLETE_RELATION.json.zlib",current_owner_proof)
 current_owner_spec_entry=put(out/"CURRENT_OWNER4483_COMPOSED_SPEC.json",binding["union_raw"])
 need(om["status"]==old_owner["status"]=="PASS_TRACKED_COMPLEX_OWNER_MODEL_DRAFT","all original Owner predicates on current exact HIA")
 mark("full_original_owner_population_executed")
 comparable=copy.deepcopy(om);identity_changes=[];body_changes=[];counter_changes=[];serialization=[]
 for field,current_pin,historical_pin in(("runtime",pin(owner_base),old_base_pin),("spec",pin(combined_raw),pin(enc(O)))):
  need(comparable[field]==current_pin and old_owner[field]==historical_pin,"all complete Owner source identities")
  identity_changes.append(dict(path="/"+field,before=historical_pin,after=current_pin));comparable[field]=historical_pin
 expected_inverse={n:dict(before=ident(r["before"]),after=ident(r["after"]),whole_inverse=True)for n,r in combined["functions"].items()}
 need(comparable["full_function_inverses"]==expected_inverse and {n:expected_inverse[n]for n in O["functions"]}==old_owner["full_function_inverses"],"entire19 inverse records include unchanged original nine")
 for n in frows:
  body_changes.append(dict(path="/full_function_inverses/"+n,before=None,after=comparable["full_function_inverses"].pop(n),covered_by_complete_source_spec_relation=True))
 need(comparable["new_helpers"]=={n:ident(r)for n,r in combined["new_helpers"].items()},"entire4 new-helper identity table")
 helper_identity=comparable["new_helpers"].pop(fresh["name"]);need(comparable["new_helpers"]==old_owner["new_helpers"],"all three original helpers unchanged")
 body_changes.append(dict(path="/new_helpers/"+fresh["name"],before=None,after=helper_identity,physical_owner_ABI=abi[0]))
 need(set(comparable["complete_real_helpers"])==set(old_owner["complete_real_helpers"]),"original Owner population has identical complete called-function set")
 for n,row in comparable["complete_real_helpers"].items():
  need(row["whole_utf8"].encode()==current["definitions"][n]and ident(row)==pin(current["definitions"][n]),"every actually executed current helper body")
  oldrow=old_owner["complete_real_helpers"][n]
  if row!=oldrow:
   need(n in frows and oldrow["whole_utf8"]==frows[n]["whole_before"]and row["whole_utf8"]==frows[n]["whole_after"],"only the ten explicitly composed feature helper body changes in old population")
   body_changes.append(dict(path="/complete_real_helpers/"+n,before=oldrow,after=copy.deepcopy(row),complete_current_feature_function_inverse=True))
   comparable["complete_real_helpers"][n]=copy.deepcopy(oldrow)
 need(fresh["name"]not in om["complete_real_helpers"],"original complex Owner population does not shortcut through new FP8 helper")
 need(len(comparable["lifecycles"])==len(old_owner["lifecycles"])==2,"both original release orders")
 for order in range(2):
  need(len(comparable["lifecycles"][order]["events"])==len(old_owner["lifecycles"][order]["events"])==2,"both original release events")
  for event in range(2):
   row=comparable["lifecycles"][order]["events"][event]["descriptors84"];prior=old_owner["lifecycles"][order]["events"][event]["descriptors84"]
   need(set(row)=={3,4}and all(type(k)is int for k in row)and set(prior)=={"3","4"},"only original integer JSON keys")
   need(all(type(row[n])is list and len(row[n])==84 and row[n]==prior[str(n)]for n in(3,4)),"all168 original descriptor words identical")
   comparable["lifecycles"][order]["events"][event]["descriptors84"]={str(n):row[n]for n in(3,4)}
   serialization.append(dict(path="/lifecycles/"+str(order)+"/events/"+str(event)+"/descriptors84",all168_original_values_identical=True))
 def counters(now,old,path):
  need(type(now)is type(old),"strict result type "+path)
  if type(now)is dict:
   need(set(now)==set(old),"complete result keys "+path)
   if "calls"in now:need(now["calls"]==old["calls"],"complete original dynamic call counts "+path)
   if "steps"in now and now["steps"]!=old["steps"]:
    need("calls"in now and type(now["steps"])is int and type(old["steps"])is int,"exact counter-bearing result")
    added=now["calls"].get(ADMIT,0)
    need(added>0 and now["steps"]-old["steps"]==added,"one complete additional prior block per original successful complex admission")
    counter_changes.append(dict(path=path+"/steps",before=old["steps"],after=now["steps"],delta=added,complete_unchanged_calls=copy.deepcopy(now["calls"]),complete_changed_function=dict(name=ADMIT,before=frows[ADMIT]["before"],after=frows[ADMIT]["after"]),reason="Original complex7/8 successful admission now branches to the existing pure true-return prior block. Each accounted admission adds exactly one original-VM block step; all dynamic call counts and every other result/state field remain identical.",no_steps_or_calls_discarded=True))
    now["steps"]=old["steps"]
   for k in now:counters(now[k],old[k],path+"/"+str(k))
  elif type(now)is list:
   need(len(now)==len(old),"complete result list "+path)
   for i,(a,b)in enumerate(zip(now,old)):counters(a,b,path+"/"+str(i))
  else:need(now==old,"complete original result value "+path)
 counters(comparable,old_owner,"")
 need(comparable==old_owner,"entire original Owner result after exact source and individually accounted counter relations")
 owner_comparison=packed(out/"OWNER_COMPLETE_HISTORICAL_COMPARISON.json.zlib",dict(original_model=old_owner,current_model=om,source_identity_changes=identity_changes,exact_composed_feature_body_metadata=body_changes,original19_source_relation=owner_relation,exact_integer_key_serialization=serialization,individually_accounted_counter_changes=counter_changes,all_original_dynamic_call_counts_identical=True,all_original_return_error_memory_and_lifetime_fields_identical=True,full_original_population_and_verifier_retained=True))
 three_result=three_task.complete()
 adjoint_spec_entry=three_result["adjoint_spec_entry"]
 adjoint_relation=three_result["adjoint_relation"]
 adjoint_result=three_result["adjoint_result"]
 extraction=three_result["extraction"]
 getter_result=three_result["getter_result"]
 getter_current_relation=three_result["z_current_getter_relation"]
 client_result=three_result["client_result"]
 client_relation=three_result["client_relation"]
 client_spec_entry=three_result["client_spec_entry"]
 client_counts=three_result["client_counts"]
 support_entry=three_result["support_entry"]
 mark("all_three_original_groups_complete_and_every_result_reverified")
 graph_report_raw,graph_report,gp,graph_relation=graph_task.complete(support_entry);graph_root=graph_task.root
 mark("full_original_graph40_and4_executed")
 need(set(context["root_names"])<=set(binding["union"]["functions"]),"all four historical root functions remain explicitly composed in the current union")
 asset_readback=[]
 for path,row in sorted(binding["asset_rows"].items()):
  raw=read(path,row);asset_readback.append(dict(path=path,**pin(raw)))
 need(read(binding["controls"]["manifest"]["path"],binding["controls"]["manifest"])==binding["manifest_raw"],
      "entire current asset manifest unchanged after every model")
 current_input_readback=put(out/"CURRENT_COMPLETE_ASSET_READBACK.json",dict(
  schema="r47.current47.complete-model-input-readback.v1",all_complete_current_assets_unchanged=True,
  manifest=binding["controls"]["manifest"],assets=asset_readback,complete_current_control_binding=binding["controls"]))
 root_relations={n:dict(before=pin(current["definitions"][n]),after=pin(binding["current"]["definitions"][n]),
                       complete_current_union_row=True)for n in sorted(context["root_names"])}
 final=dict(schema="heptatorch.current4483.five-complete-original-populations.v1",
  status="PASS_ALL_FIVE_CURRENT_SOURCE_ORIGINAL_POPULATIONS",
  physical_runtime=pin(binding["groups"]["source82"][RP]),exact35_projected_runtime=pin(current_semantic),
  current_function_count=4483,original_Owner_baseline_function_count=4456,
  original_owner_verifier=pin(fixed["OWNER_MODEL.py"]),original_adjoint_verifier=pin(fixed["ADJOINT_MODEL.py"]),
  original_getter_verifier=pin(fixed["GETTER_SEMANTICS.py"]),original_client_verifier=pin(fixed["CLIENT_SEMANTICS.py"]),
  original_graph_verifier=pin(fixed["GRAPH_MODEL.original.py"]),
  current_client_verifier=pin(binding["client"]["model"]),current_client_warning_fixture=pin(binding["client"]["warning_fixture"]),
  current_client_result_relation=pin(binding["client"]["result_relation"]),
  current_asset_manifest=pin(binding["manifest_raw"]),current_input_readback=current_input_readback,
  owner=dict(result=owner_raw,comparison=owner_comparison,source_spec_relation=current_owner_source_relation,effective_spec=current_owner_spec_entry,
             current_to_e09_relation=current_owner_relation,prior_e09_source_spec_relation=owner_relation,prior_e09_effective_spec=owner_spec_entry),
  adjoint=dict(result=adjoint_result,source_spec_relation=adjoint_relation,effective_spec=adjoint_spec_entry,total_controls=1115,legacy_complete_trace_matches=745),
  integer_getter=dict(result=getter_result,total_states=4640,mutations=3,actual_function=pin(binding["current"]["definitions"][TARGET]),synthetic_external_contracts_preserved=True,current_relation=getter_current_relation,current_states=4640,current_mutations=3,current_contract_controller=CURRENT4483_INPUT_PINS["getter_controller"],current_derived_verifier=pin(binding["getter_binding"]["model"]),current_helper_bounded_contract_explicit=True,current_copy54_bounded_states=2640,current_copy54_guard_rejections=15,current_checked_intrinsic_rejections=5,whole_getter_readonly_claimed=False),
  client_diagnostics=dict(result=client_result,source_spec_relation=client_relation,effective_spec=client_spec_entry,counts=client_counts),
  graph_lifecycle=dict(report=dict(path=str(graph_root/"result/REPORT.json"),**pin(graph_report_raw)),proof=gp,source_relation=graph_relation,comparisons=40,mutants=4,child=graph_task.receipt),
  complete_original_semantic_core_extraction=extraction,three_group_execution=three_task.receipt,
  all_original_populations_retained=True,all_original_population_results_compared=True,
  all_verifier_callables_original=False,original_owner_adjoint_getter_graph_callables_unchanged=True,
  legacy_e09_ordinary_body_and_source_relations_rechecked=True,
  all_current110_physical_bytes_bound=True,all4483_current_semantic_definitions_reconstructed=True,
  current_physical_and_model_endpoints_bound=True,current_root_function_source_relations=root_relations,
  owner_function_rows=157,owner_helper_rows=27,root_component=context["root_component"],
  root_component_scope="Historical e09, prior47 and complete original130/132/134/147 relations retained; current157+27 reconstructs all4483 semantic definitions with the explicit35 physical source projection.",
  complete_physical_SOURCE_gate_required=True,compiler_executed=False,native_executed=False,prior_qualification_transferred=False)
 return final
