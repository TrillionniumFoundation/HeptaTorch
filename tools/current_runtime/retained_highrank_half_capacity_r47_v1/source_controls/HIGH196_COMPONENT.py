"""Freeze the complete high196 layer and re-run unchanged models on final HIA bodies."""
import copy
PARENT={"bytes":38745,"sha256":"41fabec959d6eb9a622b35895c9927d1c51a04d32f29ca171c6b5a9e8bb17ee0"}
INNER_PROOF={"bytes":974589,"sha256":"9a3dbf3441ab5c6a5177076a1ae0fa8ba760abbfbd18012970bfff5d0a4af2a9"}
OUTER_PROOF={"bytes":13960407,"sha256":"3facdea48cc86d242945d9ccc2a82fe9a0d8fe7435424fd74b678e60f74fe55f"}
EXISTING={"tools/current_runtime/source/units/scan3920v1_11.hepta":["rankn_descriptor_valid"]}
PREFIX="tools/current_runtime/source/"
RP=PREFIX+"runtime.hepta"
def prepare(U,M,runtime,units,before,fixed,control):
 need,pin,ident,parse,enc=U.need,U.pin,U.ident,U.parse,U.enc
 X=control("_high196_exact_function_engine","EXACT_COMPOSE.py")
 I=parse(fixed["high196/INNER_SPEC.json"]);O=parse(fixed["high196/OUTER_SPEC.json"]);C=parse(fixed["high196/CLIENT_SPEC.json"])
 H=parse(fixed["high196/ACTUAL_HANDOFF.json"]);R=parse(fixed["high196/ACTUAL_REPORT.json"]);Index=parse(fixed["high196/ACTUAL_SOURCE_INDEX.json"])
 need(I["parent_source_index"]==O["parent_source_index"]==C["parent_source_index"]and ident(I["parent_source_index"])==PARENT,"one fixed complete41fa high196 provenance")
 need(pin(fixed["high196/ACTUAL_SOURCE_INDEX.json"])==ident(H["source_index"])and pin(fixed["high196/ACTUAL_REPORT.json"])==ident(H["report"]),"complete recorded high196 endpoints")
 need(H["status"]==R["status"]==Index["status"]=="PASS_HIGH196_COMPLETE_SOURCE_ONLY","recorded source-only component identity")
 need(len(I["functions"])==20 and len(O["functions"])==15 and not set(I["functions"])&set(O["functions"]),"complete disjoint20+15 function population")
 need(len(I["new_functions"])==1 and not O["new_functions"]and len(C["files"])==4,"one added helper and four complete clients")
 old=M.parse_source(runtime);owners={PREFIX+e["path"]:(e,b,u)for e,b,u in units};rows=[];helpers=[]
 combined=copy.deepcopy(I);combined["functions"].update(copy.deepcopy(O["functions"]))
 for origin,S in(("inner",I),("outer",O)):
  for name,r in S["functions"].items():
   a=r["before"]["text"].encode();b=r["after"]["text"].encode();owner=r["owner"]
   need(pin(a)==ident(r["before"])and pin(b)==ident(r["after"]),"complete high196 native endpoint")
   need(owner in owners and old["definitions"][name]==owners[owner][2]["definitions"][name]==a,"actual high196 aggregate and owner preimage")
   x=a
   for e in r["exact_edits"]:x=X.once(x,e["before"].encode(),e["after"].encode(),origin+":"+name)
   need(x==b,"complete high196 exact edit forward")
   for e in reversed(r["exact_edits"]):x=X.once(x,e["after"].encode(),e["before"].encode(),origin+" inverse:"+name)
   need(x==a,"complete high196 exact edit inverse")
   ah=M.HEADER.match(a);bh=M.HEADER.match(b)
   need(ah is not None and bh is not None and ah[1].decode()==bh[1].decode()==name and M.signature(ah)==M.signature(bh)==old["signatures"][name],"all high196 original native ABIs")
   rows.append(dict(name=name,owner=owner,origin="high196",subcomponent=origin,before=dict(whole_utf8=a.decode(),**pin(a)),after=dict(whole_utf8=b.decode(),**pin(b)),edits=[dict(before_utf8=e["before"],after_utf8=e["after"])for e in r["exact_edits"]]))
 for name,r in I["new_functions"].items():
  b=r["body"].encode();h=M.HEADER.match(b)
  need(name not in old["definitions"]and r["owner"]in owners and pin(b)==ident(r),"complete new high196 helper identity")
  need(h is not None and h[1].decode()==name and h[5].startswith(b"entry("),"complete new high196 helper ABI")
  helpers.append(dict(name=name,owner=r["owner"],whole_utf8=b.decode(),**pin(b)))
 declared={}
 for S in(I,O):
  for owner,names in S["import_additions"].items():
   need(owner in owners and len(names)==len(set(names)),"complete native import declaration list")
   declared.setdefault(owner,set()).update(names)
 plans={};existing={}
 for owner,names in sorted(declared.items()):
  plan=dict(add=[],remove=[],replace=[]);u=owners[owner][2]
  for name in sorted(names):
   need(name in old["definitions"],"original high196 complete imported callee")
   if name in u["signatures"]:
    need(owner in EXISTING and name in EXISTING[owner]and name in u["imports"]and u["signatures"][name]==old["signatures"][name],"only exact declared already-existing import")
    hs=[h[0]for h in M.HEADER.finditer(owners[owner][1])if h[1].decode()==name and h[5]==b"external()"]
    need(len(hs)==1,"complete already-existing declaration")
    existing.setdefault(owner,{})[name]=dict(complete_declaration_utf8=hs[0].decode(),declaration=pin(hs[0]),callee_before=pin(old["definitions"][name]))
   else:plan["add"].append(name)
  plans[owner]=plan
 need({p:sorted(ns)for p,ns in existing.items()}==EXISTING and R["already_existing_imports"]==EXISTING,"explicit existing-import contract is neither widened nor silently deduplicated")
 need(sum(len(p["add"])for p in plans.values())==7,"exact seven new high196 external declarations")
 clients=[]
 for key,r in C["files"].items():
  group,name=r["group"],r["name"];a=r["before"]["text"].encode();b=r["after"]["text"].encode()
  need(key==group+"/"+name and group in("client14","canonical_client14")and before[group][name]==a and pin(a)==ident(r["before"])and pin(b)==ident(r["after"]),"complete original high196 client preimage")
  x=a
  for e in r["exact_edits"]:x=X.once(x,e["before"].encode(),e["after"].encode(),key)
  need(x==b,"complete high196 client forward")
  for e in reversed(r["exact_edits"]):x=X.once(x,e["after"].encode(),e["before"].encode(),key+" inverse")
  need(x==a,"complete high196 client inverse")
  clients.append(dict(group=group,path=name,before=dict(whole_utf8=a.decode(),**pin(a)),after=dict(whole_utf8=b.decode(),**pin(b)),edits=[dict(before_utf8=e["before"],after_utf8=e["after"])for e in r["exact_edits"]]))
 need(sorted(C["files"])==H["changed_clients"]==R["changed_clients"]and set(r["name"]for r in rows)==set(R["changed_functions"])and set(r["name"]for r in helpers)==set(R["new_functions"]),"all recorded high196 member populations")
 # Reproduce the standalone component110 from the same41fa bytes without materializing it.
 source=X.apply_rows(M,before["source82"],rows,("high196",));source,ops1=X.append_helpers(M,source,owners,helpers)
 source,ops2=X.imports(M,source,owners,plans,source[RP]);client_groups,_=X.clients({g:before[g]for g in("client14","canonical_client14")},clients)
 candidate={g:dict(v)for g,v in before.items()};candidate["source82"]=dict(source)
 for g,items in client_groups.items():candidate[g]=items
 recorded_identity={}
 mp=PREFIX+"manifest.json";manifest=parse(before["source82"][mp]);made=copy.deepcopy(manifest);parsed=M.parse_source(source[RP])
 made["name"]="current96_high196_complete_r47_v1";made["runtime"].update(sha256=pin(source[RP])["sha256"],**{k:parsed[k]for k in("functions","blocks","instructions")})
 for e in made["units"]:
  p=PREFIX+e["path"]
  if source[p]!=before["source82"][p]:e["sha256"]=pin(source[p])["sha256"]
 candidate["source82"][mp]=enc(made)
 need(candidate["source82"][mp]==fixed["high196/ACTUAL_MANIFEST.json"],"whole recorded high196 manifest reconstruction")
 for g,directory,count in U.GROUPS:
  need(set(candidate[g])==set(Index[g])and len(candidate[g])==count,"complete standalone high196 member set")
  recorded_identity[g]={}
  for n,b in candidate[g].items():
   need(pin(b)==ident(Index[g][n]),"all110 recorded high196 content endpoints "+g+"/"+n);recorded_identity[g][n]=pin(b)
 recovered=X.inverse_container_ops(source,ops1+ops2)
 need(X.apply_rows(M,recovered,rows,("high196",),True)==before["source82"],"whole standalone high196 original82 inverse")
 for g in client_groups:
  for n,b in client_groups[g].items():
   matches=[r for r in clients if r["group"]==g and r["path"]==n]
   restored=X.body(matches[0]["before"])if matches else b
   need(restored==before[g][n],"whole standalone high196 original28 inverse")
 model=control("_high196_unchanged_inner_model","high196/SOURCE_MODEL.py")
 outer_model=control("_high196_unchanged_outer_model","high196/OUTER_SOURCE_MODEL.py")
 vraw=fixed["high196/READ_MODEL.multi.py"];iraw=fixed["high196/INNER_SPEC.json"];oraw=fixed["high196/OUTER_SPEC.json"];craw=fixed["high196/CLIENT_SPEC.json"];mraw=fixed["high196/SOURCE_MODEL.py"]
 data=parse(fixed["high196/MODEL_DATA.original.json"])
 need(pin(fixed["high196/POPULATION196.json"])==ident(data["population"])and pin(fixed["high196/COMPLETE_ORIGINAL196.json"])==ident(data["reference"])and data["reference_rerun"]is False,"unchanged original196 population and complete reference bytes")
 im=model.verify(runtime,iraw,vraw)
 need(pin(enc(im))==INNER_PROOF and ident(H["bounded_layout_model"]["decoded"])==INNER_PROOF,"whole original inner1755 proof exactly reproduced")
 om=outer_model.verify(runtime,iraw,oraw,mraw,vraw,fixed["high196/POPULATION196.json"],fixed["high196/COMPLETE_ORIGINAL196.json"],craw)
 need(pin(enc(om))==OUTER_PROOF and ident(H["bounded_outer_model"]["decoded"])==OUTER_PROOF,"whole original outer6613 proof exactly reproduced")
 _scope(U,im,om)
 for n,r in om["executed_whole_functions"].items():need(parsed["definitions"][n]==r["whole_utf8"].encode()and pin(parsed["definitions"][n])==r["identity"],"complete recorded executed high196 body")
 proof=dict(complete110_recorded_endpoints=recorded_identity,original_recorded_index=pin(fixed["high196/ACTUAL_SOURCE_INDEX.json"]),original_inner_model=INNER_PROOF,original_outer_model=OUTER_PROOF,already_existing_imports=existing,new_imports=plans,all_original_controls_reproduced=True)
 return rows,helpers,plans,clients,dict(original_runtime=runtime,inner_spec=I,outer_spec=O,client_spec=C,combined_model_spec=combined,inner_model=im,outer_model=om,preparation=proof)
def _scope(U,inner,outer):
 need=U.need
 need(inner["status"]=="PASS_BOUNDED_HIGH_HALF_SOURCE_GEOMETRY_FINITE_MODEL"and inner["controls"]==1755 and inner["full_actual_owner_model"]is False and inner["native_population196_qualification"]is None,"original bounded inner scope")
 need(outer["status"]=="PASS_BOUNDED_HIGH196_OUTER_SOURCE_MODEL"and outer["controls"]==6613 and outer["case_count"]==196 and outer["backward_count"]==588,"original complete196/588 outer model scope")
 need(outer["actual_owner_model"]is False and outer["original196_native_qualification"]is None and outer["client_protocol"]["controls"]==2144,"source-only resource/client model scope")
def _same_results(U,a,b,label):
 U.need(a["status"]==b["status"]and a["controls"]==b["controls"]and a["groups"]==b["groups"],"all original model groups retained "+label)
 def observations(x):return[{k:r[k]for k in("group","label","actual","expected")}for r in x["results"]]
 U.need(observations(a)==observations(b),"all original model observations retained "+label)
def bind_final(U,M,final_runtime,units,after,all_rows,helpers,fixed,control,context):
 need,pin,parse=U.need,U.pin,U.parse
 X=control("_high196_final_exact_engine","EXACT_COMPOSE.py");V=control("_high196_explicit_model_views","MODEL_VIEWS.py")
 model=control("_high196_final_inner_model","high196/SOURCE_MODEL.py");outer_model=control("_high196_final_outer_model","high196/OUTER_SOURCE_MODEL.py")
 final=M.parse_source(final_runtime);owner_map={PREFIX+e["path"]:u for e,b,u in units}
 for r in all_rows:
  if r["origin"]=="high196":need(final["definitions"][r["name"]]==owner_map[r["owner"]]["definitions"][r["name"]]==X.body(r["after"]),"high196 final whole body and owner")
 for r in helpers:need(final["definitions"][r["name"]]==owner_map[r["owner"]]["definitions"][r["name"]]==X.body(r),"high196 final helper and owner")
 for key,row in context["client_spec"]["files"].items():need(after[row["group"]][row["name"]]==row["after"]["text"].encode(),"unchanged final high196 full client postimage "+key)
 inner_base,inner_projection=V.project(U,M,X,final_runtime,all_rows,helpers,context["inner_spec"])
 outer_base,outer_projection=V.project(U,M,X,final_runtime,all_rows,helpers,context["combined_model_spec"])
 iraw=fixed["high196/INNER_SPEC.json"];oraw=fixed["high196/OUTER_SPEC.json"];craw=fixed["high196/CLIENT_SPEC.json"];vraw=fixed["high196/READ_MODEL.multi.py"];mraw=fixed["high196/SOURCE_MODEL.py"]
 im=model.verify(inner_base,iraw,vraw)
 om=outer_model.verify(outer_base,iraw,oraw,mraw,vraw,fixed["high196/POPULATION196.json"],fixed["high196/COMPLETE_ORIGINAL196.json"],craw)
 _scope(U,im,om);_same_results(U,context["inner_model"],im,"inner1755");_same_results(U,context["outer_model"],om,"outer6613")
 need(om["original196"]==context["outer_model"]["original196"]and om["client_protocol"]==context["outer_model"]["client_protocol"],"complete196 case data and2144 client protocol observations unchanged")
 donors=set(im["primitive_contracts"])|set(om["resource_contracts"])|set(om["executed_whole_functions"])|{"typed_store"}
 donor_relations=V.relate_donors(U,M,context["original_runtime"],final_runtime,all_rows,helpers,donors)
 for name,r in im["primitive_contracts"].items():need(final["definitions"][name]==r["whole_utf8"].encode()and pin(final["definitions"][name])==r["identity"],"actual final inner cutpoint complete body")
 for name,r in om["resource_contracts"].items():need(final["definitions"][name]==r["whole_utf8"].encode()and pin(final["definitions"][name])==r["identity"],"actual final outer cutpoint complete body")
 for name,r in om["executed_whole_functions"].items():need(final["definitions"][name]==r["whole_utf8"].encode()and pin(final["definitions"][name])==r["identity"],"every executed outer model body equals actual final")
 need(om["typed_store_low_byte_contract"]["whole_utf8"].encode()==final["definitions"]["typed_store"],"complete final typed-store contract")
 return dict(status="PASS_HIGH196_MODELS_AND_COMPLETE_FINAL_BODY_BINDINGS_ONLY",whole_runtime=pin(final_runtime),original_component=context["preparation"],inner_final_model=im,outer_final_model=om,inner_model_reference_projection=inner_projection,outer_model_reference_projection=outer_projection,final_complete_donor_relations=donor_relations,whole_final_clients={k:pin(after[r["group"]][r["name"]])for k,r in context["client_spec"]["files"].items()},all_original_model_code_unchanged=True,all_original196_case_and588_backward_observations_equal=True,original196_population_changed=False,original_reference_bytes_unchanged=True,actual_owner_model=False,source_only=True,native_qualification=None)
