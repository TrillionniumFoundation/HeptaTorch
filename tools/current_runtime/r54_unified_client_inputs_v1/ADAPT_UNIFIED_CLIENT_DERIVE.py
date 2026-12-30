"""Explicit current Client derivation adaptation; every old comparison helper remains whole."""
def adapt(derive):
 out=derive;edits=[]
 def once(label,before,after):
  nonlocal out
  assert before!=after and out.count(before)==1,label
  old=out;offset=old.index(before);out=old[:offset]+after+old[offset+len(before):]
  edits.append(dict(label=label,before=before,after=after,character_offset=offset))
 parent=''' def verify_actual_input_records(record,expected):
  actual=record["runtime_input_readback"]
  need(type(actual)is list and len(actual)==len(expected),"complete actual input-record population")
  versions={}
  for observed,entry in zip(actual,expected):
   need(set(observed)=={"input","result","version"}and observed["input"]==entry and observed["result"]==ident(entry),
        "every actual complete input record in its original order")
   version=observed["version"]
   need(set(version)=={"st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"}
        and all(type(x)is int for x in version.values())and version["st_size"]==entry["bytes"],
        "all five exact original POSIX version integers")
   need(entry["path"]not in versions or versions[entry["path"]]==version,"all repeated actual input versions stable")
   versions[entry["path"]]=version
  return dict(records=len(actual),unique_stable_versions=len(versions))
 need(pin(PRIOR_CLIENT_FACTORY_TEXT.encode())==PRIOR_CLIENT_FACTORY_PIN,"whole immutable prior Client factory")
 Prior=module("_entire_prior_client_factory",PRIOR_CLIENT_FACTORY_TEXT.encode(),"<immutable-prior-client-factory>")
 prior_q_raw=take(q["prior_client"]["request"]);need(pin(prior_q_raw)==Prior.FROZEN_REQUEST_PIN,"whole actually used prior Client request")
 prior_q=json.loads(prior_q_raw);prior_files,prior_verification=Prior.derive(take,prior_q)
 prior_report_raw=take(q["prior_client"]["report"]);prior_report=json.loads(prior_report_raw)
 prior_handoff_raw=take(q["prior_client"]["handoff"]);prior_handoff=json.loads(prior_handoff_raw)
 need(all(prior_report.get(k)==v for k,v in prior_verification.items()),"every complete independently rerun prior Client derivation field")
 need(prior_report["all_outputs_whole_readback"]is True and prior_report["materialization_resource"]==prior_q["resources"]==q["resources"],
      "original Client actual readback and unchanged installation resources")
 prior_rows={name:dict(path=prior_q["output"]+"/"+name,**pin(body))for name,body in sorted(prior_files.items())}
 need(len(prior_rows)==16 and prior_report["output_rows"]==prior_rows,"all16 exact actual prior Client payload identities")
 need(prior_handoff["report"]==q["prior_client"]["report"]
      and prior_handoff["prepared_handoff"]==prior_rows["CLIENT_INPUT_HANDOFF.prepared.json"]
      and prior_handoff["derivation"]==prior_rows["CLIENT_INPUT_DERIVATION.json"]
      and prior_handoff["ready_for_SOURCE_execution"]is False,"entire prior materialization handoff binding")
 need(all(prior_handoff[k]is None for k in("full_SOURCE_admission","cold_qualification","original32_qualification","full3043_qualification")),
      "prior preparation is not new SOURCE/native qualification")
 OldSource=module("_whole_prior_source110_definition",Prior.SOURCE110_TEXT.encode(),"<immutable-prior-source110>")
 prior_order=[r["input"]for r in prior_verification["ordered_whole_reads"]]+[prior_q["inputs"]["source110_report"],OldSource.FROZEN["source_index"]]+prior_q["input_plan"]
 prior_actual_records=verify_actual_input_records(prior_report,prior_order)
 need(prior_actual_records==dict(records=860,unique_stable_versions=248),"complete original248/860 actual preparation records")
 for name,body in sorted(prior_files.items()):need(take(prior_rows[name])==body,"every actual prior Client payload equals full recomputation")
 prior_fact=json.loads(prior_files["CLIENT_INPUT_DERIVATION.json"])
 need(q["future_models"]==prior_q["future_models"],"entire original future model and warning fixture unchanged")
 original_source=SOURCE110_TEXT.encode();need(pin(original_source)==SOURCE110_PIN,"whole original source110 derivation controller")'''
 once("retain and re-execute whole original Client derivation",
      ' original_source=SOURCE110_TEXT.encode();need(pin(original_source)==SOURCE110_PIN,"whole original source110 derivation controller")',parent)
 once("verify every new actual source input version",
      ' need(handoff["full_SOURCE_admission"]is None and handoff["full3043_qualification"]is None,"no qualification inherited")',
      ''' need(handoff["full_SOURCE_admission"]is None and handoff["full3043_qualification"]is None,"no qualification inherited")
 source_actual_records=verify_actual_input_records(report,[r["input"]for r in source_proof["ordered_whole_reads"]]+source_proof["whole_input_rows"])
 need(source_actual_records==dict(records=345,unique_stable_versions=115),"complete actual numeric-to-unified source115/345 record population")''')
 a=''' old_index_raw=take(Source.FROZEN["source_index"]);old_index=json.loads(old_index_raw);old_groups={g:dict(v)for g,v in groups.items()}
 patch=json.loads(payloads["CLIENT_PATCH_WHOLE_INVERSE.json"]);old_groups["client14"]["heptatorch/_tensor.py"]=patch["original_utf8"].encode()
 for g in ROLES:
  need(len(groups[g])==len(old_groups[g])==14,"all28 complete client modules")
  for n,b in old_groups[g].items():need(pin(b)==ident(old_index[g][n]),"all original28 exact source identities")'''
 b=''' old_index_raw=take(prior_fact["source_index"]);old_index=json.loads(old_index_raw)
 prior_support=json.loads(prior_files["CURRENT_MODEL_SUPPORT_INDEX.json"])
 old_groups={g:{name:take(entry)for name,entry in prior_support[g].items()}for g in ROLES}
 copy_relations=[]
 for g in ROLES:
  need(len(groups[g])==len(old_groups[g])==14,"all28 complete client modules")
  for n,b in old_groups[g].items():need(pin(b)==ident(old_index[g][n]),"all original28 exact source identities")
  for name,before in old_groups[g].items():
   after=groups[g][name]
   if name!="heptatorch/_tensor.py":need(after==before,"all26 complete other client modules byte-identical")
   else:
    a=b"60018, 1, 1, handle, target.value, native_format)"
    b=b"60018, 2 if metadata.requires_grad else 1, 1, handle, target.value, native_format)"
    need(before.count(a)==1 and before.replace(a,b,1)==after and len(after)==len(before)+33,
         "each exact33-byte copy-entry selector change and no other client edit")
    relation=dict(before=dict(**pin(before),whole_utf8=before.decode()),after=dict(**pin(after),whole_utf8=after.decode()),
     edits=[dict(before=a.decode(),after=b.decode(),offset=before.index(a),whole_before=pin(before),whole_after=pin(after))])
    need(Source.inverse(relation,after)==dict(before=pin(before),after=pin(after),edits=1),"both complete copy selector forward/reverse relations")
    copy_relations.append(dict(role=g,whole_source_inverse=relation))
 need(len(copy_relations)==2,"both exact canonical/matching copy selector relations")'''
 once("explicit previous-matching to unified two-client source relationship",a,b)
 a=''' need(original_factory_report["status"]=="PASS_CURRENT_COMPLETE_CLIENT_SPEC_FACTORY_ONLY"and original_factory_report["current_client_spec"]==q["inputs"]["spec"]and original_factory_report["model_support_index"]==q["inputs"]["support"],"complete original Client specification authority")
 need(original_factory_report["original_index"]==Source.FROZEN["source_index"]and original_factory_report["map"]==Source.FROZEN["member_map"],"original specification exact source110 endpoint")
 need(original_factory_report["controller"]==q["inputs"]["factory"]and original_factory_report["original_controls"]["component/PATCH_SPEC.json"]==q["inputs"]["patch_spec"],"complete original factory and original model specification")
 need(original_factory_report["model_executed"]is False and original_factory_report["SOURCE_executed"]is False,"original specification is not model qualification")
 need(original_factory_report["resources"]==dict(cpu_seconds=20,wall_alarm_seconds=45,memory_max_bytes=1073741824),"whole original factory resource evidence")'''
 b=''' need(original_factory_report==prior_fact and original_factory_report["status"]=="PASS_COMPLETE_CLIENT_INPUT_DERIVATION_ONLY"
      and original_factory_report["current_client_spec"]==q["inputs"]["spec"]
      and original_factory_report["model_support_index"]==q["inputs"]["support"],"entire actual and independently rederived previous matching Client authority")
 need(original_factory_report["source_index"]==prior_fact["source_index"]
      and original_factory_report["member_path_map"]==prior_fact["member_path_map"],"explicit previous matching source endpoint")
 need(original_factory_report["original_spec_factory"]==q["inputs"]["factory"]
      and prior_q["inputs"]["patch_spec"]==q["inputs"]["patch_spec"],"complete original factory and untouched original model specification")
 need(original_factory_report["model_executed"]is False and original_factory_report["SOURCE_executed"]is False
      and original_factory_report["full_SOURCE_admission"]is None,"prior specification is not new model qualification")
 need(original_factory_report["original_factory_resource"]==dict(cpu_seconds=20,wall_alarm_seconds=45,memory_max_bytes=1073741824)
      and original_factory_report["preparation_resource"]==q["resources"],"both complete original factory and prior preparation budgets")'''
 once("preserve original authority through complete previous actual derivation",a,b)
 once("both tensor source relation endpoints",
      '''  if key==("client14","heptatorch/_tensor.py"):row["after"]=dict(pin(new),text=new.decode());edits+=1
  else:need(new==old_groups[key[0]][key[1]],"seven other original changed members unchanged by this patch")
 need(edits==1,"one complete matching Tensor source update")''',
      '''  if key in {(g,"heptatorch/_tensor.py")for g in ROLES}:row["after"]=dict(pin(new),text=new.decode());edits+=1
  else:need(new==old_groups[key[0]][key[1]],"six other original changed members byte-identical")
 need(edits==2,"both complete canonical and matching Tensor source updates")''')
 once("both exact result support blocks",
      ''' need([r["role"]for r in pairs if r["before"]["whole_utf8"]!=r["after"]["whole_utf8"]]==["client14"],"one original matching support block only")''',
      ''' need([r["role"]for r in pairs if r["before"]["whole_utf8"]!=r["after"]["whole_utf8"]]==list(ROLES),"only the two complete canonical/matching support identity blocks")''')
 once("publish full two-source inverses",
      ' metadata_inverses={}',
      ''' copy_inverse_row=compressed("TWO_COPY_ENTRY_SOURCE_INVERSES.json.zlib",
  enc(dict(schema="r54.unified-matching-copy-phase64.two-client-copy-entry-inverses.v1",relations=copy_relations,
   all26_other_modules_byte_identical=True,all_original_backward_and_metadata_methods_identical=True,
   full_SOURCE_admission=None,native_executed=False)))
 metadata_inverses={}''')
 once("complete new110 byte population",' need(source_bytes==32996973 and len(method_rows)==4,"all110 bytes and four whole diagnostic method pairs")',
      ' need(source_bytes==32994456 and len(method_rows)==4,"all110 bytes and four whole diagnostic method pairs")')
 once("original factory report identity preserved",
      'original_factory_report=q["inputs"]["factory_report"],original_factory_resource=original_factory_report["resources"]',
      'original_factory_report=prior_q["inputs"]["factory_report"],original_factory_resource=original_factory_report["original_factory_resource"]')
 once("explicit actual lineage scope",
      'preparation_resource=q["resources"],current_client_spec=spec_row',
      'preparation_resource=q["resources"],prior_client_materialization=q["prior_client"],prior_complete_factory=PRIOR_CLIENT_FACTORY_PIN,prior_client_derivation=q["inputs"]["factory_report"],prior_actual_input_records=prior_actual_records,source_actual_input_records=source_actual_records,nonpatch_comparison_basis=Source.FROZEN["source_index"],two_copy_entry_source_inverses=copy_inverse_row,current_client_spec=spec_row')
 old=out;out=out.replace("r54.matching-inspection.","r54.unified-matching-copy-phase64.")
 assert out!=old;edits.append(dict(label="fresh explicit unified schemas",before=old,after=out,character_offset=0))
 return out,edits

