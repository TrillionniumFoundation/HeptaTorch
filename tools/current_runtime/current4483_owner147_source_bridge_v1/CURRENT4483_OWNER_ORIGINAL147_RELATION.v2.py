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

# The entire original130 relation above remains an unchanged source prefix.
ORIGINAL_OWNER130_VERIFY=verify
OWNER134_CHAIN_PINS={
 'original_relation':dict(bytes=10812,sha256='1992482f3994434dd325f9a2daaf2e9463f93771060eebf9ecb8a12830ac77c8'),
 'current134':dict(bytes=3033625,sha256='c1fd7a73457beba787b04168f19328284cf111f95b7e8c127076d1d1536899d4'),
 'previous132':dict(bytes=3032945,sha256='88fc0d30cf4f8139a9b7534c7e5f39d9485000445fd64bed7a4d0df25df1ef32'),
 'previous130':dict(bytes=3032256,sha256='f28786004fa05e5f090e797b230b039dc3c4ba5a5ed0db3cd519d6f6c1c0e63c'),
 'relation134':dict(bytes=132689,sha256='58552697cb447695f07f3b00ff00a24d045cb608072efea4b7265f9988165188'),
 'relation132':dict(bytes=126155,sha256='ba1c7cae4a8b2cdc433a12247f85380533cbe9b094d1522b4ca771b977c87b91'),
 'difference134':dict(bytes=2307,sha256='ed1b84f3a783383011f21c75fd52184cf2fb0a5182950b651a8b3dc9a1ce8bc6'),
 'semantic134':dict(bytes=15727498,sha256='d69640eab3b96bce0aa8ccb3cf5982c297485d90b451de8384590b298fcf4f12'),
 'semantic130':dict(bytes=15728856,sha256='901c73a26cd66327b16b2ca4f32d5ae9879d3f28e977ae5eb28c782777e75998'),
 'union134':dict(bytes=4894889,sha256='d88a7f347054cc752fa92323960d557cc57266cb5adcc9c4fe6e45797006201d'),
 'union130':dict(bytes=4818497,sha256='4e0d8a46df1a40740c6559a3cfd10afd36eaff06434f4aeec4589c3fafd8779a')}
OWNER134_NEW_NAMES=('hardswish_inplace_phase64_r46_v1','rankn_to_copy_command')
OWNER132_NEW_NAMES=('rankn_typed_classify_common_tensor','rankn_typed_classify_layout')

def owner_chain_parse(raw,key):
 need(type(raw)is bytes and pin(raw)==OWNER134_CHAIN_PINS[key],'entire actual Owner bridge input '+key)
 value=json.loads(raw);need(enc(value)==raw,'whole canonical Owner bridge record '+key)
 return value

def owner_chain_source_rows(relation,names):
 rows=relation['exact_two_additional_source_rows']
 need(type(rows)is dict and sorted(rows)==list(names),'exact two whole additional Owner source rows')
 result=[]
 for name in names:
  row=rows[name];need(set(row)=={'before','after','exact_edits'},'entire original Owner source row schema')
  before=row['before']['text'].encode();after=row['after']['text'].encode()
  need(pin(before)==ident(row['before'])and pin(after)==ident(row['after']),'whole Owner source row identities')
  value=before
  for e in row['exact_edits']:
   need(set(e)=={'before','after'},'whole source edit fields')
   a=e['before'].encode();b=e['after'].encode();need(value.count(a)==1,'unique full Owner source forward preimage');value=value.replace(a,b,1)
  need(value==after,'whole added Owner source forward equality')
  for e in reversed(row['exact_edits']):
   a=e['before'].encode();b=e['after'].encode();need(value.count(b)==1,'unique full Owner source inverse preimage');value=value.replace(b,a,1)
  need(value==before,'whole added Owner source inverse equality')
  result.append(dict(function=name,before=copy.deepcopy(row['before']),after=copy.deepcopy(row['after']),exact_edits=copy.deepcopy(row['exact_edits']),whole_forward_inverse=True))
 return result

def owner_chain_step(current,relation_raw,key,old_key,current_key,old_count,new_count,names):
 relation=owner_chain_parse(relation_raw,key);current_raw=enc(current)
 expected_schema={'relation134':'r54.copy-phase64.complete-original-owner134-to132-source-metadata-relation.v1','relation132':'r54.smallint.complete-original-owner132-to130-source-metadata-relation.v1'}[key]
 need(relation['schema']==expected_schema,'one exact actual Owner bridge schema')
 need(relation['previous_result']==OWNER134_CHAIN_PINS[old_key]and relation['current_result']==OWNER134_CHAIN_PINS[current_key]==pin(current_raw),'entire actual adjacent Owner observations')
 need(relation['whole_forward_inverse']is True and relation['exact_fields_changed']==['spec','full_function_inverses'],'exact two source metadata fields in actual Owner bridge')
 for flag in ('all_call_and_step_fields_retained','all_original14_helpers_identical','all_other_result_fields_identical','original_complete_model_reexecuted'):
  need(relation[flag]is True,'complete actual Owner bridge predicate '+flag)
 need(relation['full_SOURCE_admission']is None and relation['native_qualification']is None,'no bridge qualification transfer')
 old_rows=relation['original'+str(old_count)+'_inverse_rows'];new_rows=relation['current'+str(new_count)+'_inverse_rows']
 need(len(old_rows)==old_count and len(new_rows)==new_count and set(old_rows)<=set(new_rows)and sorted(set(new_rows)-set(old_rows))==list(names),'every original adjacent inverse row and exactly the two additions')
 need(all(new_rows[n]==r for n,r in old_rows.items()),'every entire prior Owner inverse row is retained')
 need(current['full_function_inverses']==new_rows and current['spec']==relation['current_spec'],'entire fresh adjacent Owner source tables')
 source_rows=owner_chain_source_rows(relation,names)
 for r in source_rows:
  need(new_rows[r['function']]==dict(before=ident(r['before']),after=ident(r['after']),whole_inverse=True),'whole actual added inverse result equals the complete source row')
 previous=copy.deepcopy(current);previous['spec']=copy.deepcopy(relation['previous_spec']);previous['full_function_inverses']=copy.deepcopy(old_rows)
 previous_raw=enc(previous);need(pin(previous_raw)==OWNER134_CHAIN_PINS[old_key],'complete previous Owner result reconstructed byte-for-byte')
 forward=copy.deepcopy(previous);forward['spec']=copy.deepcopy(relation['current_spec']);forward['full_function_inverses']=copy.deepcopy(new_rows)
 need(enc(forward)==current_raw,'complete current Owner result reconstructed byte-for-byte')
 changes=differences(previous,current)
 expected_paths=sorted(['/full_function_inverses/'+n for n in names]+['/spec/bytes','/spec/sha256'])
 need([r['path']for r in changes]==expected_paths and len(changes)==4,'exact four actual Owner metadata differences')
 return previous,dict(schema='r54.unified.complete-adjacent-owner-record-inverse.v1',actual_relation=pin(relation_raw),previous=pin(previous_raw),current=pin(current_raw),old_count=old_count,current_count=new_count,complete_source_rows=source_rows,all_differences=changes,whole_forward_inverse=True,all_other_fields_byte_equal=True)

def normalize_owner134_to130(current,expected_current_raw,difference_raw,relation134_raw,relation132_raw,expected130_raw):
 current_raw=enc(current);expected=owner_chain_parse(expected_current_raw,'current134')
 need(current_raw==expected_current_raw,'entire fresh original Owner134 result equals the actual independent complete observation')
 need(expected['status']=='PASS_TRACKED_COMPLEX_OWNER_MODEL_DRAFT'and len(expected['full_function_inverses'])==134 and len(expected['new_helpers'])==14 and len(expected['complete_real_helpers'])==328,'complete current Owner population and source tables')
 # The original relation already compares canonical JSON bytes. This roundtrip
 # only restores that representation; all original integer values stay exact.
 canonical=json.loads(current_raw);need(enc(canonical)==current_raw,'complete exact original JSON key representation')
 previous132,step134=owner_chain_step(canonical,relation134_raw,'relation134','previous132','current134',132,134,OWNER134_NEW_NAMES)
 actual_difference=owner_chain_parse(difference_raw,'difference134')
 need(actual_difference['differences']==step134['all_differences'],'complete actual four-field difference report retained')
 need(actual_difference['old']['decoded']==OWNER134_CHAIN_PINS['previous132']and actual_difference['new']['decoded']==OWNER134_CHAIN_PINS['current134'],'both real result endpoints in the difference report')
 previous130,step132=owner_chain_step(previous132,relation132_raw,'relation132','previous130','previous132',130,132,OWNER132_NEW_NAMES)
 previous_raw=enc(previous130);owner_chain_parse(expected130_raw,'previous130')
 need(previous_raw==expected130_raw,'whole prior130 observation preserved, including all counters and lifetimes')
 return previous130,dict(schema='r54.unified.complete-owner134-to132-to130.v1',current_fresh=pin(current_raw),previous130=pin(previous_raw),step134_to132=step134,step132_to130=step132,all328_complete_helpers_unchanged=True,all14_new_helpers_unchanged=True,all_call_step_error_memory_lifetime_fields_unchanged=True,only_original_JSON_key_representation_restored=True,original_complete_model_reexecuted_required=True,full_SOURCE_admission=None,native_qualification=None)

def verify_owner134_source_bridge(union_raw,current_definitions,bridge,chain):
 need(type(bridge)is dict and set(bridge)=={'original_relation_raw','prior130_current_raw','prior130_difference_raw','prior130_union_raw','prior130_semantic_raw','current_semantic_raw','prior130_definitions','relation134_raw','relation132_raw'},'complete exact Owner134-to130 input roles')
 need(pin(bridge['original_relation_raw'])==OWNER134_CHAIN_PINS['original_relation'],'whole unchanged original130 relation source')
 union=owner_chain_parse(union_raw,'union134');old_union=owner_chain_parse(bridge['prior130_union_raw'],'union130')
 names=tuple(sorted(OWNER134_NEW_NAMES+OWNER132_NEW_NAMES));old_definitions=bridge['prior130_definitions']
 need(type(old_definitions)is dict and len(old_definitions)==len(current_definitions)==4470 and set(old_definitions)==set(current_definitions),'both entire4470 semantic function sets')
 need(len(old_union['functions'])==130 and len(union['functions'])==134 and set(union['functions'])==set(old_union['functions'])|set(names),'all130 original source rows and four exact new rows')
 need(all(union['functions'][n]==r for n,r in old_union['functions'].items()),'all130 entire original source rows unchanged')
 need(union['new_helpers']==old_union['new_helpers']and len(union['new_helpers'])==14,'all14 entire original helper source rows unchanged')
 all_rows={r['function']:r for step in ('step134_to132','step132_to130')for r in chain[step]['complete_source_rows']}
 need(set(all_rows)==set(names),'four exact bridge source bodies')
 for n in current_definitions:
  need(type(current_definitions[n])is bytes and type(old_definitions[n])is bytes,'complete function bytes at both semantic endpoints')
  if n in all_rows:
   r=all_rows[n];need(current_definitions[n]==r['after']['text'].encode()and old_definitions[n]==r['before']['text'].encode(),'exact entire changed semantic body')
   need(union['functions'][n]=={k:r[k]for k in('before','after','exact_edits')},'every bridge source row equals the actual entire134 union row')
  else:need(current_definitions[n]==old_definitions[n],'all4466 other complete semantic bodies unchanged')
 current_semantic=bridge['current_semantic_raw'];prior_semantic=bridge['prior130_semantic_raw']
 need(pin(current_semantic)==OWNER134_CHAIN_PINS['semantic134']and pin(prior_semantic)==OWNER134_CHAIN_PINS['semantic130'],'both complete pinned semantic sources')
 value=current_semantic;steps=[]
 for n in names:
  before=current_definitions[n];after=old_definitions[n];need(value.count(before)==1,'one full new semantic body inverse anchor')
  updated=value.replace(before,after,1);steps.append(dict(function=n,input=pin(value),output=pin(updated)));value=updated
 need(value==prior_semantic,'entire134 semantic source inverses to the exact original130 source')
 for n in reversed(names):
  before=old_definitions[n];after=current_definitions[n];need(value.count(before)==1,'one original semantic body forward anchor');value=value.replace(before,after,1)
 need(value==current_semantic,'entire current semantic forward reconstruction')
 return dict(schema='r54.unified.owner134-complete-source-bridge.v1',current_union=pin(union_raw),prior130_union=pin(bridge['prior130_union_raw']),current_semantic=pin(current_semantic),prior130_semantic=pin(prior_semantic),whole_semantic_inverse_steps=steps,all130_source_rows_unchanged=True,all14_helper_rows_unchanged=True,all4466_other_definitions_byte_equal=True,complete_current_function_count=4470,whole_forward_inverse=True)

def verify(current,expected_current_raw,old_raw,difference_raw,union_raw,old_spec_raw,old_definitions,current_definitions,bridge):
 need(type(bridge)is dict and 'relation134_raw'in bridge and 'relation132_raw'in bridge,'explicit actual adjacent Owner relations')
 previous130,chain=normalize_owner134_to130(current,expected_current_raw,difference_raw,bridge['relation134_raw'],bridge['relation132_raw'],bridge['prior130_current_raw'])
 source=verify_owner134_source_bridge(union_raw,current_definitions,bridge,chain)
 previous70,original130_proof=ORIGINAL_OWNER130_VERIFY(previous130,bridge['prior130_current_raw'],old_raw,bridge['prior130_difference_raw'],bridge['prior130_union_raw'],old_spec_raw,old_definitions,bridge['prior130_definitions'])
 need(original130_proof['all633_complete_forward_inverse']is True and original130_proof['counts']==dict(source=134,calls=474,steps=25),'all633 original source/call/step relations executed unchanged')
 return previous70,dict(schema='r54.unified.complete-original-owner134-prior130-prior70-relation.v1',current134_to132_to130=chain,complete_source_bridge=source,original130_to70=original130_proof,original633_relation_callable_unchanged=True,all_other_complete_result_fields_compared=True,all_original_counter_fields_retained=True,original_complete_owner_model_reexecution_required=True,full_SOURCE_admission=None,native_qualification=None)

# Current canonical147 layer. Every byte of the original24110-byte
# 134->132->130->70 relation above is preserved and remains mandatory.
CI_ORIGINAL_OWNER134_VERIFY=verify
CI_OWNER147_PINS={
 "original_relation":dict(bytes=24110,sha256="8ca850b8e124feab6034f915ba29e62677f5e62a863971691b9a490236affcfc"),
 "current147":dict(bytes=3024844,sha256="4aa57ce2667134d1d0265d9474e6fc9b038d320a0de9b142bc318fcf76c83448"),
 "prior134":dict(bytes=3033625,sha256="c1fd7a73457beba787b04168f19328284cf111f95b7e8c127076d1d1536899d4"),
 "union147":dict(bytes=5745332,sha256="e910dcfc2ca990b5c4b10da2e6f5c5731f76874e1787368501eb0524164e0181"),
 "union134":dict(bytes=4894889,sha256="d88a7f347054cc752fa92323960d557cc57266cb5adcc9c4fe6e45797006201d"),
 "semantic147":dict(bytes=15713632,sha256="45d72545811e3a850ae3d8e8280059e287b38debbd00e7a96f1de0b2adbf890c"),
 "semantic134":dict(bytes=15727498,sha256="d69640eab3b96bce0aa8ccb3cf5982c297485d90b451de8384590b298fcf4f12"),
 "source_relation":dict(bytes=5854320,sha256="9e9343ad024be2db2105ccaef2f1b25040852469e2e059dca33c47801babdc5f"),
 "observed_difference":dict(bytes=184034,sha256="da42717f53b2b27d77bc4d1b37cfa00eedb72ce89a6e08ff1572c431c2abe4b6")
}
CI_OWNER147_CHANGED=(
 "gradient_get_public","normalization_cast_capture_r46_v1","owned_rankn_adam_geometry",
 "r45_leaf_view_route","rankn_cast_ad_view_backward_r46_v1",
 "rankn_logical_not_common_tensor","rankn_logical_not_fill","rankn_logical_not_value",
 "rankn_views_geometry_valid","ranknf64suffix_geometry","retained_enable","retainedlayout_leaf_valid",
 "scanad3845_basic","tb220_grad_layout","tosgd_momentum_layout","typed_autograd217_gradient_structure",
 "u1524_rankn_leaf_geometry_valid","u1555_rankn_descriptor_valid")
CI_OWNER147_EXECUTED_CHANGED=("rankn_views_geometry_valid","ranknf64suffix_geometry","scanad3845_basic","typed_autograd217_gradient_structure")

def ci_owner147_document(raw,name):
 need(type(raw)is bytes and pin(raw)==CI_OWNER147_PINS[name],"entire actual Owner147 input "+name)
 value=json.loads(raw);need(enc(value)==raw,"complete canonical Owner147 input "+name);return value

def ci_owner147_definitions(raw,expected,name):
 need(type(raw)is bytes and pin(raw)==CI_OWNER147_PINS[name],"complete fixed semantic source "+name)
 matches=list(re.finditer(rb"^fn (\w+)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\([^\n]*\)\n.*?^end\n",raw,re.M|re.S))
 value={m[1].decode("ascii"):m[0]for m in matches}
 need(len(matches)==len(value)==4470 and value==expected,"all4470 complete parameter definitions equal the entire fixed semantic source")
 return value

def ci_owner147_source_relation(union_raw,prior_union_raw,prior_semantic_raw,current_semantic_raw,source_relation_raw,prior_definitions,current_definitions):
 union=ci_owner147_document(union_raw,"union147");old=ci_owner147_document(prior_union_raw,"union134")
 proof=ci_owner147_document(source_relation_raw,"source_relation")
 a=ci_owner147_definitions(prior_semantic_raw,prior_definitions,"semantic134")
 b=ci_owner147_definitions(current_semantic_raw,current_definitions,"semantic147")
 changed=sorted(n for n in a if a[n]!=b[n]);need(changed==list(CI_OWNER147_CHANGED),"exact eighteen complete semantic source changes")
 need(set(a)==set(b)and len(a)==4470,"complete old/new semantic name population")
 need(proof["current_semantic"]==pin(current_semantic_raw)and proof["previous_semantic"]==pin(prior_semantic_raw)and proof["current147_union"]==pin(union_raw)and proof["previous134_union"]==pin(prior_union_raw),"all complete actual semantic construction endpoints")
 source_rows=proof["complete18_physical_and_semantic_rows"]
 need(len(source_rows)==18 and [r["function"]for r in source_rows]==changed,"all eighteen actual full source rows")
 for row in source_rows:
  n=row["function"];need(row["prior"]["text"].encode()==a[n]and row["current"]["text"].encode()==b[n]and ident(row["prior"])==pin(a[n])and ident(row["current"])==pin(b[n]),"complete changed semantic source row "+n)
 need(len(old["functions"])==134 and len(union["functions"])==147 and old["new_helpers"]==union["new_helpers"]and len(union["new_helpers"])==14,"every original134 and current147/14 source row")
 need(old["parent_runtime"]==union["parent_runtime"]and old["current_semantic"]==pin(prior_semantic_raw)and union["current_semantic"]==pin(current_semantic_raw),"whole one original4456 parent and both current semantic endpoints")
 prefixes=[];new_names=sorted(set(union["functions"])-set(old["functions"]))
 need(len(new_names)==13 and set(old["functions"])<=set(union["functions"]),"all original134 rows plus exactly thirteen additions")
 for n,row in union["functions"].items():
  start=row["before"]["text"].encode();end=row["after"]["text"].encode()
  need(pin(start)==ident(row["before"])and pin(end)==ident(row["after"])and end==b[n],"complete current147 function row")
  v=start
  for edit in row["exact_edits"]:
   x,y=edit["before"].encode(),edit["after"].encode();need(v.count(x)==1,"unique full edit");v=v.replace(x,y,1)
  need(v==end,"complete147 forward chain")
  for edit in reversed(row["exact_edits"]):
   x,y=edit["before"].encode(),edit["after"].encode();need(v.count(y)==1,"unique full inverse");v=v.replace(y,x,1)
  need(v==start,"complete147 inverse chain")
  if n in old["functions"]:
   previous=old["functions"][n];need(row["before"]==previous["before"]and row["exact_edits"][:len(previous["exact_edits"])]==previous["exact_edits"]and previous["after"]["text"].encode()==a[n],"every complete old134 edit prefix")
   prefixes.append(dict(function=n,prior=pin(enc(previous)),current=pin(enc(row)),full_prefix_preserved=True))
  else:need(n in changed and start==a[n]and len(row["exact_edits"])==1,"each added row starts at its actual original134 semantic body")
 for n,row in union["new_helpers"].items():need(row["text"].encode()==a[n]==b[n]and ident(row)==pin(a[n]),"all fourteen complete helper bodies identical")
 value=prior_semantic_raw;stages=[]
 for row in source_rows:
  n=row["function"];need(value.count(a[n])==1,"exact complete semantic forward body")
  next_value=value.replace(a[n],b[n],1);stages.append(dict(function=n,before=pin(value),after=pin(next_value)));value=next_value
 need(value==current_semantic_raw,"whole eighteen-function semantic construction")
 for row in reversed(source_rows):
  n=row["function"];need(value.count(b[n])==1,"exact complete semantic inverse body");value=value.replace(b[n],a[n],1)
 need(value==prior_semantic_raw,"whole current147-to-original134 semantic inverse")
 return dict(schema="heptatorch.current110.owner147-complete-source-bridge.v1",prior_union=pin(prior_union_raw),current_union=pin(union_raw),prior_semantic=pin(prior_semantic_raw),current_semantic=pin(current_semantic_raw),complete_actual_source_relation=pin(source_relation_raw),all134_full_prefixes=prefixes,new_functions=new_names,whole_semantic_forward_inverse=stages,all14_helpers_identical=True,all4452_other_functions_identical=True,all147_source_chains_verified=True)

def ci_owner147_current_to134(current,expected_current_raw,prior134_raw,difference_raw,union_raw,prior_union_raw,prior_semantic_raw,current_semantic_raw,source_relation_raw,prior_definitions,current_definitions):
 expected=ci_owner147_document(expected_current_raw,"current147");old=ci_owner147_document(prior134_raw,"prior134");observed=ci_owner147_document(difference_raw,"observed_difference")
 current_raw=enc(current);need(current_raw==expected_current_raw,"entire fresh original Owner147 result equals the independent complete same-source observation")
 need(expected["status"]==old["status"]=="PASS_TRACKED_COMPLEX_OWNER_MODEL_DRAFT","both complete original model populations actually passed")
 source=ci_owner147_source_relation(union_raw,prior_union_raw,prior_semantic_raw,current_semantic_raw,source_relation_raw,prior_definitions,current_definitions)
 union=json.loads(union_raw);prior=json.loads(prior_union_raw)
 need(expected["runtime"]==old["runtime"]==union["parent_runtime"]==prior["parent_runtime"],"whole original4456 model baseline retained")
 need(expected["spec"]==pin(union_raw)and old["spec"]==pin(prior_union_raw),"complete actual model specs")
 for result,spec,defs in((old,prior,prior_definitions),(expected,union,current_definitions)):
  table={n:dict(before=ident(row["before"]),after=ident(row["after"]),whole_inverse=True)for n,row in spec["functions"].items()}
  need(result["full_function_inverses"]==table and result["new_helpers"]=={n:ident(row)for n,row in spec["new_helpers"].items()},"entire source and helper inverse tables")
  for n,row in result["complete_real_helpers"].items():need(row["whole_utf8"].encode()==defs[n]and ident(row)==pin(defs[n]),"every entire actually executed helper body")
 need(set(old["complete_real_helpers"])==set(expected["complete_real_helpers"])and len(expected["complete_real_helpers"])==328,"all328 original actual helpers retained")
 actual_changed=sorted(n for n in old["complete_real_helpers"]if old["complete_real_helpers"][n]!=expected["complete_real_helpers"][n])
 need(actual_changed==list(CI_OWNER147_EXECUTED_CHANGED),"exact four actual executed changed helper bodies")
 rows=differences(old,expected);converted=[]
 for r in observed:
  p=r["path"]
  if r.get("before_absent")is True:need(set(r)=={"path","before_absent","after"},"exact absent-before record");converted.append(dict(path=p,kind="added",after=r["after"]))
  elif r.get("after_absent")is True:need(set(r)=={"path","after_absent","before"},"exact absent-after record");converted.append(dict(path=p,kind="removed",before=r["before"]))
  else:need(set(r)=={"path","before","after"},"entire observed difference record");converted.append(dict(path=p,kind="changed",before=r["before"],after=r["after"]))
 need(rows==converted and len(rows)==52,"all fifty-two complete observed differences retained")
 old_edges=called_edges(prior_definitions);new_edges=called_edges(current_definitions)
 source_rows=[];counter_rows=[];counts=dict(source=0,calls=0,steps=0)
 for row in rows:
  path=row["path"]
  if "/calls/"in path:
   counts["calls"]+=1
   need(re.fullmatch(r"/graph_lifecycles/[0-4]/calls/(dptr|r43_local_getw_alpha_f64_partition_r39_v1)",path)is not None,"exact ten original graph call-counter changes")
   parent=path.rsplit("/calls/",1)[0];name=path.rsplit("/",1)[1];before=pointer(old,parent)["calls"];after=pointer(expected,parent)["calls"]
   need(all(type(n)is int and n>0 for n in before.values())and all(type(n)is int and n>0 for n in after.values()),"all complete positive actual call tables")
   delta=16 if name=="dptr"else 96;need(row["after"]==row["before"]+delta,"exact observed graph call increment")
   starts=set(actual_changed)&(set(before)|set(after));old_path=path_to(starts&set(before),name,old_edges,set(before));new_path=path_to(starts&set(after),name,new_edges,set(after))
   need(starts and(old_path is not None or new_path is not None),"actual changed-source path to every changed call counter")
   counter_rows.append(dict(**row,category="calls",delta=delta,prior_complete_calls=before,current_complete_calls=after,prior_source_call_path=old_path,current_source_call_path=new_path,actual_executed_changed_source={n:dict(before=pin(prior_definitions[n]),after=pin(current_definitions[n]))for n in sorted(starts)},counter_retained=True))
  elif path.endswith("/steps"):
   counts["steps"]+=1
   need(re.fullmatch(r"/graph_lifecycles/[0-4]/steps",path)is not None and row["after"]==row["before"]+32,"exact five observed complete graph step increments")
   parent=path.rsplit("/",1)[0];before=pointer(old,parent);after=pointer(expected,parent)
   starts=set(actual_changed)&(set(before["calls"])|set(after["calls"]))
   need(starts and type(before["steps"])is int and type(after["steps"])is int,"complete actual step-bearing records execute changed source")
   counter_rows.append(dict(**row,category="steps",delta=32,prior_complete_calls=before["calls"],current_complete_calls=after["calls"],actual_executed_changed_source={n:dict(before=pin(prior_definitions[n]),after=pin(current_definitions[n]))for n in sorted(starts)},counter_retained=True))
  else:
   counts["source"]+=1;need(path.startswith(("/spec/","/full_function_inverses/","/complete_real_helpers/")),"all non-source/call/step fields exactly identical");source_rows.append(row)
 need(counts==dict(source=37,calls=10,steps=5),"complete precise fifty-two source/call/step categories")
 forward=copy.deepcopy(old)
 for row in rows:replace_at(forward,row)
 need(enc(forward)==expected_current_raw,"whole original134-to147 result forward")
 inverse=copy.deepcopy(expected)
 for row in reversed(rows):replace_at(inverse,row,True)
 need(enc(inverse)==prior134_raw,"whole actual147-to134 result inverse")
 return inverse,dict(schema="heptatorch.current110.complete-original-owner147-to134-relation.v1",actual_current_fresh_model=pin(current_raw),current147=pin(expected_current_raw),prior134=pin(prior134_raw),source=source,all52_differences=rows,counts=counts,all_individual_call_step_relations=counter_rows,source_metadata_relations=source_rows,all_other_complete_return_error_memory_lifetime_fields_identical=True,all_original_counter_fields_retained=True,all328_current_executed_helper_bodies_source_bound=True,whole_forward_inverse=True,original_complete_model_reexecution_required=True,full_SOURCE_admission=None,native_qualification=None)

def verify(current,expected_current_raw,old_raw,difference_raw,union_raw,old_spec_raw,old_definitions,current_definitions,bridge):
 required={"prior134_bridge","prior134_current_raw","prior134_difference_raw","prior134_union_raw","prior134_semantic_raw","prior134_definitions","current_semantic_raw","current_source_relation_raw","original_owner134_relation_raw"}
 need(type(bridge)is dict and set(bridge)==required,"all exact current147 and original134 bridge inputs")
 need(pin(bridge["original_owner134_relation_raw"])==CI_OWNER147_PINS["original_relation"],"entire unchanged original134 chain module")
 previous134,current_proof=ci_owner147_current_to134(current,expected_current_raw,bridge["prior134_current_raw"],difference_raw,union_raw,bridge["prior134_union_raw"],bridge["prior134_semantic_raw"],bridge["current_semantic_raw"],bridge["current_source_relation_raw"],bridge["prior134_definitions"],current_definitions)
 previous70,original_proof=CI_ORIGINAL_OWNER134_VERIFY(previous134,bridge["prior134_current_raw"],old_raw,bridge["prior134_difference_raw"],bridge["prior134_union_raw"],old_spec_raw,old_definitions,bridge["prior134_definitions"],bridge["prior134_bridge"])
 need(original_proof["original633_relation_callable_unchanged"]is True and original_proof["all_original_counter_fields_retained"]is True,"entire original134/132/130 and633 relation executed")
 return previous70,dict(schema="heptatorch.current110.complete-original-owner147-134-132-130-70-relation.v1",current147_to134=current_proof,complete_original134_to70=original_proof,all_original_relation_callables_unchanged=True,all_original_counter_and_observational_fields_retained=True,full_SOURCE_admission=None,native_qualification=None)


# The entire original147/134/132/130/70 relation above is byte-identical.
CI_ORIGINAL_OWNER147_CHAIN_VERIFY = verify
CI_OWNER4483_PINS = {
 "baseline":{"bytes":15614669,"sha256":"b519dc44011f46cf2e56893835eabc5ccc9d35619be43bc5bcd95fd32a546e8a"},
 "reference_physical":{"bytes":15697409,"sha256":"38eeb5ad2ae2a38e942e52687a5caaee75e911f4b69321bc1a0e6baa2ca3a0e6"},
 "reference_semantic":{"bytes":15713632,"sha256":"45d72545811e3a850ae3d8e8280059e287b38debbd00e7a96f1de0b2adbf890c"},
 "reference_union":{"bytes":5745332,"sha256":"e910dcfc2ca990b5c4b10da2e6f5c5731f76874e1787368501eb0524164e0181"},
 "current_union":{"bytes":6057644,"sha256":"3f8a1b1f4089bb35f6154de2f4103f9bb7f7a70e3e43bbb915397c13837365de"},
 "reference_result":{"bytes":3024844,"sha256":"4aa57ce2667134d1d0265d9474e6fc9b038d320a0de9b142bc318fcf76c83448"},
 "getter_controller":{"bytes":81671,"sha256":"abbccb6e9d70c883989773fb5ca91f878af9403ae8c66f1b4758a4b8cb868cd0"}}
CI_OWNER4483_METADATA_FIELDS = ("spec","full_function_inverses","new_helpers")

def ci_owner4483_pairs(rows):
 result={}
 for name,value in rows:
  need(type(name)is str and name not in result,"unique finite JSON object names")
  result[name]=value
 return result

def ci_owner4483_document(raw):
 need(type(raw)is bytes,"complete actual byte input")
 return json.loads(raw.decode("utf-8","strict"),object_pairs_hook=ci_owner4483_pairs,
  parse_constant=lambda value:need(False,"finite complete JSON"))

def ci_owner4483_definitions(raw,count):
 rows=list(re.finditer(rb"^fn (\w+)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\([^\n]*\)\n.*?^end\n",raw,re.M|re.S))
 result={row[1].decode():row[0]for row in rows}
 need(len(rows)==len(result)==count,"whole exact source function population")
 return result

def ci_owner4483_apply_whole_union(baseline,spec,definitions,rows_count,helpers_count):
 need(type(spec)is dict and len(spec["functions"])==rows_count
      and len(spec["new_helpers"])==helpers_count,"all original/current source rows and helpers")
 result=dict(baseline);inverse={}
 for name,row in spec["functions"].items():
  before=row["before"]["text"].encode();after=row["after"]["text"].encode()
  need(name in baseline and baseline[name]==before and pin(before)==ident(row["before"])
       and pin(after)==ident(row["after"]),"complete baseline and current source endpoints "+name)
  data=before
  for edit in row["exact_edits"]:
   a=edit["before"].encode();b=edit["after"].encode()
   need(a and data.count(a)==1,"one exact forward source occurrence "+name)
   data=data.replace(a,b,1)
  need(data==after,"complete union forward body "+name)
  for edit in reversed(row["exact_edits"]):
   a=edit["before"].encode();b=edit["after"].encode()
   need(b and data.count(b)==1,"one exact inverse source occurrence "+name)
   data=data.replace(b,a,1)
  need(data==before,"complete union inverse body "+name)
  result[name]=after
  inverse[name]=dict(before=pin(before),after=pin(after),whole_inverse=True)
 helpers={}
 for name,row in spec["new_helpers"].items():
  body=row["text"].encode()
  need(name not in baseline and name not in spec["functions"]and pin(body)==ident(row),
       "one wholly new complete helper "+name)
  result[name]=body;helpers[name]=pin(body)
 need(result==definitions,"every complete baseline, changed and added function equals actual semantic source")
 return dict(full_function_inverses=inverse,new_helpers=helpers)

def prepare_current4483_owner_source(bridge):
 import types
 need(type(bridge)is dict and set(bridge)==set(CI_OWNER4483_PINS)|{"current_source_bridge"},
      "all complete Owner4483 source and exact reference roles")
 for name,want in CI_OWNER4483_PINS.items():
  need(type(bridge[name])is bytes and pin(bridge[name])==want,"full fixed Owner source input "+name)
 B=types.ModuleType("_current4483_owner_source_word_relation")
 B.__file__="CURRENT4483_GETTER_BINDING.v1.py"
 exec(compile(bridge["getter_controller"],B.__file__,"exec"),B.__dict__)
 source=B.current4483_prepare_source(bridge["reference_physical"],bridge["reference_semantic"],
                                    bridge["current_source_bridge"])
 need(source["all35_whole_source_forward_inverse"]is True
      and source["complete_primitive_theorem_reexecuted"]is True
      and source["Core_grant"]is False and source["full_SOURCE_admission"]is None,
      "complete two-reader and all35 source relation, without model permission")
 base=ci_owner4483_definitions(bridge["baseline"],4456)
 old=ci_owner4483_definitions(bridge["reference_semantic"],4470)
 current=ci_owner4483_definitions(bridge["current_source_bridge"]["semantic"],4483)
 physical=ci_owner4483_definitions(bridge["current_source_bridge"]["physical"],4483)
 reference_physical=ci_owner4483_definitions(bridge["reference_physical"],4470)
 old_spec=ci_owner4483_document(bridge["reference_union"])
 current_spec=ci_owner4483_document(bridge["current_union"])
 reference=ci_owner4483_document(bridge["reference_result"])
 need(enc(reference)==bridge["reference_result"],"entire original147 canonical actual result")
 need(reference["status"]=="PASS_TRACKED_COMPLEX_OWNER_MODEL_DRAFT",
      "original complete Owner147 result predicates")
 need(reference["runtime"]==pin(bridge["baseline"])==ident(old_spec["parent_runtime"])
      ==ident(current_spec["parent_runtime"]),"one original4456 whole baseline for both models")
 old_metadata=ci_owner4483_apply_whole_union(base,old_spec,old,147,14)
 current_metadata=ci_owner4483_apply_whole_union(base,current_spec,current,157,27)
 old_metadata["spec"]=pin(bridge["reference_union"])
 current_metadata["spec"]=pin(bridge["current_union"])
 for key in CI_OWNER4483_METADATA_FIELDS:
  need(enc(reference[key])==enc(old_metadata[key]),"whole actual original147 metadata "+key)
 need(set(old_spec["functions"])<=set(current_spec["functions"])
      and set(old_spec["new_helpers"])<=set(current_spec["new_helpers"]),
      "all original147 rows and14 helpers retained")
 for name,row in old_spec["functions"].items():
  new=current_spec["functions"][name]
  need(new["before"]==row["before"]
       and new["exact_edits"][:len(row["exact_edits"])]==row["exact_edits"],
       "every original147 complete edit prefix retained "+name)
 for name,row in old_spec["new_helpers"].items():
  need(current_spec["new_helpers"][name]==row and old[name]==current[name],
       "every whole original14 helper unchanged "+name)
 called=reference["complete_real_helpers"]
 need(type(called)is dict and len(called)==328,"all328 actually executed original helper bodies")
 complete_helpers={}
 for name,row in called.items():
  body=row["whole_utf8"].encode()
  need(set(row)=={"bytes","sha256","whole_utf8"}and ident(row)==pin(body)
       and name in old and name in current and old[name]==current[name]==body,
       "entire actually executed helper unchanged in current semantic source "+name)
  complete_helpers[name]=dict(pin(body),whole_utf8=body.decode(),
                            original147_and_current4483_same_whole_body=True)
 need(set(reference["primitives"])=={"dptr","getw","so_uget","getr"},
      "all original directly interpreted primitives")
 for name,row in reference["primitives"].items():
  need(row["whole_utf8"].encode()==base[name]and ident(row)==pin(base[name]),
       "whole directly interpreted baseline primitive "+name)
 physical_changes=[name for name in sorted(called)if physical[name]!=reference_physical[name]]
 need(physical_changes==["getw","so_uget"],"only two explicitly proved physical readers differ in actual called set")
 changed_names=sorted(name for name in set(old)|set(current)
                      if old.get(name)!=current.get(name))
 need(not(set(changed_names)&set(called)),"no unproved changed body enters original executed population")
 all_changes=[dict(function=name,before=None if name not in old else
                   dict(pin(old[name]),whole_utf8=old[name].decode()),
                   after=None if name not in current else
                   dict(pin(current[name]),whole_utf8=current[name].decode()),
                   in_original_executed_helper_set=False)for name in changed_names]
 proof=dict(schema="heptatorch.current4483.complete-original-owner147-source-binding.v1",
  status="PASS_ALL328_EXECUTED_BODIES_AND_COMPLETE157_ROW_SOURCE_BINDING_ONLY",
  full_fixed_source_inputs={name:pin(bridge[name])for name in CI_OWNER4483_PINS},
  complete_current_word_and35_projection_source_relation=source,
  reference4470_definitions=4470,current4483_definitions=4483,baseline4456_definitions=4456,
  complete_original147_metadata=old_metadata,complete_current157_metadata=current_metadata,
  original147_prefixes_retained=True,original14_helpers_unchanged=True,
  complete_actual328_helpers=complete_helpers,
  all_changed_or_added_nonexecuted_bodies=all_changes,
  actual_called_physical_changes=physical_changes,
  physical_to_semantic_reader_theorem_bound=True,
  allowed_actual_result_changes=list(CI_OWNER4483_METADATA_FIELDS),
  step_call_memory_error_lifetime_normalization_allowed=False,
  original_model_executed=False,Core_models_started=False,Core_grant=False,
  full_SOURCE_admission=None,native_executed=False)
 return dict(proof=proof,reference=reference,old_metadata=old_metadata,
             current_metadata=current_metadata,reference_raw=bridge["reference_result"])

def ci_owner4483_normalize_checked(current,context):
 need(type(current)is dict and set(current)==set(context["reference"]),
      "exact complete original actual result field population")
 for field in CI_OWNER4483_METADATA_FIELDS:
  need(enc(current[field])==enc(context["current_metadata"][field]),
       "current actual metadata is precisely source-derived "+field)
 normalized=copy.deepcopy(current);edits=[]
 for field in CI_OWNER4483_METADATA_FIELDS:
  edits.append(dict(field=field,before=copy.deepcopy(current[field]),
                    after=copy.deepcopy(context["old_metadata"][field])))
  normalized[field]=copy.deepcopy(context["old_metadata"][field])
 need(enc(normalized)==context["reference_raw"],
      "all original actual counters, memory, calls, errors, lifetimes and helper bodies are unchanged")
 backward=copy.deepcopy(normalized)
 for row in reversed(edits):
  need(enc(backward[row["field"]])==enc(row["after"]),"complete result inverse preimage")
  backward[row["field"]]=copy.deepcopy(row["before"])
 need(enc(backward)==enc(current),"only three metadata fields in complete result forward/inverse")
 return normalized,dict(actual_current_result=pin(enc(current)),
  original147_result=pin(context["reference_raw"]),complete_metadata_forward_inverse=edits,
  all_nonmetadata_fields_byte_identical=True,step_call_memory_error_lifetime_changes=0)

def ci_owner4483_actual_result_refusals(current,context):
 # Invoked only after a real current model returned and normalized successfully.
 ci_owner4483_normalize_checked(current,context)
 rejected=[]
 for field in sorted(current):
  mutant=copy.deepcopy(current);mutant[field]={"invalid_complete_field":field}
  try:ci_owner4483_normalize_checked(mutant,context)
  except (AssertionError,TypeError,ValueError)as error:
   rejected.append(dict(field=field,exception=type(error).__name__,message=str(error),
                        complete_mutated_result_pin=pin(enc(mutant))))
  else:raise AssertionError("changed actual complete result accepted: "+field)
 need(len(rejected)==len(current),"every original metadata or observation field refuses mutation")
 return rejected

def verify_current4483(current,expected_reference_raw,old_raw,reference_difference_raw,
                      reference_union_raw,old_spec_raw,old_definitions,
                      reference_definitions,reference_bridge,bridge4483):
 context=prepare_current4483_owner_source(bridge4483)
 need(expected_reference_raw==bridge4483["reference_result"]
      and reference_union_raw==bridge4483["reference_union"],
      "original147 reference roles are not replaced by current4483 metadata")
 need(reference_definitions==ci_owner4483_definitions(bridge4483["reference_semantic"],4470)
      and reference_bridge["current_semantic_raw"]==bridge4483["reference_semantic"],
      "original147 chain receives its exact original semantic identity")
 normalized,relation=ci_owner4483_normalize_checked(current,context)
 refusals=ci_owner4483_actual_result_refusals(current,context)
 previous70,original=CI_ORIGINAL_OWNER147_CHAIN_VERIFY(
  normalized,expected_reference_raw,old_raw,reference_difference_raw,reference_union_raw,
  old_spec_raw,old_definitions,reference_definitions,reference_bridge)
 need(original["all_original_relation_callables_unchanged"]is True
      and original["all_original_counter_and_observational_fields_retained"]is True,
      "the entire original147/134/132/130/70 chain remains mandatory")
 return previous70,dict(schema="heptatorch.current4483.complete-owner-original147-chain-relation.v1",
  current4483_to_original147=relation,complete_source_binding=context["proof"],
  actual_current_result_refusals=refusals,complete_original147_chain=original,
  all_original_counter_and_observational_fields_retained=True,
  full_SOURCE_admission=None,native_qualification=None)
