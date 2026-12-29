"""Exact existing seven INPUTS copy: original refusal and unchanged IO replay.
All mutation cases inject bytes; no actual file or SOURCE/model process changes.
"""
import copy,types
from pathlib import Path
def verify(B,IO,E,actual_io,fixture,read):
 need=B.need
 need(fixture["schema"]=="r47.original32.seven-copy-original-actual-fixtures.v1"
      and len(fixture["original_four_files"])==4,"whole exact seven-copy fixture")
 qentry=fixture["query_record"];qrow=B.full(qentry["row"]);qraw=qentry["whole_utf8"].encode()
 originals={qrow["path"]:qraw};rows={qrow["path"]:qrow}
 need(B.pin(qraw)==B.ident(qrow),"whole actual Query original bytes")
 for item in fixture["original_four_files"]:
  r=B.full(item["row"]);raw=item["whole_utf8"].encode()
  need(r["path"]not in rows and B.pin(raw)==B.ident(r),"all four distinct complete original input artifacts")
  originals[r["path"]]=raw;rows[r["path"]]=r
 for p,r in rows.items():need(read(r)==originals[p],"entire actual seven-copy input before controls")
 document=B.parse(qraw);seven=document["original_seven_directory_binding"]
 request=B.full(seven["actual_request"]);request_path=request["path"]
 copy_path=str(Path(request_path).parent/"seven-body-model"/"INPUTS.json")
 target=dict(path=copy_path,**B.ident(request))
 need(rows[request_path]==request and rows[copy_path]==target
      and originals[request_path]==originals[copy_path],
      "actual complete declared request and derived copy exactly equal")
 inv=B.parse(originals[seven["complete_request_inverse"]["path"]])
 need(inv["whole_after_utf8"].encode()==originals[request_path]
      and inv["whole_before_utf8"].encode()==originals[fixture["original_four_files"][3]["row"]["path"]],
      "entire actual original five-locator inverse unchanged")
 need(type(actual_io)is IO.AliasIO and actual_io.strict==E.fread
      and E.ai_aliases is not None and len(E.ai_aliases)==1046,
      "real original IO class and complete actual alias graph")
 E.record(qrow)
 need(copy_path not in E.catalog,"actual original Query report does not declare the duplicate input")
 before_calls=E.calls
 try:actual_io.seven_directory_binding(seven["invocation"])
 except ValueError as error:
  need(str(error)=="every original unpinned-argument read resolves to exactly one complete frozen row "+copy_path,
       "exact original actual failure reproduced")
  original_failure=dict(type=type(error).__name__,message=str(error),complete_original_AIIO_callable_executed=True)
 else:raise AssertionError("original missing copy unexpectedly accepted")
 need(copy_path not in E.catalog and E.calls>before_calls,"original refusal after genuine full seven inputs")
 positive=[dict(name="original_actual_missing_copy_refusal_reproduced",original_failure=original_failure)]
 registered=E.bind_seven_model_copy(actual_io,qrow)
 need(registered["derived_copy"]==target and registered["declared_request"]==request
      and E.observed[copy_path]==target and E.catalog[copy_path]=={(target["bytes"],target["sha256"]):target},
      "actual entire copy read and one exact catalog version")
 positive.append(dict(name="exact_actual_duplicate_registered_after_full_read",proof=registered))
 replay=actual_io.seven_directory_binding(seven["invocation"])
 need(replay==seven,"complete original AIIO seven return equal after registration")
 positive.append(dict(name="whole_unchanged_original_AIIO_seven_binding_equal",complete_return=replay))
 repeated=E.bind_seven_model_copy(actual_io,qrow)
 need(repeated==registered and E.fread(copy_path)==originals[request_path]
      and len(E.catalog[copy_path])==1,"repeated complete copy reads preserve one version")
 positive.append(dict(name="repeated_existing_equal_copy_preserves_single_version",proof=repeated))
 def fresh():
  c=dict(query_row=copy.deepcopy(qrow),data=dict(originals),reads=[],physical_files_modified=False)
  def reader(row):
   c["reads"].append(copy.deepcopy(row))
   if row["path"]not in c["data"]:raise FileNotFoundError("controlled absent derived seven input copy")
   return c["data"][row["path"]]
  c["E"]=B.Evidence(reader);c["E"].ai_aliases=dict(E.ai_aliases)
  c["io"]=types.SimpleNamespace(settings_row=copy.deepcopy(actual_io.settings_row),
    stage_root=actual_io.stage_root,output_roots=actual_io.output_roots)
  c["action"]=lambda:c["E"].bind_seven_model_copy(c["io"],c["query_row"])
  return c
 def edit_document(c,mutation):
  value=B.parse(c["data"][qrow["path"]]);mutation(value);raw=B.encode(value)
  c["data"][qrow["path"]]=raw;c["query_row"]=dict(path=qrow["path"],**B.pin(raw))
 def edit_seven(c,mutation):edit_document(c,lambda x:mutation(x["original_seven_directory_binding"]))
 expected_messages={
  "$QUERY_READ":"entire pinned read "+qrow["path"],
  "$REQUEST_READ":"entire pinned read "+request_path,
  "$COPY_READ":"entire pinned read "+copy_path,
  "$UNKNOWN_UNPINNED":"every original unpinned-argument read resolves to exactly one complete frozen row "+copy_path+".unknown",
  "$COPY_UNPINNED":"every original unpinned-argument read resolves to exactly one complete frozen row "+copy_path}
 cases=[["missing_explicit_AI_binding","c[\"E\"].ai_aliases=None","complete fixed AI binding before seven input copy"],["missing_one_alias","c[\"E\"].ai_aliases.pop(next(iter(c[\"E\"].ai_aliases)))","complete fixed AI binding before seven input copy"],["changed_settings_hash","c[\"io\"].settings_row[\"sha256\"]=\"0\"*64","complete fixed AI binding before seven input copy"],["changed_settings_path","c[\"io\"].settings_row[\"path\"]+=\".untrusted\"","complete fixed AI binding before seven input copy"],["wrong_stage_root","c[\"io\"].stage_root=Path(str(c[\"io\"].stage_root)+\".other\")","complete fixed AI binding before seven input copy"],["wrong_source_output","c[\"io\"].output_roots=(Path(str(c[\"io\"].output_roots[0])+\".other\"),)","one fixed actual SOURCE output for seven input copy"],["unknown_query_record_location","c[\"query_row\"][\"path\"]+=\".other\"","one fixed actual Query IO record for seven input copy"],["relative_query_record_location","c[\"query_row\"][\"path\"]=\"AI_QUERY_IO.json\"","entire normalized immutable file identity"],["boolean_query_record_bytes","c[\"query_row\"][\"bytes\"]=True","entire normalized immutable file identity"],["malformed_query_record_hash","c[\"query_row\"][\"sha256\"]=\"z\"*64","entire normalized immutable file identity"],["changed_query_record_bytes","c[\"query_row\"][\"bytes\"]+=1","$QUERY_READ"],["changed_query_record_hash","c[\"query_row\"][\"sha256\"]=\"0\"*64","$QUERY_READ"],["wrong_query_schema","edit_document(c,lambda x:x.__setitem__(\"schema\",\"unknown.seven-record\"))","complete original Query IO declaration for seven input copy"],["wrong_query_status","edit_document(c,lambda x:x.__setitem__(\"status\",\"FAIL\"))","complete original Query IO declaration for seven input copy"],["invented_query_qualification","edit_document(c,lambda x:x.__setitem__(\"full_SOURCE_admission\",\"PASS\"))","complete original Query IO declaration for seven input copy"],["missing_seven_declaration","edit_document(c,lambda x:x.pop(\"original_seven_directory_binding\"))","fixed whole actual request and original seven model locators"],["wrong_seven_schema","edit_seven(c,lambda x:x.__setitem__(\"schema\",\"unknown.seven-binding\"))","fixed whole actual request and original seven model locators"],["wrong_declared_request_path","edit_seven(c,lambda x:x[\"actual_request\"].__setitem__(\"path\",x[\"actual_request\"][\"path\"]+\".other\"))","fixed whole actual request and original seven model locators"],["relative_declared_request_path","edit_seven(c,lambda x:x[\"actual_request\"].__setitem__(\"path\",\"SEVEN_MODEL_INPUTS.json\"))","entire normalized immutable file identity"],["wrong_declared_request_bytes","edit_seven(c,lambda x:x[\"actual_request\"].__setitem__(\"bytes\",18866))","fixed whole actual request and original seven model locators"],["wrong_declared_request_hash","edit_seven(c,lambda x:x[\"actual_request\"].__setitem__(\"sha256\",\"0\"*64))","fixed whole actual request and original seven model locators"],["extra_declared_request_identity_field","edit_seven(c,lambda x:x[\"actual_request\"].__setitem__(\"untrusted\",True))","fixed whole actual request and original seven model locators"],["wrong_original_model_path","edit_seven(c,lambda x:x[\"actual_model\"].__setitem__(\"path\",x[\"actual_model\"][\"path\"]+\".other\"))","fixed whole actual request and original seven model locators"],["wrong_original_model_bytes","edit_seven(c,lambda x:x[\"actual_model\"].__setitem__(\"bytes\",12346))","fixed whole actual request and original seven model locators"],["wrong_original_model_hash","edit_seven(c,lambda x:x[\"actual_model\"].__setitem__(\"sha256\",\"0\"*64))","fixed whole actual request and original seven model locators"],["extra_original_model_identity_field","edit_seven(c,lambda x:x[\"actual_model\"].__setitem__(\"untrusted\",True))","fixed whole actual request and original seven model locators"],["missing_original_invocation","edit_seven(c,lambda x:x.__setitem__(\"invocation\",None))","fixed whole actual request and original seven model locators"],["wrong_original_invocation_output","edit_seven(c,lambda x:x[\"invocation\"].__setitem__(\"output\",x[\"invocation\"][\"output\"]+\".other\"))","fixed whole actual request and original seven model locators"],["changed_declared_input_bytes","c[\"data\"][request_path]+=b\" \"","$REQUEST_READ"],["truncated_declared_input_bytes","c[\"data\"][request_path]=c[\"data\"][request_path][:-1]","$REQUEST_READ"],["empty_declared_input_bytes","c[\"data\"][request_path]=b\"\"","$REQUEST_READ"],["changed_derived_copy_bytes","c[\"data\"][copy_path]+=b\" \"","$COPY_READ"],["truncated_derived_copy_bytes","c[\"data\"][copy_path]=c[\"data\"][copy_path][:-1]","$COPY_READ"],["empty_derived_copy_bytes","c[\"data\"][copy_path]=b\"\"","$COPY_READ"],["missing_derived_copy","c[\"data\"].pop(copy_path)","controlled absent derived seven input copy","FileNotFoundError"],["conflicting_existing_copy_version","c[\"E\"].note(dict(target,sha256=\"0\"*64))","no conflicting frozen version of derived seven input copy"],["conflicting_second_copy_version","c[\"E\"].note(target);c[\"E\"].note(dict(target,sha256=\"0\"*64))","no conflicting frozen version of derived seven input copy"],["conflicting_copy_size","c[\"E\"].note(dict(target,bytes=18866))","no conflicting frozen version of derived seven input copy"],["unknown_derived_read_not_inferred","c[\"action\"]=lambda:c[\"E\"].fread(copy_path+\".unknown\")","$UNKNOWN_UNPINNED"],["old_unregistered_copy_still_refused","c[\"action\"]=lambda:c[\"E\"].fread(copy_path)","$COPY_UNPINNED"]]
 need(len(cases)==40 and len({case[0]for case in cases})==40,"entire declared derived-copy negative population")
 negatives=[]
 for case in cases:
  name,mutation,message=case[:3];error_type=case[3]if len(case)==4 else"ValueError"
  c=fresh();scope={"Path":Path,"edit_document":edit_document,"edit_seven":edit_seven,
        "request_path":request_path,"copy_path":copy_path,"target":target,"dict":dict,"next":next,"iter":iter,"c":c}
  exec(compile(mutation,"<explicit-seven-copy-test:"+name+">","exec"),scope,scope)
  expected=expected_messages.get(message,message)
  try:c["action"]()
  except (ValueError,AssertionError,FileNotFoundError)as error:
   need(type(error).__name__==error_type and str(error)==expected,"exact intended derived-copy rejection "+name+": "+type(error).__name__+": "+str(error))
   changes=[]
   for p in originals:
    after=c["data"].get(p)
    if after!=originals[p]:changes.append(dict(path=p,before=dict(**B.pin(originals[p]),whole_utf8=originals[p].decode()),
      after=None if after is None else dict(**B.pin(after),whole_utf8=after.decode())))
   negatives.append(dict(name=name,mutation_source=mutation,error_type=error_type,expected_message=expected,
     actual_message=str(error),entire_read_rows=c["reads"],complete_changed_inputs=changes,
     query_argument=c["query_row"],all_changes_are_injected_only=True))
  else:raise AssertionError("invalid derived copy accepted "+name)
 for p,r in rows.items():need(read(r)==originals[p],"all complete actual seven artifacts finally unchanged")
 need(len(positive)==4 and len(negatives)==40,"whole original regression and new exact-copy controls")
 return dict(schema="r47.original32.exact-seven-copy-controls.v1",
  status="PASS_EXACT_EXISTING_SEVEN_COPY_CONTROLS_ONLY",
  positive_count=4,negative_count=40,positive=positive,negative=negatives,
  all_actual_five_files_fully_read_before_and_after=True,actual_existing_copy=target,
  original_AIIO_callable_replayed_twice=True,original_missing_copy_failure_reproduced=True,
  original_fread_guard_unchanged=True,logical_actual_aliases_unmodified=True,
  no_binder_verify_or_source_or_model_execution=True,full_SOURCE_admission=None)
