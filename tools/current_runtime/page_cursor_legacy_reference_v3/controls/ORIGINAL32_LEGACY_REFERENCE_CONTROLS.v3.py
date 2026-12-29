"""Complete fixed legacy metadata controls; no SOURCE/model/binding execution.
The five original document bytes come from the complete445/275 census.
The original small-archive five positives and36 negatives are called separately
without modifying their verifier. All physical reads belong to the strict caller.
"""
import copy
def verify(B,fixtures):
 need=B.need
 need(fixtures["schema"]=="r47.original32.complete-legacy-metadata-original-fixtures.v1"
      and fixtures["complete_legacy_file_count"]==445 and fixtures["complete_legacy_JSON_count"]==275
      and fixtures["relative_reference_count"]==371,"complete original census fixture scope")
 documents={d["name"]:d for d in fixtures["all_original_invalid_documents"]}
 need(len(documents)==5,"all five original relative-reference documents")
 names=("CONTROL_POPULATION_MAP.json","model_records/controls/MANIFEST.json",
        "query_core/ACTUAL_NAMED_CASES.json","semantic_core/ACTUAL_NAMED_CASES.json")
 counts=(349,11,4,4)
 positive=[];negative=[];delegations=[]
 fixed_need="entire fixed original legacy metadata document"
 location_need="one fixed original legacy metadata location"
 alias_need="same certified actual legacy metadata alias identity"
 original_need="entire normalized immutable file identity"
 def no_read(row):raise AssertionError("metadata method must not read referenced files")
 def evidence(d,alias=False):
  E=B.Evidence(no_read)
  if alias:E.ai_aliases={d["logical"]["path"]:dict(logical=copy.deepcopy(d["logical"]),actual=copy.deepcopy(d["actual"]))}
  return E
 def node(document,pointer):
  parts=pointer.split("/")[1:];v=document
  for part in parts:
   key=part.replace("~1","/").replace("~0","~")
   v=v[int(key)]if type(v)is list else v[key]
  return v
 def independent_expected(d):
  raw=d["whole_original_utf8"].encode();value=B.parse(raw);projected=B.parse(raw)
  for item in d["invalid_reference_rows"]:
   declared=node(value,item["pointer"]);after=node(projected,item["pointer"])
   need(declared==item["whole_row"],"original census pointer equals complete original declaration")
   if d["name"]=="CONTROL_POPULATION_MAP.json":base=B.LEGACY_REFERENCE_ROOT
   elif d["name"]=="model_records/controls/MANIFEST.json":base=B.LEGACY_REFERENCE_ROOT+"/model_records/controls"
   else:base=value["owner_index"]["path"].rsplit("/",1)[0]
   after["path"]=base+"/"+declared["path"]
  catalog={}
  def walk(v):
   if type(v)is dict:
    if {"path","bytes","sha256"}<=set(v):
     row=B.full(v);catalog.setdefault(row["path"],{})[(row["bytes"],row["sha256"])]=row
    for child in v.values():walk(child)
   elif type(v)is list:
    for child in v:walk(child)
  walk(projected)
  return raw,value,projected,catalog
 def check(d,E,record):
  raw,value,expected,catalog=independent_expected(d)
  need(set(record)=={"kind","role","original","whole_actual_row","original_utf8","normalized_document",
       "complete_member_relations","complete_document_inverse","all_original_metadata_retained",
       "actual_referenced_files_read","current_file_identity_inferred","qualification_transferred"},
       "entire declared method proof fields")
  need(record["kind"]=="fixed_legacy_rooted_metadata"and record["role"]==d["name"]
       and record["original"]==d["logical"]and record["whole_actual_row"]in(d["logical"],d["actual"])
       and record["original_utf8"].encode()==raw and record["normalized_document"]==expected
       and E.catalog==catalog,"whole document projection and independent recursive catalog")
  need(record["complete_document_inverse"]is True and record["all_original_metadata_retained"]is True
       and all(record[key]is False for key in("actual_referenced_files_read","current_file_identity_inferred","qualification_transferred")),
       "metadata-only scope without authority transfer")
  restored=B.parse(B.encode(record["normalized_document"]))
  need(len(record["complete_member_relations"])==len(d["invalid_reference_rows"]),"all original relative rows retained")
  for declared,relation in zip(d["invalid_reference_rows"],record["complete_member_relations"]):
   need(relation["pointer"]==declared["pointer"]and relation["declared"]==declared["whole_row"]
        and relation["absolute_metadata"]==node(expected,declared["pointer"])
        and relation["interpretation"]=="declared_historical_metadata_only"
        and relation["actual_file_read"]is False,"each whole original relative metadata relation")
   node(restored,declared["pointer"])["path"]=declared["whole_row"]["path"]
  need(B.encode(restored)==B.encode(value),"complete all-field independent inverse")
  return dict(role=d["name"],relation=record,catalog_rows=sum(len(v)for v in catalog.values()))
 def reject(name,call,expected_error,fixture):
  try:call()
  except ValueError as error:
   need(str(error)==expected_error,"exact expected legacy reference refusal "+name)
   negative.append(dict(name=name,error_type=type(error).__name__,error=str(error),fixture=fixture));return
  raise AssertionError("legacy metadata negative accepted: "+name)
 for name,count in zip(names,counts):
  d=documents[name];raw,value,expected,catalog=independent_expected(d)
  need(B.pin(raw)==B.ident(d["logical"])==B.ident(d["actual"])
       and len(d["invalid_reference_rows"])==count,"entire real legacy fixture "+name)
  for alias,row in((False,d["logical"]),(True,d["actual"])):
   E=evidence(d,alias);record=E.document_references(row,raw)
   positive.append(dict(name=name+(":actual"if alias else":logical"),result=check(d,E,record)))
  E=evidence(d,True);calls=[]
  def read_fixture(row,d=d,raw=raw,calls=calls):
   need(row==d["actual"],"whole exact actual delegation");calls.append(copy.deepcopy(row));return raw
  E.read=read_fixture
  need(E.complete(d["logical"])==raw and E.final()==[d["logical"]]and len(calls)==2
       and E.observed=={d["logical"]["path"]:d["logical"]},"whole complete and final read mechanics")
  positive.append(dict(name=name+":complete_and_final",calls=calls,read_calls=E.calls,
                       referenced_files_read=False));delegations.extend(calls)
  reject(name+":original_recursive_failure",lambda d=d,value=value:evidence(d).references(value),
         original_need,dict(original_document=B.pin(raw)))
  for field,changed in(("bytes",d["logical"]["bytes"]+1),("sha256","0"*64)):
   row=dict(d["logical"]);row[field]=changed
   reject(name+":known_row_"+field,lambda d=d,row=row,raw=raw:evidence(d).document_references(row,raw),
          fixed_need,dict(row=row))
  unknown=dict(d["logical"],path=d["logical"]["path"]+".undeclared")
  reject(name+":unknown_location",lambda d=d,unknown=unknown,raw=raw:evidence(d).document_references(unknown,raw),
         location_need,dict(row=unknown))
  reject(name+":actual_without_certified_alias",lambda d=d,raw=raw:evidence(d).document_references(d["actual"],raw),
         location_need,dict(row=d["actual"]))
  for side in("logical","actual"):
   E=evidence(d,True);E.ai_aliases[d["logical"]["path"]][side]["sha256"]="0"*64
   reject(name+":changed_alias_"+side,lambda E=E,d=d,raw=raw:E.document_references(d["logical"],raw),
          alias_need,dict(aliases=copy.deepcopy(E.ai_aliases)))
  for suffix,changed_raw in(("whitespace",raw+b" "),("unknown_field",B.encode(dict(value,unexpected=True)))):
   row=dict(d["logical"],**B.pin(changed_raw))
   reject(name+":"+suffix,lambda d=d,row=row,changed_raw=changed_raw:evidence(d).document_references(row,changed_raw),
          fixed_need,dict(row=row,mutation=suffix))
  first=next(iter(value));duplicate=raw.rstrip()[:-1]+b", "+B.encode(first).strip()+b": null}\n"
  reject(name+":duplicate_key",lambda d=d,duplicate=duplicate:evidence(d).document_references(d["logical"],duplicate),
         "duplicate record key "+first,dict(whole_utf8=duplicate.decode()))
  selected=sorted(set((0,count//2,count-1)))
  if count==4:selected=list(range(count))
  for index in selected:
   pointer=d["invalid_reference_rows"][index]["pointer"]
   for field in("path","bytes","sha256"):
    mutated=B.parse(raw);member=node(mutated,pointer);old=copy.deepcopy(member)
    member[field]=member[field]+".changed"if field=="path"else member[field]+1 if field=="bytes"else"0"*64
    changed_raw=B.encode(mutated);row=dict(d["logical"],**B.pin(changed_raw))
    reject(name+":member:"+str(index)+":"+field,
           lambda d=d,row=row,changed_raw=changed_raw:evidence(d).document_references(row,changed_raw),fixed_need,
           dict(pointer=pointer,before=old,after=copy.deepcopy(member),changed_document=B.pin(changed_raw)))
  wrong_base=dict(d["logical"],path="/tmp/undeclared-base"+d["logical"]["path"])
  reject(name+":wrong_logical_base",lambda d=d,wrong_base=wrong_base,raw=raw:evidence(d).document_references(wrong_base,raw),
         location_need,dict(row=wrong_base))
  if name=="CONTROL_POPULATION_MAP.json":
   mutations=[
    ("missing_original186",lambda x:x["original186"].pop(next(iter(x["original186"])))),
    ("extra_original186",lambda x:x["original186"].update(undeclared=copy.deepcopy(next(iter(x["original186"].values()))))),
    ("missing_query163",lambda x:x["original163query"].pop(next(iter(x["original163query"])))),
    ("extra_query163",lambda x:x["original163query"].update(undeclared=copy.deepcopy(next(iter(x["original163query"].values()))))),
    ("changed_population_schema",lambda x:x.update(schema="undeclared")),
    ("changed_population_closure_fact",lambda x:x.update(original_component28_closed=False))]
  elif name=="model_records/controls/MANIFEST.json":
   mutations=[
    ("missing_model_member",lambda x:x["files"].pop()),
    ("extra_model_member",lambda x:x["files"].append(copy.deepcopy(x["files"][0]))),
    ("changed_expected_members",lambda x:x["expected_members"].append("undeclared")),
    ("wrong_model_member_base",lambda x:x["files"][0].update(path="undeclared/"+x["files"][0]["path"]))]
  else:
   mutations=[
    ("missing_named_case",lambda x:x["cases"].pop()),
    ("extra_named_case",lambda x:x["cases"].append(copy.deepcopy(x["cases"][0]))),
    ("wrong_census_owner_base",lambda x:x["owner_index"].update(path="/tmp/undeclared/index.json")),
    ("changed_embedded_census_bytes",lambda x:x["cases"][0]["census"].update(whole_utf8=x["cases"][0]["census"]["whole_utf8"]+" ")),
    ("changed_embedded_census_identity",lambda x:x["cases"][0]["census"]["identity"].update(sha256="0"*64)),
    ("census_parent_escape",lambda x:x["cases"][0]["original_index_row"]["census"].update(path="../undeclared.json"))]
  for suffix,mutate in mutations:
   changed=B.parse(raw);mutate(changed);changed_raw=B.encode(changed);row=dict(d["logical"],**B.pin(changed_raw))
   reject(name+":"+suffix,lambda d=d,row=row,changed_raw=changed_raw:evidence(d).document_references(row,changed_raw),
          fixed_need,dict(mutation=suffix,row=row,original_document=B.pin(raw)))
  unrecognized=B.encode(value);unknown=dict(path=d["logical"]["path"]+".reencoded",**B.pin(unrecognized))
  error=location_need if value.get("schema")is not None or B.pin(unrecognized)==B.pin(raw)else original_need
  reject(name+":undeclared_reencoded_document",lambda d=d,unknown=unknown,unrecognized=unrecognized:evidence(d).document_references(unknown,unrecognized),
         error,dict(row=unknown))
 population=documents[names[0]];E=evidence(population);raw=population["whole_original_utf8"].encode()
 E.document_references(population["logical"],raw)
 path=B.LEGACY_REFERENCE_ROOT+"/FULL_SEMANTIC_CONTRACT.json"
 historical=dict(path=path,bytes=2986,sha256="efe7b2ebc4aeb92e21652018cf2de6ffead64abc64c84b94c45fc558d4552ca0")
 current=dict(path=path,bytes=4274,sha256="67a5260b02acacbd144a32d767d1011b7f84bcc32167f2d8161b6b854ff9c0d8")
 need(E.catalog[path]=={(historical["bytes"],historical["sha256"]):historical},"old full contract remains historical metadata")
 E.note(current);need(len(E.catalog[path])==2,"historical and actual identities remain distinct")
 positive.append(dict(name="historical_same_path_version_is_preserved_as_distinct_metadata",historical=historical,current=current))
 reject("ambiguous_historical_path_stays_rejected",lambda:E.fread(path),
        "every original unpinned-argument read resolves to exactly one complete frozen row "+path,
        dict(historical=historical,current=current))
 need(len(positive)==13 and len(negative)==113 and len(delegations)==8,"entire new legacy controls population")
 return dict(schema="r47.original32.complete-legacy-reference-method-controls.v3",
  status="PASS_COMPLETE_LEGACY_REFERENCE_METHOD_CONTROLS_ONLY",positive_count=len(positive),negative_count=len(negative),
  positive=positive,negative=negative,complete_real_fixture_count=5,complete_new_relative_rows=368,
  all_declared_historical_versions_retained=True,complete_all_field_inverses=True,
  aliases_are_explicit_method_fixtures=True,full1046_alias_binding_tested_by_this_function=False,
  SOURCE_executed=False,binder_verify_executed=False,collector_executed=False,original32_executed=False,
  full_SOURCE_admission=None)
