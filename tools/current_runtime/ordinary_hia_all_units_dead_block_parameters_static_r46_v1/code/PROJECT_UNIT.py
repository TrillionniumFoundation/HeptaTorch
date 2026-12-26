def project_unit(raw):
 try:
  candidate,plan=T.transform(C,raw);effect=V.verify(C,raw,candidate)
  return candidate,plan,effect
 except ValueError as original_error:
  if not str(original_error).startswith("function SSA redefinition "):raise
 original=M.parse_source(raw,unit=True);prefix=b"hia-asm.v1 hepta.hia.program.v8 isolated_parameter_projection\n"
 edits=[];facts=[];valid_rows=[];held=[];cursor=0;nonfunctions=[];afterparts=[]
 for name,body in original["definitions"].items():
  at=raw.find(body,cursor);assert at>=cursor
  nonfunctions.append(raw[cursor:at]);afterparts.append(raw[cursor:at]);cursor=at+len(body)
  try:C.function(body)
  except ValueError as error:
   if not str(error).startswith("function SSA redefinition "):raise
   held.append(dict(function=name,before=pin(body),after=pin(body),reason=str(error),whole_original_body_unchanged=True))
   afterparts.append(body);continue
  wrapped=prefix+body;changed,p=T.transform(C,wrapped);e=V.verify(C,wrapped,changed)
  assert changed.startswith(prefix)and T.inverse(changed,p)==wrapped
  newbody=changed[len(prefix):];assert C.function(newbody)["header"]==C.function(body)["header"]
  afterparts.append(newbody);facts.extend(p["functions"]);valid_rows.extend(e["functions"])
  for x in p["exact_edits"]:
   assert x["before_offset"]>=len(prefix)
   edits.append(dict(function=name,kind=x["kind"],block=x["block"],
    before_offset=at+x["before_offset"]-len(prefix),before=x["before"],after=x["after"],
    **{k:v for k,v in x.items()if k in("edge_ordinal","target")}))
 nonfunctions.append(raw[cursor:]);afterparts.append(raw[cursor:]);candidate=b"".join(afterparts)
 rebuilt=raw
 for e in sorted(edits,key=lambda x:x["before_offset"],reverse=True):
  a=e["before"].encode();b=e["after"].encode();at=e["before_offset"]
  assert rebuilt[at:at+len(a)]==a;rebuilt=rebuilt[:at]+b+rebuilt[at+len(a):]
 assert rebuilt==candidate
 delta=0
 for e in sorted(edits,key=lambda x:x["before_offset"]):
  e["offset"]=e["before_offset"];e["after_offset"]=e["before_offset"]+delta
  delta+=len(e["after"].encode())-len(e["before"].encode())

 newp=M.parse_source(candidate,unit=True);new_nonfunctions=[];cursor=0
 for name,body in newp["definitions"].items():
  at=candidate.find(body,cursor);assert at>=cursor
  new_nonfunctions.append(candidate[cursor:at]);cursor=at+len(body)
 new_nonfunctions.append(candidate[cursor:])
 assert nonfunctions==new_nonfunctions
 for h in held:assert original["definitions"][h["function"]]==newp["definitions"][h["function"]]
 for k in("imports","signatures","exports","calls","functions","blocks","instructions"):assert newp[k]==original[k],k
 assert len(facts)+len(held)==len(original["definitions"])
 plan=dict(schema="whole-unit-wrapper-projection-with-explicit-original-SSA-holds-v1",
  functions=facts,held_original_functions=held,exact_edits=edits,
  removed_parameters=sum(x["removed_parameters"]for x in facts),
  changed_functions=[x["function"]for x in facts if x["before"]!=x["after"]],
  before=pin(raw),after=pin(candidate),all_operations_preserved=True,entry_parameters_and_function_ABI_preserved=True)
 assert T.inverse(candidate,plan)==raw
 effect=dict(schema="independent-whole-function-projections-and-raw-original-HOLD-v1",
  status="PASS_SUPPORTED_FUNCTION_PROJECTIONS_WITH_EXPLICIT_UNCHANGED_HOLDS",
  before=pin(raw),after=pin(candidate),function_count=len(valid_rows),held_function_count=len(held),
  held_original_functions=held,functions=valid_rows,deleted_parameters=sum(len(b["deleted"])for f in valid_rows for b in f["blocks"]),
  blocks=sum(len(f["blocks"])for f in valid_rows),operation_count=sum(len(b["ordered_operations"])for f in valid_rows for b in f["blocks"]),
  edge_count=sum(len(b["edges"])for f in valid_rows for b in f["blocks"]),
  changed_functions=[f["function"]for f in valid_rows if f["before"]!=f["after"]],
  nonfunction_bytes_equal=True,original_T_and_independent_V_unmodified=True,
  held_bodies_not_counted_as_transform_verification=True,all_u64_inductive_projection_on_supported_functions=True)
 return candidate,plan,effect

