def three_original_groups_current4483(context,semantic,after_rows,fixed,root,out,read,put,packed,mark,M,current,A,parent,getter_after,getter_before,old_adjoint,previous):
 binding=context["current_binding"];Adj=binding["Adj4483"]
 prepared=Adj.prepare_current4483(read,binding["adjoint_request"],binding["adjoint4483_bridge"])
 need(prepared["semantic_raw"]==semantic and prepared["model_raw"]==fixed["ADJOINT_MODEL.py"]
      and prepared["vm_raw"]==fixed["READ_MODEL.multi.py"],"complete actual current Adjoint source and unchanged original model/VM")
 adjoint_base=prepared["runtime_raw"];adjoint_spec=prepared["spec_raw"]
 old_adj_base=once(inverse_functions(parent,A),getter_after,getter_before)
 need(pin(old_adj_base)==old_adjoint["runtime"],"complete historical adjoint baseline")
 old_a=copy.deepcopy(A);old_a["parent_runtime"]=pin(old_adj_base)
 need(pin(enc(old_a))==ident(previous["adjoint_effective_spec"])==old_adjoint["spec"],"whole original adjoint data spec")
 need(apply_dictionary(M.parse_source(adjoint_base)["definitions"],json.loads(adjoint_spec))==current["definitions"],
      "all4483 adjoint definitions reconstruct exact current semantic runtime")
 adjoint_spec_entry=put(out/"ADJOINT_CURRENT_COMPOSED_SPEC.json",adjoint_spec)
 adjoint_relation=packed(out/"ADJOINT_COMPLETE_SOURCE_SPEC_RELATION.json.zlib",prepared["source_relation"])
 AM=module("_joint_original_adjoint_model",fixed["ADJOINT_MODEL.py"],root/"ADJOINT_MODEL.py")
 am=AM.verify(adjoint_base,adjoint_spec,fixed["READ_MODEL.multi.py"])
 need(am["status"]==old_adjoint["status"]=="PASS_ISOLATED_COMPLEX_VIEW_ADJOINT_SOURCE_MODEL"
      and am["total_controls"]==1115 and am["legacy_complete_trace_matches"]==745,"complete original1115/745")
 e09,adjoint_proof=Adj.normalize_current4483(am,prepared)
 adjoint_negatives=Adj.negative_controls_current4483(prepared,am)
 ac=copy.deepcopy(e09);adjoint_identities=[]
 for field,new_pin,old_pin in(("runtime",prepared["reference_context"]["prior_results"]["current"]["runtime"],pin(old_adj_base)),
                            ("spec",prepared["reference_context"]["prior_results"]["current"]["spec"],pin(enc(old_a)))):
  need(ac[field]==new_pin and old_adjoint[field]==old_pin,"whole original e09-to-historical Adjoint source identities")
  adjoint_identities.append(dict(path="/"+field,before=old_pin,after=new_pin));ac[field]=old_pin
 need(ac==old_adjoint,"entire original adjoint result, including all counts/traces/numeric data")
 for n,row in am["primitives"].items():need(row["whole_utf8"].encode()==current["definitions"][n],"every current Adjoint cutpoint complete source body bound")
 adjoint_result=packed(out/"COMPLETE_ORIGINAL_ADJOINT_CURRENT_RESULT.json.zlib",dict(
  current=am,normalized_e09_current=e09,original=old_adjoint,
  e09_only_source_identities_changed=adjoint_identities,current_to_e09_complete_relation=adjoint_proof,
  all17_current_relation_negatives=adjoint_negatives["original17_controls"],all14_current4483_relation_negatives=adjoint_negatives["current14_controls"],all_current_to_e09_to_historical_fields_compared=True))
 mark("full_original_adjoint1115_legacy745_executed")
 extraction=[]
 for original,helper,proof,core_key,pin_key,indent in(
  ("component/models/HIA_GETTER_MODEL.py","GETTER_SEMANTICS.py","GETTER_SEMANTICS_PROOF.json","whole_original_semantic_core","semantic_core",True),
  ("component/models/CLIENT_MODEL.py","CLIENT_SEMANTICS.py","CLIENT_SEMANTICS_PROOF.json","whole_main_predicate_core","core",False)):
  ep=json.loads(fixed[proof]);core=ep[core_key].encode();orig=fixed[original];replay=fixed[helper]
  need(pin(orig)==ep["original"]and pin(core)==ep[pin_key]and orig.count(core)==1,"entire original semantic predicate core")
  expected=b"".join(b" "+line if line.strip()else line for line in core.splitlines(keepends=True))if indent else core
  need(replay.count(expected)==1,"every original predicate retained in callable")
  extraction.append(dict(original=pin(orig),helper=pin(replay),core=pin(core),entire_original_core=True,standalone_budget_replaced_by_original_outer180_seconds_2GiB=True))
 getter_report=json.loads(fixed["component/actual/HIA_REPORT.json"])
 old_getter=unpack(fixed["component/actual/HIA_COMPLETE_MODEL.json.zlib.b64"],getter_report["compressed"],getter_report["model"])
 Get=module("_joint_original_getter_semantics",fixed["GETTER_SEMANTICS.py"],root/"GETTER_SEMANTICS.py")
 getter=Get.verify(fixed["component/HIA_PATCH_SPEC.json"].decode(),fixed["component/FROZEN_HIA_VM.py"].decode())
 need(enc(getter)==old_getter and len(getter["states"])==4640 and len(getter["mutations"])==3,"all original4640 getter states and three mutations exactly equal")
 getter_result=packed(out/"COMPLETE_ORIGINAL_GETTER_CURRENT_RESULT.json.zlib",getter)
 current_getter_proof=binding["GetterRelation"].verify_current4483(binding["getter_binding"],fixed["component/FROZEN_HIA_VM.py"],getter)
 getter_current_relation=packed(out/"COMPLETE_CURRENT_GETTER_RELATION.json.zlib",current_getter_proof)
 del current_getter_proof
 mark("full_original_integer_getter4640_and3_executed")
 prep=json.loads(fixed["component/inputs/diagnostics160/REPORT.json"])
 selected=unpack(fixed["component/inputs/diagnostics160/SELECTED_ORIGINAL_RECORDS.json.zlib.b64"],prep["SELECTED_ORIGINAL_RECORDS.json"]["compressed"],prep["records"])
 fields=unpack(fixed["component/inputs/diagnostics160/ORIGINAL_1428_FIELDS.json.zlib.b64"],prep["ORIGINAL_1428_FIELDS.json"]["compressed"],prep["fields"])
 need(selected==binding["client"]["selected"]and fields==binding["client"]["fields"],
      "all original selected records and all1428 error fields byte-identical")
 selected_entry=put(out/"client-inputs/SELECTED_ORIGINAL_RECORDS.json",selected);put(out/"client-inputs/ORIGINAL_1428_FIELDS.json",fields)
 prior_envelope=json.loads(binding["client"]["prior_complete"])
 legacy_support={row["role"]:row["support_inputs"]for row in prior_envelope["current"]["clients"]}
 DS,old_support,legacy_spec,legacy_relations,legacy_baselines=legacy_client_inputs(context,fixed,root,legacy_support)
 support=dict(schema="r47.getw32-fp8.current-physical-model-support-index.v1",**context["counts"],limits=dict(M.LIMITS),**after_rows,actual_structure=True,actual_source=None,actual_model=None,actual_cold=None,actual_native=None)
 support_entry=put(out/"CLIENT_CURRENT_PHYSICAL_SUPPORT_INDEX.json",support)
 E=json.loads(binding["client"]["spec"]);E["parent_source_index"]=support_entry;client_relations=[];client_baselines={}
 need(set(E["clients"])==set(DS["clients"])=={"client14","canonical_client14"},"both current complete client roles")
 for role,row in E["clients"].items():
  physical=binding["groups"][role]["heptatorch/_tensor.py"]
  for method in("backward","physical_backward_metadata"):
   need(row[method]["before"]==DS["clients"][role][method]["before"],"whole original160 before-method retained")
   for endpoint in("before","after"):
    value=row[method][endpoint];need(pin(value["whole_utf8"].encode())==ident(value),"entire current client method endpoint")
  baseline=physical
  for method in reversed(("backward","physical_backward_metadata")):
   baseline=once(baseline,row[method]["after"]["whole_utf8"].encode(),row[method]["before"]["whole_utf8"].encode())
  need(pin(baseline)==ident(row["source_file"]),"complete current baseline equals the independently frozen spec factory endpoint")
  replay=baseline
  for method in("backward","physical_backward_metadata"):
   replay=once(replay,row[method]["before"]["whole_utf8"].encode(),row[method]["after"]["whole_utf8"].encode())
  need(replay==physical,"full actual current Tensor module forward/inverse")
  row["source_file"]=put(out/("client-inputs/"+role+"/_tensor.py"),baseline);client_baselines[role]=baseline
  members={}
  for name,raw in binding["groups"][role].items():
   old=context["after"][role][name];need(pin(raw)==ident(after_rows[role][name]),"actual complete current model support")
   members[name]=dict(before=dict(pin(old),whole_utf8=old.decode()),after=dict(pin(raw),whole_utf8=raw.decode()))
  client_relations.append(dict(role=role,current_model_baseline=dict(pin(baseline),whole_utf8=baseline.decode()),
   current_module=dict(pin(physical),whole_utf8=physical.decode()),all14_complete_support_before_after=members,
   both_complete_method_inverses=True,original_before_method_bytes_unchanged=True))
 Eraw=enc(E);client_spec_entry=put(out/"CLIENT_CURRENT_COMPOSED_SPEC.json",Eraw)
 client_relation=packed(out/"CLIENT_COMPLETE_SOURCE_SPEC_RELATION.json.zlib",dict(
  original_spec=dict(pin(fixed["component/PATCH_SPEC.json"]),whole_utf8=fixed["component/PATCH_SPEC.json"].decode()),
  independently_frozen_current_spec=dict(pin(binding["client"]["spec"]),whole_utf8=binding["client"]["spec"].decode()),
  actual_current_spec=dict(pin(Eraw),whole_utf8=Eraw.decode()),
  complete_two_current_client_relations=client_relations,complete_two_legacy_e09_relations=legacy_relations,
  current_all28_physical_support=support_entry,original_reference_records=pin(selected),original1428_fields=pin(fields),
  current_model=pin(binding["client"]["model"]),current_warning_fixture=pin(binding["client"]["warning_fixture"]),
  entire_original_population_retained=True))
 Client=module("_joint_current_client_semantics",binding["client"]["model"],binding["client_rows"]["model"]["path"])
 Warning=module("_joint_current_warning_fixture",binding["client"]["warning_fixture"],binding["client_rows"]["warning_fixture"]["path"])
 Client.WARNING_ADAPTER=Warning
 client_raw,client_counts,client_changes=Client.verify(Eraw.decode(),fields.decode(),selected_entry,out/"client-diagnostics-model")
 crpt=json.loads(fixed["component/actual/CLIENT_REPORT.json"])
 prior_client_raw=unpack(fixed["component/actual/CLIENT_MODEL_COMPLETE.json.zlib.b64"],crpt["compressed"],crpt["complete_model"])
 need(client_counts==crpt["counts"],"all original160/480/1428/216 and every original negative/malformed/mutation count")
 CurrentClientRelation=module("_joint_current8_to_prior47_complete_client_relation",binding["client"]["result_relation"],binding["client_rows"]["result_relation"]["path"])
 ClientRelation=module("_joint_prior47_to_e09_complete_client_relation",binding["client"]["prior_result_relation"],binding["client_rows"]["prior_result_relation"]["path"])
 legacy_groups={g:context["after"][g]for g in("client14","canonical_client14")}
 current_groups={g:binding["groups"][g]for g in("client14","canonical_client14")}
 prior47_raw,current8_proof=CurrentClientRelation.verify(
  client_raw,binding["client"]["expected_current"],binding["client"]["prior47_expected_current"],binding["prior47_groups"],current_groups,
  binding["client"]["prior47_spec"],binding["client"]["spec"],binding["client"]["current_source_relation"])
 normalized,prior47_prefix_proof=ClientRelation.verify(
  prior47_raw,binding["client"]["prior47_expected_current"],binding["client"]["prior_complete"],legacy_groups,binding["prior47_groups"])
 client_prefix_proof=dict(schema="r54.c8fd.complete-current-client-to-prior47-to-e09-relation.v1",
  current8_support_relation=current8_proof,prior47_complete_warning_prefix_relation=prior47_prefix_proof,
  every_original_observation_error_warning_lease_trace_mutation_compared=True)
 need(enc(normalized)==enc(prior_envelope["current"]),"entire current original-population result normalizes to complete e09 current")
 clients=json.loads(client_raw);prior_clients=json.loads(prior_client_raw);cc=copy.deepcopy(normalized);support_changes=[]
 need(len(cc["clients"])==len(prior_clients["clients"])==2,"both original client populations")
 for now,old in zip(cc["clients"],prior_clients["clients"]):
  role=now["role"];need(role==old["role"]and role in("client14","canonical_client14"),"original client role order")
  need(set(now["support_inputs"])==set(old["support_inputs"])==set(after_rows[role]),"all14 support members")
  for n in now["support_inputs"]:
   a=now["support_inputs"][n];b=old["support_inputs"][n]
   need(a==pin(context["after"][role][n])and b==ident(old_support[role][n]),"exact e09 and historical full support body identities")
   if a!=b:
    need(n=="heptatorch/_tensor.py","only exact e09 Tensor module support differs from the historical model")
    support_changes.append(dict(role=role,name=n,before=b,after=a,whole_file_inverse=next(x for x in legacy_relations if x["role"]==role)))
    now["support_inputs"][n]=b
  need(prior_envelope["current_module_changes"][role]==dict(before=pin(legacy_baselines[role]),after=pin(context["after"][role]["heptatorch/_tensor.py"]),whole_inverse=True),
       "both complete original e09 generated client outputs match the whole historical source reconstruction")
  need(client_changes[role]==dict(before=pin(client_baselines[role]),after=pin(binding["groups"][role]["heptatorch/_tensor.py"]),whole_inverse=True),
       "both complete fresh current generated client outputs equal actual physical files")
 need(enc(cc)==prior_client_raw,"entire original diagnostic result unchanged after exact current/e09/full support and prefix relations")
 client_result=packed(out/"COMPLETE_ORIGINAL_CLIENT_CURRENT_RESULT.json.zlib",dict(
  current=clients,normalized_e09_current=normalized,original=prior_clients,counts=client_counts,
  current_module_changes=client_changes,complete_current_prefix_and_support_relation=client_prefix_proof,
  complete_e09_to_historical_support_identity_changes=support_changes,
  all_original_trace_error_warning_negative_mutation_records_equal=True,
  every_additional_warning_prefix_frame_and_temporary_lease_retained=True))
 mark("full_original_client160_480_each_and_all_negatives_executed")
 return dict(adjoint_spec_entry=adjoint_spec_entry,adjoint_relation=adjoint_relation,adjoint_result=adjoint_result,
  extraction=extraction,getter_result=getter_result,client_result=client_result,client_relation=client_relation,
  client_spec_entry=client_spec_entry,client_counts=client_counts,support_entry=support_entry,z_current_getter_relation=getter_current_relation)
