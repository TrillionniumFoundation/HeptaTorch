"""Exact current4470-to-prior4461 Owner relation; every original field remains compared."""
import copy,hashlib,json,re
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pointer(v,path):
 for k in path.split("/")[1:]:
  k=k.replace("~1","/").replace("~0","~");v=v[int(k)]if type(v)is list else v[k]
 return v
def replace_at(v,row,reverse=False):
 path=row["path"];parts=path.split("/");parent=pointer(v,"/".join(parts[:-1]));key=parts[-1].replace("~1","/").replace("~0","~")
 kind=row["kind"];before=row.get("after")if reverse else row.get("before");after=row.get("before")if reverse else row.get("after")
 if reverse:kind={"added":"removed","removed":"added","changed":"changed"}[kind]
 if type(parent)is list:
  need(kind=="changed"and key.isdecimal(),"only complete indexed value replacement");i=int(key);need(parent[i]==before,"exact list preimage");parent[i]=copy.deepcopy(after)
 else:
  need(type(parent)is dict,"exact object pointer")
  if kind=="added":need(key not in parent,"exact absent field");parent[key]=copy.deepcopy(after)
  elif kind=="removed":need(key in parent and parent[key]==before,"exact removed field preimage");del parent[key]
  else:need(kind=="changed"and key in parent and parent[key]==before,"exact changed field preimage");parent[key]=copy.deepcopy(after)
def differences(a,b,path=""):
 rows=[]
 if type(a)is dict and type(b)is dict:
  for k in sorted(set(a)|set(b)):
   need(type(k)is str and "/"not in k and "~"not in k,"ordinary exact result key")
   if k not in a:rows.append(dict(path=path+"/"+k,kind="added",after=b[k]))
   elif k not in b:rows.append(dict(path=path+"/"+k,kind="removed",before=a[k]))
   else:rows.extend(differences(a[k],b[k],path+"/"+k))
 elif type(a)is list and type(b)is list and len(a)==len(b):
  for i,(x,y)in enumerate(zip(a,b)):rows.extend(differences(x,y,path+"/"+str(i)))
 elif type(a)is not type(b)or a!=b:rows.append(dict(path=path,kind="changed",before=a,after=b))
 return rows
def called_edges(definitions):
 return {n:set(re.findall(r'\{"function":"([^"]+)"\}',b.decode()))for n,b in definitions.items()}
def path_to(starts,target,edges,called):
 pending=[(n,[n])for n in sorted(starts)];seen=set()
 while pending:
  n,path=pending.pop(0)
  if n in seen:continue
  seen.add(n)
  if n==target:return path
  for child in sorted(edges.get(n,set())):
   if child in called and child not in seen:pending.append((child,path+[child]))
 return None
def verify(current,expected_current_raw,old_raw,difference_raw,union_raw,old_spec_raw,old_definitions,current_definitions):
 expected=json.loads(expected_current_raw);old=json.loads(old_raw);relation=json.loads(difference_raw);union=json.loads(union_raw);old_spec=json.loads(old_spec_raw)
 current_raw=enc(current)
 need(current_raw==expected_current_raw,"entire fresh original Owner result equals the independent exact-input complete observation")
 need(enc(expected)==expected_current_raw and enc(old)==old_raw,"complete canonical old/current Owner results")
 need(expected["status"]==old["status"]=="PASS_TRACKED_COMPLEX_OWNER_MODEL_DRAFT","both complete original population predicates")
 need(expected["runtime"]==old["runtime"]==ident(union["parent_runtime"])==ident(old_spec["parent_runtime"]),"one original4456 baseline")
 need(expected["spec"]==pin(union_raw)and old["spec"]==pin(old_spec_raw),"both complete exact Owner specifications")
 need(len(old_definitions)==4461 and len(current_definitions)==4470 and set(old_definitions)<=set(current_definitions),"complete actual old/current semantic definitions")
 need(len(union["functions"])==130 and len(union["new_helpers"])==14 and len(old_spec["functions"])==70 and len(old_spec["new_helpers"])==5,"all original and current source rows retained")
 for n,row in old_spec["functions"].items():
  need(n in union["functions"]and union["functions"][n]["before"]==row["before"]and union["functions"][n]["exact_edits"][:len(row["exact_edits"])]==row["exact_edits"],"all prior70 whole edit prefixes retained in current130")
 need(set(old_spec["new_helpers"])<=set(union["new_helpers"]),"all prior5 helpers retained in current14")
 for spec,result,definitions in((old_spec,old,old_definitions),(union,expected,current_definitions)):
  wanted={n:dict(before=ident(r["before"]),after=ident(r["after"]),whole_inverse=True)for n,r in spec["functions"].items()}
  need(result["full_function_inverses"]==wanted,"entire actual function inverse table")
  need(result["new_helpers"]=={n:ident(r)for n,r in spec["new_helpers"].items()},"entire actual new-helper table")
  for n,r in spec["functions"].items():need(r["after"]["text"].encode()==definitions[n],"every spec after is complete actual semantic body")
  for n,r in spec["new_helpers"].items():need(r["text"].encode()==definitions[n],"every fresh helper is complete actual semantic body")
  for n,r in result["complete_real_helpers"].items():need(n in definitions and r["whole_utf8"].encode()==definitions[n]and ident(r)==pin(definitions[n]),"every actual called helper whole source body")
 rows=differences(old,expected)
 need(rows==relation["differences"]and len(rows)==633 and relation["all_fields_recursively_compared"]is True and relation["only_json_integer_key_serialization_normalized"]is True,"all633 exact recorded before/after differences")
 need(relation["old"]["decoded"]==pin(old_raw)and relation["new"]["decoded"]==pin(expected_current_raw),"complete original observation references")
 counts=dict(source=0,calls=0,steps=0);counter_rows=[];source_rows=[];changed={n for n in current_definitions if n not in old_definitions or current_definitions[n]!=old_definitions[n]}
 old_edges=called_edges(old_definitions);new_edges=called_edges(current_definitions)
 for row in rows:
  path=row["path"]
  if "/calls/"in path:
   counts["calls"]+=1;parent=path.rsplit("/calls/",1)[0];name=path.rsplit("/",1)[1]
   a=pointer(old,parent)["calls"];b=pointer(expected,parent)["calls"]
   need(all(type(x)is int and x>0 for x in a.values())and all(type(x)is int and x>0 for x in b.values()),"complete positive original-VM call counters")
   starts=changed&(set(a)|set(b))
   old_path=path_to(starts&set(a),name,old_edges,set(a));new_path=path_to(starts&set(b),name,new_edges,set(b))
   need(starts and(old_path is not None or new_path is not None),"changed counter has an actual executed changed-source call path "+path)
   counter_rows.append(dict(**row,category="calls",old_complete_calls=a,current_complete_calls=b,old_source_call_path=old_path,current_source_call_path=new_path,source_bodies={n:dict(before=pin(old_definitions[n])if n in old_definitions else None,after=pin(current_definitions[n]))for n in sorted(starts)},no_counter_discarded=True))
  elif path.endswith("/steps"):
   counts["steps"]+=1;parent=path.rsplit("/",1)[0];a=pointer(old,parent);b=pointer(expected,parent)
   need(type(a["steps"])is int and type(b["steps"])is int and a["steps"]>=0 and b["steps"]>=0,"whole original step-bearing states")
   if "calls"in a or "calls"in b:
    need("calls"in a and "calls"in b,"both original complete call tables")
    starts=changed&(set(a["calls"])|set(b["calls"]))
    need(starts,"changed steps execute complete changed source bodies "+path)
    counter_rows.append(dict(**row,category="steps",old_complete_calls=a["calls"],current_complete_calls=b["calls"],delta=b["steps"]-a["steps"],executed_changed_source_bodies={n:dict(before=pin(old_definitions[n])if n in old_definitions else None,after=pin(current_definitions[n]))for n in sorted(starts)},no_step_discarded=True))
   else:
    need(re.fullmatch(r"/view_controls/(0|11|14|15|19|20|21|22|23|24|25|26|27|28|29|30|31|33|34|35)/steps",path)is not None,"exact original twenty step-only view controls")
    need(set(a)==set(b)=={"actual","expected","label","node","steps","target"}and a["target"]==b["target"]=="native_complex_named_view_valid_r47_v1"and b["steps"]==a["steps"]+1,"complete unchanged original step-only schema and exact one-step increment")
    name="native_complex_named_leaf_valid_r47_v1"
    need(pin(old_definitions[name])==dict(bytes=4437,sha256="0392fa75ff09173a8ecc24d583b8f0948158bce80a510a3650140d85a00ab229")and pin(current_definitions[name])==dict(bytes=5013,sha256="6f190769beddf14914ee413516449b6b68a8df2b4ce046061ed219e761c229fc"),"complete before/after inserted complex32 dispatch block")
    need(name in old_edges[a["target"]]and name in new_edges[b["target"]],"same complete view-to-leaf source call")
    counter_rows.append(dict(**row,category="steps",old_complete_step_only_record=a,current_complete_step_only_record=b,delta=1,original_result_has_no_call_table=True,complete_view_source=dict(before=pin(old_definitions[a["target"]]),after=pin(current_definitions[b["target"]])),complete_leaf_source=dict(before=pin(old_definitions[name]),after=pin(current_definitions[name])),reason="Original view controls record steps without call tables. Their exact original complex7/8 leaf path now visits the one cx32_leaf_type dispatch block before the unchanged dense block; the full original state/return predicates and every recorded field remain compared.",no_step_discarded=True))
  else:
   counts["source"]+=1
   need(path.startswith(("/spec/","/full_function_inverses/","/new_helpers/","/complete_real_helpers/")),"all non-source/step/call fields remain exactly identical "+path)
   source_rows.append(row)
 need(counts==dict(source=134,calls=474,steps=25),"exact complete current633 categories")
 forward=copy.deepcopy(old)
 for row in rows:replace_at(forward,row)
 need(enc(forward)==expected_current_raw,"complete original result forward transformation")
 inverse=copy.deepcopy(expected)
 for row in reversed(rows):replace_at(inverse,row,True)
 need(enc(inverse)==old_raw,"complete current result inverse transformation")
 need(expected["readonly_controls"][24]["calls"].get("normalization_cast_complex32_leaf_r47_v1",0)>0,"the original population actually executes the new complex32 helper")
 proof=dict(schema="r54.c8fd.complete-original-owner-current130-to-prior70-relation.v1",original_complete_model=pin(old_raw),current_complete_model=pin(expected_current_raw),current_actual_fresh_model=pin(current_raw),old_spec=pin(old_spec_raw),current_spec=pin(union_raw),source_metadata_changes=source_rows,individual_call_and_step_relations=counter_rows,all633_complete_forward_inverse=True,counts=counts,all_other_functional_error_memory_lifetime_fields_identical=True,all_counter_fields_retained=True,all_current_called_bodies_bound_to_actual_semantic_runtime=True,original_full_model_reexecuted_required=True,SOURCE_qualification=None,native_qualification=None)
 return old,proof
