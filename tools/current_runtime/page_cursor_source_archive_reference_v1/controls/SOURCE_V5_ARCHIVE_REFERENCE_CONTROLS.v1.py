"""Read-only method controls for one fixed archive's declared pending metadata.
These fixtures do not execute SOURCE, any model, the full binder, or original32.
The actual archive bytes and real physical row are supplied by the strict caller.
"""
import copy
def verify(B,raw,actual):
 need=B.need;logical=dict(B.SMALL_ARCHIVE_HANDOFF);value=B.parse(raw)
 need(B.pin(raw)==B.ident(logical)and raw==B.SMALL_ARCHIVE_HANDOFF_UTF8.encode()
      and B.ident(actual)==B.ident(logical)and actual["path"]!=logical["path"],"whole actual classification fixture")
 original_need="entire normalized immutable file identity"
 fixed_need="entire fixed original small archive handoff"
 location_need="one fixed original small-archive metadata location"
 alias_need="same actual small-archive alias identity"
 expected=[dict(member,path=value["original_root"]+"/"+member["path"])for member in value["pending_full_proofs"]]
 positive=[];negative=[];delegations=[]
 def no_read(row):raise AssertionError("reference-only fixture cannot read a file")
 def evidence(alias=False):
  E=B.Evidence(no_read)
  if alias:E.ai_aliases={logical["path"]:dict(logical=dict(logical),actual=dict(actual))}
  return E
 def check_projection(E,record):
  need(record["kind"]=="fixed_archive_rooted_pending_metadata"
       and record["complete_document_inverse"]is True and record["qualification_transferred"]is False
       and len(record["complete_member_relations"])==3,"complete explicit metadata classification")
  projected=copy.deepcopy(value);projected["pending_full_proofs"]=expected
  need(record["normalized_document"]==projected and record["original_utf8"].encode()==raw,"entire document and original bytes retained")
  need(set(E.catalog)=={r["path"]for r in expected},"exact three catalog entries")
  for index,(declared,target,relation)in enumerate(zip(value["pending_full_proofs"],expected,record["complete_member_relations"])):
   need(E.catalog[target["path"]]=={(target["bytes"],target["sha256"]):B.full(target)}
        and relation==dict(pointer="/pending_full_proofs/"+str(index),declared=declared,absolute_metadata=target,
                          base=value["original_root"],interpretation="declared_pending_metadata_only",actual_file_read=False),
        "every complete pending metadata member")
  return record
 E=evidence();r=check_projection(E,E.document_references(logical,raw));positive.append(dict(name="exact_logical_archive_full_three_member_inverse",result=r))
 E=evidence(True);r=check_projection(E,E.document_references(actual,raw));positive.append(dict(name="certified_actual_alias_fixture_full_three_member_inverse",result=r,alias_fixture_only=True))
 plain=dict(schema="ordinary-metadata-fixture",member=logical,literals=["unchanged"])
 E=evidence();r=E.document_references(dict(path=actual["path"]+".ordinary",**B.pin(B.encode(plain))),B.encode(plain))
 need(r==dict(kind="ordinary_absolute_references")and E.catalog=={logical["path"]:{(logical["bytes"],logical["sha256"]):logical}},"original absolute metadata behavior")
 positive.append(dict(name="ordinary_complete_absolute_reference",result=r))
 E=evidence();r=E.document_references(dict(path=actual["path"]+".empty",**B.pin(b"{}\n")),b"{}\n")
 need(r==dict(kind="ordinary_absolute_references")and E.catalog=={},"ordinary JSON without file rows")
 positive.append(dict(name="ordinary_nonreference_JSON",result=r))
 E=evidence(True)
 def fixture_read(row):
  need(row==actual,"fixture complete delegates its exact actual row");delegations.append(dict(row));return raw
 E.read=fixture_read
 need(E.complete(logical)==raw and E.final()==[logical]and len(delegations)==2
      and E.observed=={logical["path"]:logical}and len(E.catalog)==4,"actual complete/final path retains original pinned reads")
 need(set(E.catalog)=={logical["path"]}|{r["path"]for r in expected},"complete only reads declared handoff, not pending proofs")
 positive.append(dict(name="complete_and_final_real_bytes_fixture",delegate_calls=delegations,complete_read_calls=E.calls,pending_proof_files_read=False))
 def reject(name,call,expected_error,fixture):
  try:call()
  except ValueError as error:
   need(str(error)==expected_error,"exact expected classification refusal "+name)
   negative.append(dict(name=name,error_type=type(error).__name__,error=str(error),fixture=fixture));return
  raise AssertionError("classification negative accepted: "+name)
 reject("original_recursive_reference_failure",lambda:evidence().references(value),original_need,dict(original_whole_utf8=raw.decode()))
 for name,row in(("known_row_wrong_bytes",dict(logical,bytes=logical["bytes"]+1)),("known_row_wrong_sha",dict(logical,sha256="0"*64))):
  reject(name,lambda row=row:evidence().document_references(row,raw),fixed_need,dict(row=row,raw_sha256=B.pin(raw)["sha256"]))
 unknown=dict(logical,path=logical["path"]+".unrecognized")
 reject("unknown_same_schema_location",lambda:evidence().document_references(unknown,raw),location_need,dict(row=unknown))
 reject("actual_location_without_certified_alias",lambda:evidence().document_references(actual,raw),location_need,dict(row=actual))
 for name,side in(("changed_alias_logical_pin","logical"),("changed_alias_actual_pin","actual")):
  E=evidence(True);E.ai_aliases[logical["path"]][side]["sha256"]="0"*64
  fixture=copy.deepcopy(E.ai_aliases)
  reject(name,lambda E=E:E.document_references(logical,raw),alias_need,dict(aliases=fixture))
 mutations=[
  ("pending_duplicate",lambda x:x["pending_full_proofs"].append(copy.deepcopy(x["pending_full_proofs"][0]))),
  ("pending_reordered",lambda x:x["pending_full_proofs"].reverse()),
  ("pending_missing",lambda x:x["pending_full_proofs"].pop()),
  ("pending_absolute",lambda x:x["pending_full_proofs"][0].update(path="/tmp/undeclared")),
  ("pending_parent_escape",lambda x:x["pending_full_proofs"][0].update(path="../undeclared")),
  ("pending_boolean_bytes",lambda x:x["pending_full_proofs"][0].update(bytes=True)),
  ("pending_changed_sha",lambda x:x["pending_full_proofs"][0].update(sha256="0"*64)),
  ("pending_decoded_changed",lambda x:x["pending_full_proofs"][2]["decoded"].update(bytes=1)),
  ("changed_declared_root",lambda x:x.update(original_root="/tmp/undeclared-root")),
  ("unknown_archive_field",lambda x:x.update(unexpected=True)),
  ("changed_archive_schema",lambda x:x.update(schema="unknown")),
  ("false_completed_proof_claim",lambda x:x.update(full_proofs_in_this_archive=True))]
 for index in range(3):
  for field in("path","bytes","sha256"):
   def mutate_member(x,index=index,field=field):
    row=x["pending_full_proofs"][index]
    row[field]=row[field]+".changed"if field=="path"else row[field]+1 if field=="bytes"else"0"*64
   mutations.append(("pending_member_"+str(index)+"_"+field,mutate_member))
 for name,mutate in mutations:
  changed=copy.deepcopy(value);mutate(changed);changed_raw=B.encode(changed);row=dict(logical,**B.pin(changed_raw))
  reject(name,lambda row=row,changed_raw=changed_raw:evidence().document_references(row,changed_raw),fixed_need,
         dict(row=row,whole_utf8=changed_raw.decode(),actual_input_modified=False))
 bad_members=[
  ("ordinary_unknown_relative_path",dict(logical,path="relative/unknown.json")),
  ("ordinary_absolute_parent_escape",dict(logical,path="/tmp/../unknown.json")),
  ("ordinary_boolean_byte_count",dict(logical,bytes=True)),
  ("ordinary_uppercase_hash",dict(logical,sha256="A"*64)),
  ("ordinary_short_hash",dict(logical,sha256="0")),
  ("ordinary_nonstring_path",dict(logical,path=17))]
 for name,member in bad_members:
  doc=B.encode(dict(member=member));row=dict(path=actual["path"]+".ordinary-negative",**B.pin(doc))
  reject(name,lambda row=row,doc=doc:evidence().document_references(row,doc),original_need,dict(row=row,whole_utf8=doc.decode()))
 duplicate=raw.rstrip()[:-1]+b', "schema": "duplicate"}\n'
 reject("duplicate_JSON_key",lambda:evidence().document_references(logical,duplicate),"duplicate record key schema",
        dict(row=logical,whole_utf8=duplicate.decode()))
 changed=raw[:-1]+b" "
 reject("same_JSON_different_original_bytes",lambda:evidence().document_references(logical,changed),fixed_need,
        dict(row=logical,whole_utf8=changed.decode()))
 need(len(positive)==5 and len(negative)==36,"complete classification control population")
 return dict(schema="r47.source-v5.fixed-archive-reference-method-controls.v1",status="PASS_FIXED_ARCHIVE_REFERENCE_METHOD_CONTROLS_ONLY",
  positive=positive,negative=negative,positive_count=len(positive),negative_count=len(negative),actual_archive=B.pin(raw),
  original_actual_relative_failure_reproduced=True,original_full_predicate_retained=True,all_three_pending_rows_and_all_fields_retained=True,
  aliases_are_explicit_method_fixtures=True,full1046_alias_binding_tested_by_this_function=False,
  SOURCE_executed=False,binder_verify_executed=False,collector_executed=False,original32_executed=False,full_SOURCE_admission=None)
