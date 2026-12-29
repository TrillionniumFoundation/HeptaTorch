"""Exact e09 four-function/two-client layer on frozen c6d8.
Original FP8, query, verifier and VM files remain unchanged. Current ordinary
HIA stays in the five-group model. Only exact query/getter bodies are projected.
"""
import copy,hashlib,json
from pathlib import Path
RP="tools/current_runtime/source/runtime.hepta"
MP="tools/current_runtime/source/manifest.json"
GROUPS=(("source82",82),("client14",14),("canonical_client14",14))
NAMES=("cast_public_to_copy_r48_v1","normalization_cast_complex_export_r47_v1","normalization_cast_backward_r46_v1","to_tensor")
PUBLIC=NAMES[0]
COUNTS=dict(functions=4460,blocks=44257,instructions=211191,external_calls=25246,unit_count=64)
INPUT_PINS={"WHOLE_PUBLIC_CAST_INVERSE.json":{"bytes":25214,"sha256":"c5a6745046ceb2b5897acdd803fff02d937eb1508aa3614cf2aca36587261a98"},"WHOLE_EXPORT_INVERSE.json":{"bytes":12278,"sha256":"7d8e9b15b6723a9c1c691e9784d386e47d59f9994369feed48342d63b9bd0bdf"},"WHOLE_BACKWARD_INVERSE.json":{"bytes":28568,"sha256":"aac99226a7bc5e678817310ca11a70adb4f54111e2a8c7b1b0b0170c8192bede"},"WHOLE_TO_TENSOR_INVERSE.json":{"bytes":14223,"sha256":"3c3819f7950041d1c14780344190eb6ddde93ce95651f7d9e829117425a70970"},"WHOLE_CANONICAL_CLIENT_INVERSE.json":{"bytes":286404,"sha256":"d0f6cec519f770380bbc4d0ef7b01189e6d5bfb5dc4efe19b0230694c35edde3"},"WHOLE_MATCHING_CLIENT_INVERSE.json":{"bytes":393915,"sha256":"76c4923dee669fe6c96fa9624787473a9bb17fb16b9dd4fee45a725f64d37a19"},"PATCH_SPEC.json":{"bytes":765260,"sha256":"2fb0a211502f92331c3a0057f49dde5a13721ac4391a26cfe67f2fe3953f6491"},"C6D8_SOURCE_INDEX.original.json":{"bytes":44162,"sha256":"c6d8e813b0ee7c6834615cb97a0fff83af4cf5e4dcfe7040a13105224ee2918f"},"E09_DIAGNOSTIC_SOURCE_INDEX.original.json":{"bytes":38509,"sha256":"7082130c5ff7d8a5cb8f5945699e14e24a1d474151855b10713bbcdf3bd71f73"},"E09_MANIFEST.original.json":{"bytes":12307,"sha256":"1094caa6a0710e45cddb55a97a975c065c238bd8bea6cbb80c89f0225b830fe4"},"E09_COMPOSITION.original.json":{"bytes":7851,"sha256":"640accea83ac2ea86aea61c4a8b963c2e9455899f85757ba235a6a79091c1e5e"},"DIAGNOSTIC_COUNT_CORRECTION.json":{"bytes":1788,"sha256":"68257d014f7871aa2f30aef43f036ce069fd46a964bfc3f762eb81cfca33f1bd"}}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):
 need(type(b)is bytes,"complete byte input");return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def clone(g):return {k:dict(v)for k,v in g.items()}
def describe(g):return {k:{n:pin(b)for n,b in v.items()}for k,v in g.items()}
def once(b,a,z):
 need(type(b)is bytes and type(a)is bytes and type(z)is bytes and a and z and a!=z and b.count(a)==1,"one complete nonempty exact span")
 at=b.index(a);need(z not in b[:at]and z not in b[at+len(a):],"no second postimage outside edited span")
 q=b[:at]+z+b[at+len(a):]
 need(q.count(z)==1 and q.replace(z,a,1)==b,"complete exact inverse");return q
def edits(before,after,rows):
 q=before
 for e in rows:q=once(q,e["before"].encode(),e["after"].encode())
 need(q==after,"complete sequential forward")
 for e in reversed(rows):q=once(q,e["after"].encode(),e["before"].encode())
 need(q==before,"complete sequential inverse")
def groups_equal_pins(groups,index):
 need(set(groups)=={g for g,_ in GROUPS},"three complete physical roles")
 for g,c in GROUPS:
  need(set(groups[g])==set(index[g])and len(groups[g])==c,"all110 members "+g)
  for n,b in groups[g].items():need(pin(b)==ident(index[g][n]),"full physical file identity "+g+"/"+n)
def fixed_inputs(blobs):
 need(set(blobs)==set(INPUT_PINS),"closed complete root input set")
 for n,p in INPUT_PINS.items():need(pin(blobs[n])==p,"complete root input "+n)
 S=json.loads(blobs["PATCH_SPEC.json"]);I=json.loads(blobs["C6D8_SOURCE_INDEX.original.json"]);D=json.loads(blobs["E09_DIAGNOSTIC_SOURCE_INDEX.original.json"])
 need(S["schema"]=="r47.complex-real-export-copy-format.exact-source-component.v1","fixed explicit source component")
 need(pin(blobs["C6D8_SOURCE_INDEX.original.json"])==S["parent_index"]and pin(blobs["E09_DIAGNOSTIC_SOURCE_INDEX.original.json"])==S["expected_diagnostic_index"],"both complete immutable source indexes")
 need(tuple(r["name"]for r in S["functions"])==NAMES and len(S["clients"])==2 and {r["role"]for r in S["clients"]}=={"client14","canonical_client14"},"only four functions and two client modules")
 need(S["new_functions"]==0 and S["unchanged_files"]==103 and S["unchanged_clients"]==26,"complete exact change scope")
 need(S["expected_counts"]==COUNTS and S["diagnostic_original_counts"]=={k:D[k]for k in COUNTS}and I["functions"]==D["functions"]==4460 and I["limits"]==D["limits"]and len(D["limits"])==14,"all original limits; exact actual target and preserved historical counts")
 need(S["delta"]["external_calls"]==1 and S["delta"]["call_sites"]==4,"one imported dptr and three local getter call sites")
 metadata_correction(blobs,D,S)
 need(D["full_SOURCE_admission"]is None and D["qualification"]is None,"diagnostic endpoint carries no SOURCE qualification")
 for r in S["functions"]:
  a=r["whole_before"].encode();b=r["whole_after"].encode()
  need(pin(a)==r["before"]and pin(b)==r["after"],"whole HIA endpoints")
  edits(a,b,r["edits"]);raw=blobs[r["original_inverse"]["file"]];o=json.loads(raw)
  need(pin(raw)==ident(r["original_inverse"])and o["function"]==r["name"]and o["before"]==r["before"]and o["after"]==r["after"]and o["whole_before_utf8"]==r["whole_before"]and o["whole_after_utf8"]==r["whole_after"],"entire original HIA inverse retained")
  need([dict(before=e["before_utf8"],after=e["after_utf8"])for e in o["edits"]]==r["edits"],"every original root HIA edit retained")
 for r in S["clients"]:
  a=r["whole_before"].encode();b=r["whole_after"].encode();need(pin(a)==r["before"]and pin(b)==r["after"],"whole client endpoints");edits(a,b,r["exact_edits"])
  raw=blobs[r["original_inverse"]["file"]];o=json.loads(raw)
  need(pin(raw)==ident(r["original_inverse"])and o["whole_before_utf8"]==r["whole_before"]and o["whole_after_utf8"]==r["whole_after"]and o["before"]==r["before"]and o["after"]==r["after"],"entire original client inverse retained")
  need(len(r["exact_edits"])==3 and [dict(before=e["before_utf8"],after=e["after_utf8"])for e in o["edits"]]==r["exact_edits"],"all three exact original to-method spans")
  need(r["before"]==ident(I[r["role"]][r["path"]])and r["after"]==ident(D[r["role"]][r["path"]]),"both whole clients bind exact c6d8 and e09")
 need(pin(blobs["E09_MANIFEST.original.json"])==S["manifest"]==ident(D["source82"][MP]),"entire target manifest")
 return S,I,D
def metadata_correction(blobs,D,S):
 C=json.loads(blobs["DIAGNOSTIC_COUNT_CORRECTION.json"])
 need(pin(blobs["DIAGNOSTIC_COUNT_CORRECTION.json"])==S["diagnostic_index_metadata_correction"],"fixed full index correction record")
 need(C["original_index"]==pin(blobs["E09_DIAGNOSTIC_SOURCE_INDEX.original.json"])and C["original_canonical_index"]==pin(enc(D)),"preserved original full diagnostic index")
 need(C["edits"]==[dict(pointer="/external_calls",before=25249,after=25246)]and C["original_counts"]=={k:D[k]for k in COUNTS}and C["corrected_counts"]==COUNTS,"only one exact scalar correction")
 after=copy.deepcopy(D);need(after["external_calls"]==25249,"actual historical wrong scalar");after["external_calls"]=25246
 need(pin(enc(after))==C["derived_corrected_index"],"entire corrected metadata object identity")
 back=copy.deepcopy(after);back["external_calls"]=25249;need(back==D,"entire diagnostic index metadata inverse")
 need(all(after[g]==D[g]for g,_ in GROUPS)and C["physical_all110_byte_identities_unchanged"]is True and C["original_index_and_report_unchanged"]is True,"all110 original target byte identities retained")
 return dict(schema="r47.e09.exact-diagnostic-count-correction-proof.v1",record=pin(blobs["DIAGNOSTIC_COUNT_CORRECTION.json"]),before_index=D,after_index=after,original_raw_index=pin(blobs["E09_DIAGNOSTIC_SOURCE_INDEX.original.json"]),edits=C["edits"],whole_object_forward_inverse=True,all110_byte_identities_equal=True,actual_all64_census_required=True,diagnostic_qualification_transferred=False)
def body_transform(groups,S,reverse=False):
 result=clone(groups)
 for r in reversed(S["functions"])if reverse else S["functions"]:
  a,b=(r["whole_after"],r["whole_before"])if reverse else(r["whole_before"],r["whole_after"])
  for n in(RP,r["owner_path"]):result["source82"][n]=once(result["source82"][n],a.encode(),b.encode())
 for r in S["clients"]:
  a,b=(r["whole_after"],r["whole_before"])if reverse else(r["whole_before"],r["whole_after"])
  need(result[r["role"]][r["path"]]==a.encode(),"entire two-client module preimage")
  result[r["role"]][r["path"]]=once(result[r["role"]][r["path"]],a.encode(),b.encode())
 return result
def apply_product(C,M,groups,S,name,reverse=False):
 result=body_transform(groups,S,reverse)
 result["source82"][MP]=C.manifest(M,groups,result,name)
 return result
def feature_context(C,context,S,target_counts):
 M=context["M"];value=dict(context);F=copy.deepcopy(context["S"]);CLIENT=copy.deepcopy(context["CLIENT"])
 rows={r["name"]:r for r in F["functions"]};need(len(rows)==7 and set(rows)&set(NAMES)=={PUBLIC},"only the complete public function overlaps original seven")
 untouched={n:copy.deepcopy(r)for n,r in rows.items()if n!=PUBLIC}
 for r in S["functions"]:
  if r["name"]in rows:
   old=rows[r["name"]];need(old["whole_after"]==r["whole_before"]and old["after"]==r["before"],"whole public FP8-to-root interface")
   old["whole_after"]=r["whole_after"];old["after"]=copy.deepcopy(r["after"]);old["edits"]+=copy.deepcopy(r["edits"])
  else:
   need(context["getw"]["donor_parsed"]["definitions"][r["name"]]==r["whole_before"].encode(),"new root row starts at exact original ef9b function")
   F["functions"].append({k:copy.deepcopy(r[k])for k in("name","owner","before","after","whole_before","whole_after","edits")})
 for r in F["functions"]:
  edits(r["whole_before"].encode(),r["whole_after"].encode(),r["edits"])
  if r["name"]in untouched:need(r==untouched[r["name"]],"all six nonpublic FP8 rows unchanged")
 need(len(F["functions"])==10 and F["new_functions"]==context["S"]["new_functions"],"ten exact rows and unchanged one helper")
 F["root_component"]=dict(spec=INPUT_PINS["PATCH_SPEC.json"],parent=S["parent_index"],expected_diagnostic_index=S["expected_diagnostic_index"],exact_root_functions=list(NAMES),original_FP8_functions=7,combined_functions=10,existing_public_row_composed=True,new_helpers=0)
 by_role={r["role"]:r for r in CLIENT["clients"]}
 for r in S["clients"]:
  cr=by_role[r["role"]];need(cr["whole_after"]==r["whole_before"]and cr["after"]==r["before"]and len(cr["exact_edits"])==2,"whole current FP8 client and two exact original spans")
  original_backward=copy.deepcopy(cr["exact_edits"][1])
  cr["whole_after"]=r["whole_after"];cr["after"]=copy.deepcopy(r["after"]);cr["exact_edits"]+=copy.deepcopy(r["exact_edits"])
  need(len(cr["exact_edits"])==5 and cr["exact_edits"][1]==original_backward,"original backward edit index1 unchanged")
  edits(cr["whole_before"].encode(),cr["whole_after"].encode(),cr["exact_edits"])
 CLIENT["root_component"]=dict(spec=INPUT_PINS["PATCH_SPEC.json"],original_edits_per_role=2,root_to_edits_per_role=3,backward_edit_index_unchanged=1,other26_files_unchanged=True)
 name=json.loads(context["after"]["source82"][MP])["name"]+"-root-complex-semantic-corner"
 after=apply_product(C,M,context["after"],S,name)
 fp8=apply_product(C,M,context["fp8"],S,name)
 need(C.apply_getters(context,fp8)["source82"][RP]==after["source82"][RP],"root feature and exact32 commute as complete runtime bytes")
 parsed=M.parse_source(after["source82"][RP]);original=context["physical_parsed"]
 need(set(parsed["definitions"])==set(original["definitions"])and parsed["signatures"]==original["signatures"],"complete current feature names and ABI retained")
 need({n for n,b in original["definitions"].items()if parsed["definitions"][n]!=b}==set(NAMES),"only exact root four feature bodies differ")
 value.update(S=F,CLIENT=CLIENT,after=after,fp8=fp8,physical_parsed=parsed,root_names=set(NAMES),root_spec=S,root_component=F["root_component"],ordinary_feature_names={r["name"]for r in F["functions"]},counts=dict(target_counts))
 need(value["fp8_names"]==context["fp8_names"]and value["fp8_owners"]==context["fp8_owners"],"original FP8 provenance retained separately")
 need({r["owner"]for r in S["functions"]}<=value["fp8_owners"],"all three root owners already present in exact original FP8 physical owner set")
 return value
def prepare(C,JI,context,J,blobs,original_fixed):
 need(pin(original_fixed["FP8_SPEC.json"])==C.CONTROL_PINS["FP8_SPEC.json"]and pin(original_fixed["FP8_CLIENT_SPEC.json"])==C.CONTROL_PINS["FP8_CLIENT_SPEC.json"],"complete immutable original FP8 spec inputs")
 need(json.loads(original_fixed["FP8_SPEC.json"])==context["S"]and json.loads(original_fixed["FP8_CLIENT_SPEC.json"])==context["CLIENT"],"all original FP8 objects equal their complete raw inputs")
 S,I,D=fixed_inputs(blobs);M=context["M"];parent=J["after"];groups_equal_pins(parent,I)
 need(I["full_SOURCE_admission"]=="PASS_ORIGINAL64_14_FIVE_GROUPS_AND_ALL_QUERY_COMPONENT_MODELS"and I["actual_source"]is True,"fixed completed c6d8 identity only")
 need(set(NAMES).isdisjoint(context["getter_names"]|{JI.QUERY})and JI.OWNER not in {r["owner_path"]for r in S["functions"]},"four root bodies disjoint from both query functions and all32 getters")
 manifest=json.loads(blobs["E09_MANIFEST.original.json"]);name=manifest["name"]
 after=apply_product(C,M,parent,S,name);need(after["source82"][MP]==blobs["E09_MANIFEST.original.json"],"full regenerated target manifest exact")
 groups_equal_pins(after,D);need(pin(after["source82"][RP])==S["expected_runtime"],"entire fixed e09 runtime")
 original_name=json.loads(parent["source82"][MP])["name"]
 restored=apply_product(C,M,after,S,original_name,True);need(restored==parent,"whole110 inverse to exact c6d8")
 roundtrip=apply_product(C,M,restored,S,name);need(roundtrip==after,"whole110 forward to exact target")
 feature=feature_context(C,context,S,COUNTS)
 alternate=JI.apply(J,feature["after"]);alternate["source82"][MP]=C.manifest(M,parent,alternate,name)
 need(alternate==after,"both allowed orders root-after-FP8 then query versus query then root, full110 equal")
 need(JI.apply(J,after,True)["source82"][RP]==feature["after"]["source82"][RP],"whole query inverse retains all four current root functions")
 parsed=M.parse_source(after["source82"][RP]);old=J["parsed"]
 need(set(parsed["definitions"])==set(old["definitions"])and len(parsed["definitions"])==4460 and parsed["signatures"]==old["signatures"],"same complete4460 physical function names and ABI")
 need({n for n,b in old["definitions"].items()if parsed["definitions"][n]!=b}==set(NAMES),"exactly four complete changed functions from c6d8")
 for n,b in old["definitions"].items():
  if n not in NAMES:need(parsed["definitions"][n]==b and parsed["calls"][n]==old["calls"][n],"all4456 other complete bodies/calls identical")
 for r in S["functions"]:
  header=parent["source82"][RP].split(b"\n",1)[0]+b"\n"
  a=M.parse_source(header+r["whole_before"].encode());b=M.parse_source(header+r["whole_after"].encode())
  need(set(a["definitions"])==set(b["definitions"])=={r["name"]}and a["signatures"]==b["signatures"],"whole function parser and ABI")
  need(a["definitions"][r["name"]]==r["whole_before"].encode()and b["definitions"][r["name"]]==r["whole_after"].encode(),"whole parsed body binding")
  need(b["blocks"]-a["blocks"]==r["block_delta"]and b["instructions"]-a["instructions"]==r["instruction_delta"]and len(M.CALL.findall(r["whole_after"].encode()))-len(M.CALL.findall(r["whole_before"].encode()))==r["call_delta"],"each exact independent structural delta")
 need({k:parsed[k]for k in("functions","blocks","instructions")}=={k:COUNTS[k]for k in("functions","blocks","instructions")},"complete target aggregate counts")
 owner_rows=[];external_delta=0
 for path in sorted({r["owner_path"]for r in S["functions"]}):
  a=parent["source82"][path];b=after["source82"][path];pa=M.parse_source(a,unit=True);pb=M.parse_source(b,unit=True)
  names={r["name"]for r in S["functions"]if r["owner_path"]==path}
  need(pa["signatures"]==pb["signatures"]and pa["imports"]==pb["imports"]and pa["exports"]==pb["exports"]and set(pa["definitions"])==set(pb["definitions"]),"all three owner ABI/exports/imports/definitions unchanged")
  need({n for n,v in pa["definitions"].items()if v!=pb["definitions"][n]}==names,"only declared owner definitions changed")
  for n,v in pa["definitions"].items():
   if n not in names:need(pb["definitions"][n]==v and pb["calls"][n]==pa["calls"][n],"all remaining owner bodies and calls identical")
  before_external=sum(n.decode()in pa["imports"]for n in M.CALL.findall(a));after_external=sum(n.decode()in pb["imports"]for n in M.CALL.findall(b));delta=after_external-before_external
  external_delta+=delta
  owner=Path(path).stem;want=json.loads(blobs["DIAGNOSTIC_COUNT_CORRECTION.json"])["expected_owner_imported_occurrences"][owner]
  need(want==dict(before=before_external,after=after_external),"independent exact original imported occurrence endpoints")
  owner_rows.append(dict(path=path,before=pin(a),after=pin(b),changed_functions=sorted(names),signatures=len(pb["signatures"]),imported_occurrences_before=before_external,imported_occurrences_after=after_external,external_call_delta=delta,whole_before_utf8=a.decode(),whole_after_utf8=b.decode()))
 need(external_delta==1 and I["external_calls"]+external_delta==COUNTS["external_calls"]==25246,"one actual imported occurrence; original diagnostic25249 preserved")
 need(parent["source82"][JI.OWNER]==after["source82"][JI.OWNER],"entire current query8106 owner unchanged")
 changed={g:sorted(n for n,b in parent[g].items()if after[g][n]!=b)for g,_ in GROUPS}
 need(changed["source82"]==S["expected_changed_source_files"]and changed["client14"]==changed["canonical_client14"]==["heptatorch/_tensor.py"]and sum(map(len,changed.values()))==7,"seven exact changed physical files and103 unchanged")
 for r in S["clients"]:need(feature["after"][r["role"]]==after[r["role"]],"whole current clients in semantic and physical corners equal")
 qj=dict(J);qj.update(after=after,parsed=parsed)
 relation=dict(schema="r47.e09.complete-source-component-relation.v1",parent_index=S["parent_index"],diagnostic_index=S["expected_diagnostic_index"],before_files=describe(parent),after_files=describe(after),functions=S["functions"],clients=S["clients"],owner_rows=owner_rows,counts=COUNTS,diagnostic_count_correction=metadata_correction(blobs,D,S),delta=S["delta"],changed_files=changed,all110_forward_inverse=True,all103_other_files_byte_equal=True,all26_other_clients_byte_equal=True,all4456_other_current_functions_and_calls_equal=True,all4460_original_ABI_equal=True,root_after_FP8_dependency_explicit=True,both_permitted_query_root_orders_equal=True,query_whole_owner_unchanged=True,diagnostic_qualification_transferred=False,source_qualification=None,native_qualification=None)
 model_relation=dict(schema="r47.e09.complete-owner19-client-composition.v1",original_FP8_spec=dict(pin(original_fixed["FP8_SPEC.json"]),whole_utf8=original_fixed["FP8_SPEC.json"].decode()),current_feature_spec=dict(pin(enc(feature["S"])),whole_utf8=enc(feature["S"]).decode()),original_FP8_client_spec=dict(pin(original_fixed["FP8_CLIENT_SPEC.json"]),whole_utf8=original_fixed["FP8_CLIENT_SPEC.json"].decode()),current_client_spec=dict(pin(enc(feature["CLIENT"])),whole_utf8=enc(feature["CLIENT"]).decode()),original_owner9_functions_retained=True,feature10_rows=True,combined_owner19_rows_required=True,unchanged_helpers4=True,original_backward_edit_index1_unchanged=True,all_original_model_callables_and_populations_required=True)
 return dict(S=S,parent=clone(parent),parent_index=I,parent_index_raw=blobs["C6D8_SOURCE_INDEX.original.json"],target_index=D,after=after,parsed=parsed,feature=feature,query=qj,composition=relation,model_relation=model_relation)
def project(C,JI,E,fixed,physical_runtime):
 feature=E["feature"];J=E["query"]
 need(physical_runtime==E["after"]["source82"][RP],"one complete actual current runtime")
 back=JI.query_body_apply(J,physical_runtime,True)
 need(back==feature["after"]["source82"][RP],"whole query inverse reaches exact independently composed root feature runtime")
 need(JI.query_body_apply(J,back)==physical_runtime,"whole query forward regenerates all physical runtime bytes")
 semantic,prior=C.model_view(feature,fixed,back)
 p=feature["M"].parse_source(semantic)
 need(set(p["definitions"])==set(E["parsed"]["definitions"])and p["signatures"]==E["parsed"]["signatures"]and len(p["definitions"])==4460,"all4460 names and ABI exact")
 excluded=set(feature["getter_names"])|{JI.QUERY}
 for n,b in E["parsed"]["definitions"].items():
  if n not in excluded:need(p["definitions"][n]==b and p["calls"][n]==E["parsed"]["calls"][n],"all4427 ordinary nonquery/nongetter physical HIA bodies and calls retained")
 for r in E["S"]["functions"]:need(p["definitions"][r["name"]]==r["whole_after"].encode(),"all four current root bodies retained in actual original models")
 rows={}
 for name in(JI.READER,JI.QUERY):
  rows[name]=dict(physical=pin(E["parsed"]["definitions"][name]),query_inverse=pin(feature["physical_parsed"]["definitions"][name]),whole_physical_utf8=E["parsed"]["definitions"][name].decode(),whole_query_inverse_utf8=feature["physical_parsed"]["definitions"][name].decode())
 proof=dict(schema="r47.e09.exact-query32-current-semantic-view.v1",physical_runtime=pin(physical_runtime),query_inverse_runtime=pin(back),semantic_runtime=pin(semantic),whole_query_bodies=rows,original_complete32_P8_projection=prior,root_component=INPUT_PINS["PATCH_SPEC.json"],all_four_root_bodies_remain_physical=True,all4427_nonquery_nongetter_complete_bodies_and_calls_identical=True,all4460_names_and_ABI_retained=True,original_complete_P8_36_entry_table_unchanged=True,whole_query_then32_inverse_verified=True,whole_forward_regenerates_physical=True,query_complete_models_required=True,physical110_64_ABI_DAG_SSA_CFG_never_projected=True,full_SOURCE_admission=None,native_qualification=None)
 return semantic,proof
def negatives(C,JI,E,fixed):
 raw=E["after"]["source82"][RP];reader=E["parsed"]["definitions"][JI.READER];query=E["parsed"]["definitions"][JI.QUERY]
 samples=[("already_query_projected_runtime",E["feature"]["after"]["source82"][RP]),("unknown_reader_callee",once(raw,reader,reader.replace(b'"function":"object_address"',b'"function":"unapproved_object_address"',1))),("changed_complete_query",once(raw,query,query+b"\n")),("extra_namespace_body",raw+b"fn runtime__query96_unknown() -> () effects() entry(b0)\nblock b0()\n  ret()\nend\n")]
 result=[]
 for n,b in samples:
  need(b!=raw,"actual unsupported complete runtime")
  try:project(C,JI,E,fixed,b)
  except AssertionError:result.append(dict(name=n,input=pin(b),rejected=True))
  else:raise AssertionError("unsupported query projection accepted "+n)
 original=C.projection_negative_controls(E["feature"],fixed)
 need(len(original["negative_controls"])==4 and all(r["rejected"]for r in original["negative_controls"]),"all four original32 controls with current whole root feature")
 return dict(schema="r47.e09.exact-query32-projection-boundaries.v1",query_negative_controls=result,original32_controls=original,actual_negative_controls=8,all_original_rejections_retained=True,current_root_feature_in_every_positive_corner=True,HIA_model_executed=False,native_executed=False)
def inverse(C,E,index):
 groups_equal_pins(E["after"],index);rows={}
 for g,c in GROUPS:
  rows[g]={}
  for n,b in E["parent"][g].items():
   a=E["after"][g][n];changed=a!=b;r=dict(before=pin(b),after=pin(a),changed=changed,unchanged_bytes_source="candidate"if not changed else None)
   if changed:r.update(before_utf8=b.decode(),after_utf8=a.decode())
   rows[g][n]=r
 value=dict(schema="r47.e09.complete110-source-inverse.v1",before_index=E["parent_index"],after_index=index,groups=rows,complete_root_spec=E["S"],root_component=INPUT_PINS["PATCH_SPEC.json"],changed_functions=list(NAMES),changed_files=E["composition"]["changed_files"],all103_other_files_byte_equal=True,all26_other_clients_byte_equal=True,all110_forward_inverse=True)
 need(restore(C,E,value,E["after"])==E["parent"],"all110 executable inverse")
 need(forward(C,E,value,E["parent"])==E["after"],"all110 executable forward")
 return value
def restore(C,E,value,current):
 groups_equal_pins(current,value["after_index"]);M=E["feature"]["M"]
 result=apply_product(C,M,current,value["complete_root_spec"],json.loads(E["parent"]["source82"][MP])["name"],True)
 for g,c in GROUPS:
  need(set(value["groups"][g])==set(current[g])and len(current[g])==c,"complete inverse membership")
  for n,a in current[g].items():
   r=value["groups"][g][n];need(pin(a)==r["after"]and pin(result[g][n])==r["before"],"whole inverse file pins")
   if r["changed"]:need(a==r["after_utf8"].encode()and result[g][n]==r["before_utf8"].encode(),"whole changed before and after")
   else:need(a==result[g][n]and r["before"]==r["after"]and r["unchanged_bytes_source"]=="candidate","complete unchanged member")
 groups_equal_pins(result,value["before_index"]);return result
def forward(C,E,value,parent):
 groups_equal_pins(parent,value["before_index"]);M=E["feature"]["M"]
 result=apply_product(C,M,parent,value["complete_root_spec"],json.loads(E["after"]["source82"][MP])["name"])
 for g,c in GROUPS:
  for n,b in parent[g].items():
   r=value["groups"][g][n];need(pin(b)==r["before"]and pin(result[g][n])==r["after"],"whole forward file pins")
   if r["changed"]:need(b==r["before_utf8"].encode()and result[g][n]==r["after_utf8"].encode(),"whole forward bytes")
   else:need(b==result[g][n],"whole unchanged forward bytes")
 groups_equal_pins(result,value["after_index"]);return result
