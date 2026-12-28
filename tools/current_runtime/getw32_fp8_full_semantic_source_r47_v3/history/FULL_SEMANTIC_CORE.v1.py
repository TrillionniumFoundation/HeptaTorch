"""Execute the five original semantic populations on the complete current 32-projected HIA and current clients."""
import ast,base64,contextlib,copy,hashlib,io,json,re,sys,types,zlib
from pathlib import Path
TARGET="gradient_get_public"
ADMIT="native_half_complex_owned_graph_type_admit_r47_v1"
RP="tools/current_runtime/source/runtime.hepta"
GROUPS=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def once(b,a,z):
 need(b.count(a)==1,"one complete source preimage")
 q=b.replace(a,z,1);need(q.count(z)==1 and q.replace(z,a,1)==b,"one complete source inverse");return q
def module(name,raw,path):
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),"exec"),m.__dict__);return m
def unpack(raw,compressed,decoded):
 need(raw.endswith(b"\n")and b"\n"not in raw[:-1]and b"\r"not in raw,"complete canonical base64")
 packed=base64.b64decode(raw[:-1],validate=True)
 if compressed is not None:need(pin(packed)==ident(compressed),"whole compressed input")
 z=zlib.decompressobj();data=z.decompress(packed,decoded["bytes"]+1)
 need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(data)==ident(decoded),"whole bounded decoded input");return data
def inverse_functions(body,spec,remove_helpers=False):
 base=body
 for row in spec["functions"].values():base=once(base,row["after"]["text"].encode(),row["before"]["text"].encode())
 order=[]
 if remove_helpers:
  order=sorted(spec["new_helpers"],key=lambda n:body.index(spec["new_helpers"][n]["text"].encode()))
  for n in order:
   raw=spec["new_helpers"][n]["text"].encode();need(base.count(raw)==1,"one whole helper removal");base=base.replace(raw,b"",1)
 replay=base
 for row in spec["functions"].values():replay=once(replay,row["before"]["text"].encode(),row["after"]["text"].encode())
 for n in order:replay+=spec["new_helpers"][n]["text"].encode()
 need(replay==body,"complete source inverse and reconstruction")
 return base
def apply_dictionary(base,spec):
 value=dict(base)
 for n,row in spec["functions"].items():
  a=row["before"]["text"].encode();b=row["after"]["text"].encode()
  need(value[n]==a and pin(a)==ident(row["before"])and pin(b)==ident(row["after"]),"all whole function endpoints")
  q=a
  for e in row["exact_edits"]:q=once(q,e["before"].encode(),e["after"].encode())
  need(q==b,"all exact function edits")
  for e in reversed(row["exact_edits"]):q=once(q,e["after"].encode(),e["before"].encode())
  need(q==a,"all exact function inverses");value[n]=b
 for n,row in spec.get("new_helpers",{}).items():
  b=row["text"].encode();need(n not in value and pin(b)==ident(row),"complete fresh helper");value[n]=b
 return value
def verify(context,semantic,after_rows,fixed,root,out,read,put,packed,mark):
 out=Path(out);out.mkdir(parents=True,exist_ok=False)
 M=context["M"];physical=context["physical_parsed"];parent=context["parent"][ "source82"][RP]
 current=M.parse_source(semantic);parent_parsed=context["getw"]["donor_parsed"]
 need(semantic==context["fp8"]["source82"][RP]and len(current["definitions"])==4460,"complete exact32 projected current endpoint")
 need(set(physical["definitions"])==set(current["definitions"]),"same physical/model function set")
 for n,b in physical["definitions"].items():
  if n not in context["getter_names"]:need(b==current["definitions"][n]and physical["calls"][n]==current["calls"][n],"all4428 ordinary bodies and calls remain physical")
 F=context["S"];frows={r["name"]:r for r in F["functions"]};fresh=F["new_functions"][0]
 need(len(frows)==7 and len(F["new_functions"])==1,"exact frozen FP8 population")
 parent_report=json.loads(fixed["PARENT_REPORT.json"]);me=parent_report["model_proof"]
 original_models=unpack(fixed["PARENT_MODELS.json.zlib.b64"],me["file"],me["decoded"]);previous=json.loads(original_models)
 old_owner=previous["owner"];old_adjoint=previous["adjoint"]
 O=json.loads(fixed["MODEL_OWNER_EFFECTIVE_SPEC.original.json"]);A=json.loads(fixed["MODEL_ADJOINT_EFFECTIVE_SPEC.original.json"]);dead=json.loads(fixed["DEAD_BLOCK_SPEC.json"])
 leaf=dead["function"];need(leaf=="native_complex_named_leaf_valid_r47_v1"and O["new_helpers"][leaf]["text"]==dead["before"]["whole_utf8"],"exact prior unreachable-block correction")
 O["new_helpers"][leaf].update(text=dead["after"]["whole_utf8"],**pin(dead["after"]["whole_utf8"].encode()))
 need(pin(enc(O))==ident(previous["owner_effective_spec"]),"complete original effective Owner spec")
 need(len(O["functions"])==9 and len(O["new_helpers"])==3 and not(set(O["functions"])&set(frows))and fresh["name"]not in O["new_helpers"],"disjoint nine/seven and three/one")
 HS=json.loads(fixed["component/HIA_PATCH_SPEC.json"]);getter_before=HS["before"]["whole_utf8"].encode();getter_after=HS["after"]["whole_utf8"].encode()
 need(current["definitions"][TARGET]==parent_parsed["definitions"][TARGET]==getter_after,"complete actual integer getter identity")
 owner_base=inverse_functions(parent,O,True);base_parsed=M.parse_source(owner_base)
 need(len(base_parsed["definitions"])==4456,"complete original Owner baseline population")
 old_base=once(owner_base,getter_after,getter_before)
 need(pin(old_base)==ident(O["parent_runtime"])==old_owner["runtime"],"whole historical baseline differs only by the already modeled getter")
 combined=copy.deepcopy(O);combined["parent_runtime"]=pin(owner_base)
 for n,row in frows.items():
  combined["functions"][n]=dict(before=dict(text=row["whole_before"],**row["before"]),after=dict(text=row["whole_after"],**row["after"]),exact_edits=copy.deepcopy(row["edits"]))
 combined["new_helpers"][fresh["name"]]=dict(text=fresh["whole_after"],**fresh["after"])
 combined_raw=enc(combined)
 produced=apply_dictionary(base_parsed["definitions"],combined)
 need(produced==current["definitions"]and len(produced)==4460,"every current projected definition equals complete original-baseline composition")
 need(inverse_functions(semantic,combined,True)==owner_base,"whole current semantic runtime inverses exactly to the 4456 baseline")
 abi=[]
 for r in F["new_functions"]:
  owner=r["owner"];path=context["owner_paths"][owner];unit=M.parse_source(context["after"]["source82"][path],unit=True)
  need(unit["definitions"][r["name"]]==current["definitions"][r["name"]]==r["whole_after"].encode()and r["name"]in unit["exports"],"physical helper owner and exact export")
  need(unit["signatures"][r["name"]]==physical["signatures"][r["name"]],"physical helper ABI")
  abi.append(dict(name=r["name"],owner=owner,source_path=path,body=pin(current["definitions"][r["name"]]),signature=context["G"].plain(physical["signatures"][r["name"]])))
 owner_spec_entry=put(out/"OWNER_CURRENT_COMPOSED_SPEC.json",combined_raw)
 owner_relation=packed(out/"OWNER_COMPLETE_SOURCE_SPEC_RELATION.json.zlib",dict(schema="r47.getw32-fp8.complete-owner-source-spec-relation.v1",historical_owner_spec=dict(pin(fixed["MODEL_OWNER_EFFECTIVE_SPEC.original.json"]),whole_utf8=fixed["MODEL_OWNER_EFFECTIVE_SPEC.original.json"].decode()),effective_original_spec=dict(pin(enc(O)),whole_utf8=enc(O).decode()),current_spec=dict(pin(combined_raw),whole_utf8=combined_raw.decode()),baseline=dict(pin(owner_base),whole_utf8=owner_base.decode()),complete_current_semantic_runtime=dict(pin(semantic),whole_utf8=semantic.decode()),all4456_baseline_definitions=True,all4460_new_definitions_equal_current=True,all16_old_function_inverses=True,new4_helper_definitions=True,physical_FP8_helper_ABI_and_owner=abi,original_verifier=pin(fixed["OWNER_MODEL.py"]),getter32_projection_is_complete_body_only=True))
 OM=module("_joint_original_owner_model",fixed["OWNER_MODEL.py"],root/"OWNER_MODEL.py")
 om=OM.verify(owner_base,combined_raw,fixed["SOURCE_MODEL.original.py"],fixed["ACTUAL_CASE991_SNAPSHOT.json"],fixed["ACTUAL_CASE991_WIRE.json"],fixed["ACTUAL_NAMED_CASES.json"])
 owner_raw=packed(out/"COMPLETE_ORIGINAL_OWNER_CURRENT_RESULT.json.zlib",om)
 need(om["status"]==old_owner["status"]=="PASS_TRACKED_COMPLEX_OWNER_MODEL_DRAFT","all original Owner predicates on current exact HIA")
 mark("full_original_owner_population_executed")
 comparable=copy.deepcopy(om);identity_changes=[];body_changes=[];counter_changes=[];serialization=[]
 for field,current_pin,historical_pin in(("runtime",pin(owner_base),pin(old_base)),("spec",pin(combined_raw),pin(enc(O)))):
  need(comparable[field]==current_pin and old_owner[field]==historical_pin,"all complete Owner source identities")
  identity_changes.append(dict(path="/"+field,before=historical_pin,after=current_pin));comparable[field]=historical_pin
 expected_inverse={n:dict(before=ident(r["before"]),after=ident(r["after"]),whole_inverse=True)for n,r in combined["functions"].items()}
 need(comparable["full_function_inverses"]==expected_inverse and {n:expected_inverse[n]for n in O["functions"]}==old_owner["full_function_inverses"],"entire16 inverse records include unchanged original nine")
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
   need(n in frows and oldrow["whole_utf8"]==frows[n]["whole_before"]and row["whole_utf8"]==frows[n]["whole_after"],"only exact FP8 helper body changes in old population")
   body_changes.append(dict(path="/complete_real_helpers/"+n,before=oldrow,after=copy.deepcopy(row),complete_FP8_function_inverse=True))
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
 owner_comparison=packed(out/"OWNER_COMPLETE_HISTORICAL_COMPARISON.json.zlib",dict(original_model=old_owner,current_model=om,source_identity_changes=identity_changes,exact_FP8_body_metadata=body_changes,exact_integer_key_serialization=serialization,individually_accounted_counter_changes=counter_changes,all_original_dynamic_call_counts_identical=True,all_original_return_error_memory_and_lifetime_fields_identical=True,full_original_population_and_verifier_retained=True))
 adjoint_base=inverse_functions(semantic,A);old_adj_base=once(inverse_functions(parent,A),getter_after,getter_before)
 need(pin(old_adj_base)==old_adjoint["runtime"],"complete historical adjoint baseline")
 old_a=copy.deepcopy(A);old_a["parent_runtime"]=pin(old_adj_base)
 need(pin(enc(old_a))==ident(previous["adjoint_effective_spec"])==old_adjoint["spec"],"whole original adjoint data spec")
 new_a=copy.deepcopy(A);new_a["parent_runtime"]=pin(adjoint_base);adjoint_spec=enc(new_a)
 need(apply_dictionary(M.parse_source(adjoint_base)["definitions"],new_a)==current["definitions"],"all4460 adjoint definitions reconstruct exact current runtime")
 adjoint_spec_entry=put(out/"ADJOINT_CURRENT_COMPOSED_SPEC.json",adjoint_spec)
 adjoint_relation=packed(out/"ADJOINT_COMPLETE_SOURCE_SPEC_RELATION.json.zlib",dict(before=dict(pin(adjoint_base),whole_utf8=adjoint_base.decode()),after=dict(pin(semantic),whole_utf8=semantic.decode()),original_spec=dict(pin(enc(old_a)),whole_utf8=enc(old_a).decode()),current_spec=dict(pin(adjoint_spec),whole_utf8=adjoint_spec.decode()),original_two_exact_function_inverses=True,all4460_definitions_equal_current=True,verifier=pin(fixed["ADJOINT_MODEL.py"])))
 AM=module("_joint_original_adjoint_model",fixed["ADJOINT_MODEL.py"],root/"ADJOINT_MODEL.py")
 am=AM.verify(adjoint_base,adjoint_spec,fixed["READ_MODEL.multi.py"])
 need(am["status"]==old_adjoint["status"]=="PASS_ISOLATED_COMPLEX_VIEW_ADJOINT_SOURCE_MODEL"and am["total_controls"]==1115 and am["legacy_complete_trace_matches"]==745,"complete original1115/745")
 ac=copy.deepcopy(am);adjoint_identities=[]
 for field,new_pin,old_pin in(("runtime",pin(adjoint_base),pin(old_adj_base)),("spec",pin(adjoint_spec),pin(enc(old_a)))):
  need(ac[field]==new_pin and old_adjoint[field]==old_pin,"whole adjoint source identities")
  adjoint_identities.append(dict(path="/"+field,before=old_pin,after=new_pin));ac[field]=old_pin
 need(ac==old_adjoint,"entire original adjoint result, including all counts/traces/numeric data")
 for n,row in am["primitives"].items():need(row["whole_utf8"].encode()==current["definitions"][n],"every original adjoint synthetic-cutpoint source body bound")
 adjoint_result=packed(out/"COMPLETE_ORIGINAL_ADJOINT_CURRENT_RESULT.json.zlib",dict(current=am,original=old_adjoint,only_source_identities_changed=adjoint_identities))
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
 mark("full_original_integer_getter4640_and3_executed")
 prep=json.loads(fixed["component/inputs/diagnostics160/REPORT.json"])
 selected=unpack(fixed["component/inputs/diagnostics160/SELECTED_ORIGINAL_RECORDS.json.zlib.b64"],prep["SELECTED_ORIGINAL_RECORDS.json"]["compressed"],prep["records"])
 fields=unpack(fixed["component/inputs/diagnostics160/ORIGINAL_1428_FIELDS.json.zlib.b64"],prep["ORIGINAL_1428_FIELDS.json"]["compressed"],prep["fields"])
 selected_entry=put(out/"client-inputs/SELECTED_ORIGINAL_RECORDS.json",selected);put(out/"client-inputs/ORIGINAL_1428_FIELDS.json",fields)
 DS=json.loads(fixed["component/PATCH_SPEC.json"]);PS=json.loads(fixed["POST28_SPEC.json"]);GS=json.loads(fixed["GRAPH_SPEC.json"])
 old_support=json.loads(fixed["DIAGNOSTICS_SUPPORT_INDEX.original.json"])
 need(pin(fixed["DIAGNOSTICS_SUPPORT_INDEX.original.json"])==ident(DS["parent_source_index"]),"whole original diagnostic support index")
 ga=GS["whole_after_utf8"].encode();gb=GS["whole_before_utf8"].encode()
 need(pin(ga)==GS["after"]and pin(gb)==GS["before"]and len(ga)==638,"fixed graph request before/after")
 def pairs(body,spec,role,reverse=False):
  order=("backward","physical_backward_metadata")
  for n in reversed(order)if reverse else order:
   a,b=(spec["clients"][role][n][k]for k in(("after","before")if reverse else("before","after")))
   need(pin(a["whole_utf8"].encode())==ident(a)and pin(b["whole_utf8"].encode())==ident(b),"full original client method identities")
   body=once(body,a["whole_utf8"].encode(),b["whole_utf8"].encode())
  return body
 support=dict(schema="r47.getw32-fp8.current-physical-model-support-index.v1",**context["counts"],limits=dict(M.LIMITS),**after_rows,actual_structure=True,actual_source=None,actual_model=None,actual_cold=None,actual_native=None)
 support_entry=put(out/"CLIENT_CURRENT_PHYSICAL_SUPPORT_INDEX.json",support)
 E=copy.deepcopy(DS);E["parent_source_index"]=support_entry;client_relations=[];client_baselines={}
 Post=module("_joint_frozen_post28_apply",fixed["POST28_APPLY.py"],root/"POST28_APPLY.py")
 for cr in context["CLIENT"]["clients"]:
  role=cr["role"];n="heptatorch/_tensor.py";current_file=context["after"][role][n];parent_file=context["parent"][role][n]
  need(current_file==cr["whole_after"].encode()and parent_file==cr["whole_before"].encode(),"current whole two-client FP8 spec")
  restored=current_file
  for e in reversed(cr["exact_edits"]):restored=once(restored,e["after"].encode(),e["before"].encode())
  need(restored==parent_file,"both exact FP8 spans reverse to actual ef9b client")
  historical_diagnostic=once(parent_file,ga,gb);historical_post=pairs(historical_diagnostic,DS,role,True)
  historical_original=pairs(historical_post,PS,role,True)
  need(pin(historical_original)==ident(old_support[role][n]),"complete original client before post28/status5/graph/FP8")
  need(Post.apply(historical_original,role,PS)==historical_post and pairs(historical_post,DS,role)==historical_diagnostic,"all complete original client forward functions")
  need(once(historical_diagnostic,gb,ga)==parent_file,"complete graph forward reconstruction of parent")
  row=E["clients"][role];old_method=row["backward"]["after"]["whole_utf8"].encode();current_method=old_method
  backward_edit=cr["exact_edits"][1]
  current_method=once(current_method,backward_edit["before"].encode(),backward_edit["after"].encode())
  need(current_file.count(current_method)==1,"one complete actual FP8 backward method")
  row["backward"]["after"]=dict(whole_utf8=current_method.decode(),**pin(current_method))
  baseline=pairs(current_file,E,role,True)
  need(pairs(baseline,E,role)==current_file,"entire current module reconstructed by complete original diagnostic pair plus exact FP8 branch")
  row["source_file"]=put(out/("client-inputs/"+role+"/_tensor.py"),baseline);client_baselines[role]=baseline
  client_relations.append(dict(role=role,current_module=dict(pin(current_file),whole_utf8=current_file.decode()),current_model_baseline=dict(pin(baseline),whole_utf8=baseline.decode()),original_support_module=dict(pin(historical_original),whole_utf8=historical_original.decode()),original_post28_module=pin(historical_post),original_status5_module=pin(historical_diagnostic),ef9b_parent_module=pin(parent_file),original160_before_methods_unmodified=True,original160_after_physical_metadata_unmodified=True,current_after_backward_only_exact_FP8_span=True,all_whole_forward_and_inverse=True,other13_support_files_unchanged=True))
  for name,b in context["after"][role].items():
   need(pin(b)==ident(after_rows[role][name]),"whole current physical client support")
   if name!=n:need(pin(b)==ident(old_support[role][name]),"all other26 support files identical to original model")
 Eraw=enc(E);client_spec_entry=put(out/"CLIENT_CURRENT_COMPOSED_SPEC.json",Eraw)
 client_relation=packed(out/"CLIENT_COMPLETE_SOURCE_SPEC_RELATION.json.zlib",dict(original_spec=dict(pin(fixed["component/PATCH_SPEC.json"]),whole_utf8=fixed["component/PATCH_SPEC.json"].decode()),current_spec=dict(pin(Eraw),whole_utf8=Eraw.decode()),complete_two_client_relations=client_relations,current_all28_physical_support=support_entry,original_reference_records=pin(selected),original1428_fields=pin(fields),entire_original_population_retained=True))
 Client=module("_joint_original_client_semantics",fixed["CLIENT_SEMANTICS.py"],root/"CLIENT_SEMANTICS.py")
 client_raw,client_counts,client_changes=Client.verify(Eraw.decode(),fields.decode(),selected_entry,out/"client-diagnostics-model")
 crpt=json.loads(fixed["component/actual/CLIENT_REPORT.json"])
 prior_client_raw=unpack(fixed["component/actual/CLIENT_MODEL_COMPLETE.json.zlib.b64"],crpt["compressed"],crpt["complete_model"])
 need(client_counts==crpt["counts"],"all original160/480/1428/216 and all prior negative/malformed/mutation counts")
 clients=json.loads(client_raw);prior_clients=json.loads(prior_client_raw);cc=copy.deepcopy(clients);support_changes=[]
 need(len(cc["clients"])==len(prior_clients["clients"])==2,"both original client populations")
 for now,old in zip(cc["clients"],prior_clients["clients"]):
  role=now["role"];need(role==old["role"]and role in("client14","canonical_client14"),"original client role order")
  need(set(now["support_inputs"])==set(old["support_inputs"])==set(after_rows[role]),"all14 support members")
  for n in now["support_inputs"]:
   a=now["support_inputs"][n];b=old["support_inputs"][n]
   need(a==ident(after_rows[role][n])and b==ident(old_support[role][n]),"exact current and historical full support body identities")
   if a!=b:
    need(n=="heptatorch/_tensor.py","only exact current Tensor module support differs")
    support_changes.append(dict(role=role,name=n,before=b,after=a,whole_file_inverse=next(x for x in client_relations if x["role"]==role)))
    now["support_inputs"][n]=b
  need(client_changes[role]==dict(before=pin(client_baselines[role]),after=pin(context["after"][role]["heptatorch/_tensor.py"]),whole_inverse=True),"both complete generated client outputs equal current physical files")
 need(enc(cc)==prior_client_raw,"entire original diagnostic result unchanged except exact full support-module identities")
 client_result=packed(out/"COMPLETE_ORIGINAL_CLIENT_CURRENT_RESULT.json.zlib",dict(current=clients,original=prior_clients,counts=client_counts,current_module_changes=client_changes,complete_support_identity_changes=support_changes,all_original_trace_error_warning_negative_mutation_records_equal=True))
 mark("full_original_client160_480_each_and_all_negatives_executed")
 graph_root=out/"graph-model";baseline_rows={g:{}for g,_,_ in GROUPS};baseline_rows["source82"]=copy.deepcopy(after_rows["source82"])
 jobs=[];graph_relations=[]
 for g,directory,_ in GROUPS:
  if g=="source82":continue
  for n,b in context["after"][g].items():
   a=once(b,ga,gb)if n=="heptatorch/_tensor.py"else b
   if n=="heptatorch/_tensor.py":
    need(once(a,gb,ga)==b,"complete graph method only inverse")
    graph_relations.append(dict(role=g,before=dict(pin(a),whole_utf8=a.decode()),after=dict(pin(b),whole_utf8=b.decode()),only_graph_request_243_to638_changed=True,all_current_FP8_and_diagnostic_methods_retained=True))
   jobs.append((g,n,graph_root/"baseline"/directory/n,a))
 import concurrent.futures
 def graph_write(job):
  g,n,p,b=job;return g,n,put(p,b)
 with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:
  for g,n,row in pool.map(graph_write,jobs):baseline_rows[g][n]=row
 need(len(jobs)==28 and all(len(baseline_rows[g])==c for g,_,c in GROUPS),"all graph support110 identities")
 graph_index=dict(schema="r47.getw32-fp8.graph-lifecycle-baseline-support.v1",**baseline_rows,**context["counts"],limits=dict(M.LIMITS),actual_source=None,actual_model=None,actual_native=None)
 graph_index_entry=put(graph_root/"BASELINE_CURRENT_SUPPORT_INDEX.json",graph_index)
 graph_input=dict(schema="r47.getw32-fp8.current-graph-model-input.v1",source_parent_index=graph_index_entry,client_files={g:after_rows[g]for g in("client14","canonical_client14")},current_physical_support=support_entry,original_graph_spec=pin(fixed["GRAPH_SPEC.json"]),input_binding_only=True,native_executed=False)
 graph_input_entry=put(graph_root/"client-proposal-v1/REPORT.json",graph_input);put(graph_root/"client-proposal-v1/HANDOFF.json",dict(report=graph_input_entry,input_binding_only=True))
 graph_program=put(graph_root/"model-controls-v1/MODEL.py",fixed["GRAPH_MODEL.original.py"])
 Graph=module("_joint_original_lifecycle_model",fixed["GRAPH_MODEL.original.py"],Path(graph_program["path"]))
 saved_argv=sys.argv;captured=io.StringIO()
 try:
  sys.argv=[graph_program["path"],"--output",str(graph_root/"result")]
  with contextlib.redirect_stdout(captured):Graph.main()
 finally:sys.argv=saved_argv
 graph_report_raw=read(graph_root/"result/REPORT.json");graph_report=json.loads(graph_report_raw)
 need(graph_report["status"]=="PASS_DIFFERENTIAL_CLIENT_LIFECYCLE_MODEL"and graph_report["comparison_count"]==40 and len(graph_report["negative_controls"])==4,"all original40 lifecycle comparisons and four actual mutants")
 for k in("all_application_grad_mode_and_finalizer_effects_equal","all_owner_final_states_equal","original_per_frame_sync_unchanged","exact_original_client_methods_used"):need(graph_report[k]is True,"complete original graph predicate "+k)
 gp=graph_report["proof"];need(pin(read(Path(gp["path"])))==ident(gp),"whole original graph result")
 put(graph_root/"OUTPUT.txt",captured.getvalue().encode())
 graph_relation=packed(out/"GRAPH_COMPLETE_SOURCE_RELATION.json.zlib",dict(original_model=pin(fixed["GRAPH_MODEL.original.py"]),original_graph_spec=pin(fixed["GRAPH_SPEC.json"]),all28_baseline_support=baseline_rows,current_physical_support=after_rows,whole_two_method_inverses=graph_relations,original40_and4_executed=True))
 mark("full_original_graph40_and4_executed")
 final=dict(schema="r47.getw32-fp8.five-complete-original-semantic-groups.v1",status="PASS_ALL_FIVE_COMPLETE_ORIGINAL_SEMANTIC_GROUPS",physical_runtime=pin(context["after"]["source82"][RP]),exact32_projected_runtime=pin(semantic),current_function_count=4460,original_Owner_baseline_function_count=4456,original_owner_verifier=pin(fixed["OWNER_MODEL.py"]),original_adjoint_verifier=pin(fixed["ADJOINT_MODEL.py"]),original_getter_verifier=pin(fixed["GETTER_SEMANTICS.py"]),original_client_verifier=pin(fixed["CLIENT_SEMANTICS.py"]),original_graph_verifier=pin(fixed["GRAPH_MODEL.original.py"]),owner=dict(result=owner_raw,comparison=owner_comparison,source_spec_relation=owner_relation,effective_spec=owner_spec_entry),adjoint=dict(result=adjoint_result,source_spec_relation=adjoint_relation,effective_spec=adjoint_spec_entry,total_controls=1115,legacy_complete_trace_matches=745),integer_getter=dict(result=getter_result,total_states=4640,mutations=3,actual_function=pin(current["definitions"][TARGET]),synthetic_external_contracts_preserved=True),client_diagnostics=dict(result=client_result,source_spec_relation=client_relation,effective_spec=client_spec_entry,counts=client_counts),graph_lifecycle=dict(report=dict(path=str(graph_root/"result/REPORT.json"),**pin(graph_report_raw)),proof=gp,source_relation=graph_relation,comparisons=40,mutants=4),complete_original_semantic_core_extraction=extraction,all_original_populations_retained=True,all_verifier_callables_original=True,all_ordinary_HIA_bodies_match_current_physical=True,complete_physical_SOURCE_gate_required=True,compiler_executed=False,native_executed=False,prior_qualification_transferred=False)
 return final
