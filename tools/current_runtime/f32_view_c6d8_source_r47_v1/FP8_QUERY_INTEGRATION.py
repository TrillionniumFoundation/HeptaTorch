"""Exact FP8 plus original query8106 component composition.
Physical source is never projected. Original semantic and query-model corners
are named explicitly, checked as complete dictionaries, and have whole inverses.
"""
import copy,hashlib,json,types
from pathlib import Path
RP="tools/current_runtime/source/runtime.hepta"
MP="tools/current_runtime/source/manifest.json"
OWNER="tools/current_runtime/source/units/scan3920v1_27.hepta"
READER="r43_local_getw_scan3920v1_27"
QUERY="native_f32_graph_external_owner_r46_v1"
PARENT={"bytes":43784,"sha256":"ba7628698a3aa3e64363cf824a6213aece5bfb2e3333224507f8a26c6a956ff4"}
PARENT_RUNTIME={"bytes":15645515,"sha256":"aae65cc9dd64336425e2f126032688c4ae12db8072d5afe5b2e1215f92a0cef3"}
BEFORE_UNIT={"bytes":694816,"sha256":"ead721fd16c4440c6f034177d836b8e04033098870bf97d41c5303110aa65304"}
AFTER_UNIT={"bytes":697806,"sha256":"41b4c51593545b5885cd8c488061a88992b5c8d136f696d1e173a539721ca66e"}
PARENT_COUNTS=dict(functions=4460,blocks=44254,instructions=211075,external_calls=25246,unit_count=64)
COUNTS=dict(functions=4460,blocks=44254,instructions=211151,external_calls=25245,unit_count=64)
GROUPS=(("source82",82),("client14",14),("canonical_client14",14))
QUERY_CONTROL={"bytes":19195,"sha256":"96bfa428b4183e7f721eb8115dfe1b3aafbf543c2a01ccd62c32ab2853d0ecad"}
QUERY_INPUTS={"bytes":25014,"sha256":"354f7bc75043849d5e28565879e8b1ffe6d0807883ec8ce2b1449cdacfaf78f6"}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):
 need(type(b)is bytes,"whole bytes");return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(v):return {k:v[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def clone(g):return {k:dict(v)for k,v in g.items()}
def describe(g):return {k:{n:pin(b)for n,b in v.items()}for k,v in g.items()}
def once(raw,a,b):
 need(type(raw)is bytes and a and a!=b and raw.count(a)==1,"one exact complete original body")
 at=raw.index(a);need(b not in raw[:at]and b not in raw[at+len(a):],"new complete body absent elsewhere")
 out=raw[:at]+b+raw[at+len(a):]
 need(out.count(b)==1 and out.replace(b,a,1)==raw,"whole forward and inverse")
 return out
def module(name,raw):
 m=types.ModuleType("_fp8_query_"+name);m.__file__=name+".py"
 exec(compile(raw,m.__file__,"exec"),m.__dict__);return m
def fixed_modules(fixed,config_raw):
 need(pin(config_raw)==QUERY_INPUTS,"exact corrected query V2 input manifest")
 expected=json.loads(config_raw)["files"];need(len(expected)==163 and set(fixed)==set(expected),"all163 original query inputs")
 for n,r in expected.items():need(pin(fixed[n])==ident(r),"complete query control "+n)
 need(pin(fixed["QUERY96_COMBINED_INTEGRATION.py"])==QUERY_CONTROL,"correct original query V2 complete callable")
 names={"Q":"QUERY96_COMBINED_INTEGRATION.py","Original":"QUERY96_INTEGRATION.py","Loop":"QUERY96_LOOP_INTEGRATION.py",
 "QT":"unroll/TRANSFORM.py","LT":"loop/TRANSFORM.py","DT":"directory/TRANSFORM.py",
 "Physical":"GETW32_DPTR_PHYSICAL_GATE.py","UM":"unroll/MODEL.py","LV":"loop/VERIFY.py","DM":"directory/MODEL.py"}
 return {k:module(k,fixed[n])for k,n in names.items()}
def query_body_apply(J,raw,reverse=False):
 S,L,D=J["US"],J["LS"],J["DS"];r=S["functions"][READER]
 if reverse:
  raw=J["mods"]["DT"].apply(raw,D,True,True)[0]
  raw=J["mods"]["LT"].apply(raw,L,True)[0]
  return once(raw,r["after"]["whole_utf8"].encode(),r["before"]["whole_utf8"].encode())
 raw=once(raw,r["before"]["whole_utf8"].encode(),r["after"]["whole_utf8"].encode())
 raw=J["mods"]["LT"].apply(raw,L)[0]
 return J["mods"]["DT"].apply(raw,D,True)[0]
def apply(J,groups,reverse=False):
 v=clone(groups)
 for n in(RP,OWNER):v["source82"][n]=query_body_apply(J,v["source82"][n],reverse)
 return v
def check_groups(groups,index):
 need(set(groups)=={g for g,_ in GROUPS},"complete three roles")
 for g,count in GROUPS:
  need(len(groups[g])==count and set(groups[g])==set(index[g]),"full membership "+g)
  for n,b in groups[g].items():need(pin(b)==ident(index[g][n]),"whole file "+g+"/"+n)
def prepare(C,context,fixed,config_raw,parent_index_raw):
 mods=fixed_modules(fixed,config_raw);M=context["M"];parent=context["after"]
 need(pin(parent_index_raw)==PARENT and pin(parent["source82"][RP])==PARENT_RUNTIME,"fixed complete FP8 source endpoint")
 I=json.loads(parent_index_raw);check_groups(parent,I)
 need({k:I[k]for k in PARENT_COUNTS}==PARENT_COUNTS and I["limits"]==M.LIMITS,"parent full source counts and14 limits")
 need(I["full_SOURCE_admission"]=="PASS_ORIGINAL64_14_AND_FIVE_COMPLETE_ORIGINAL_SEMANTIC_GROUPS"and I["actual_source"]is True,"fixed actual parent identity; no qualification inheritance")
 need(context["physical_parsed"]["definitions"]==M.parse_source(parent["source82"][RP])["definitions"],"complete original FP8 parsed dictionary")
 US=json.loads(fixed["unroll/SPEC.json"]);LS=json.loads(fixed["loop/SPEC.json"]);DS=json.loads(fixed["directory/SPEC.json"])
 mods["QT"].verify_spec(US);structural=mods["DT"].verify(DS,US,LS)
 need(US["function"]==READER and LS["function"]==QUERY and DS["function"]==QUERY,"exact two query functions")
 need(QUERY not in context["getter_names"]|set(context["fp8_names"])and READER in context["getter_names"]and READER not in context["fp8_names"],"exact getter overlap and no FP8 whole-function overlap")
 need("scan3920v1_27"not in context["fp8_owners"]and context["owner_paths"]["scan3920v1_27"]==OWNER,"query owner not a FP8 owner")
 need(pin(parent["source82"][OWNER])==BEFORE_UNIT,"exact complete parent query owner")
 J=dict(mods=mods,US=US,LS=LS,DS=DS,structural=structural,parent=clone(parent),parent_index=I,parent_index_raw=parent_index_raw)
 names={"getw":US["canonical"],**US["dependencies"],"dptr":DS["directory_function"]}
 for n,r in names.items():
  body=r["whole_utf8"].encode();need(context["physical_parsed"]["definitions"][n]==body,"all original query helpers exact in current FP8 runtime")
  need(pin(body)==ident(r.get("pin",r)),"whole helper pin")
 before_defs=context["physical_parsed"]["definitions"]
 need(before_defs[READER]==US["functions"][READER]["before"]["whole_utf8"].encode()and before_defs[QUERY]==LS["before"]["whole_utf8"].encode(),"both full current before bodies")
 left=apply(J,parent);manifest_name=json.loads(parent["source82"][MP])["name"]
 left["source82"][MP]=C.manifest(M,parent,left,manifest_name)
 getter=context["getw"]["after"]
 gr,gu,original_unroll=mods["QT"].apply(getter["source82"][RP],getter["source82"][OWNER],US)
 right=clone(getter);right["source82"][RP]=gr;right["source82"][OWNER]=gu
 for n in(RP,OWNER):
  right["source82"][n]=mods["LT"].apply(right["source82"][n],LS)[0]
  right["source82"][n]=mods["DT"].apply(right["source82"][n],DS,True)[0]
 query_corner=clone(right);context["G"].manifest_for(context["U"],M,getter,query_corner)
 need(pin(query_corner["source82"][RP])==mods["Q"].RUNTIME and pin(query_corner["source82"][OWNER])==mods["Q"].UNIT,"complete independent published query runtime and owner")
 right=C.apply_fp8(context,query_corner);right["source82"][MP]=C.manifest(M,parent,right,manifest_name)
 need(left==right,"all110 both complete FP8/query orders")
 need(left["source82"][OWNER]==query_corner["source82"][OWNER]and pin(left["source82"][OWNER])==AFTER_UNIT,"same full physical8106 owner")
 parsed=M.parse_source(left["source82"][RP])
 need(set(parsed["definitions"])==set(before_defs)and parsed["signatures"]==context["physical_parsed"]["signatures"],"all4460 exact original names ABI effects")
 need({n for n,b in before_defs.items()if b!=parsed["definitions"][n]}=={READER,QUERY},"only two whole bodies changed from actual FP8")
 for n,b in before_defs.items():
  if n not in(READER,QUERY):need(parsed["definitions"][n]==b and parsed["calls"][n]==context["physical_parsed"]["calls"][n],"all4458 other whole bodies/calls identical")
 need(parsed["definitions"][READER]==US["functions"][READER]["after"]["whole_utf8"].encode()and parsed["definitions"][QUERY]==DS["direct_loop_after"]["whole_utf8"].encode(),"both exact final query bodies")
 need({k:parsed[k]for k in("functions","blocks","instructions")}=={k:COUNTS[k]for k in("functions","blocks","instructions")},"independent final whole aggregate counts")
 changed={n for n,b in parent["source82"].items()if left["source82"][n]!=b}
 need(changed=={RP,MP,OWNER},"only three complete source members change")
 for g,_ in GROUPS:
  need(set(left[g])==set(parent[g]),"all110 names")
  if g!="source82":need(left[g]==parent[g],"all28 current client bytes unchanged")
 back=apply(J,left,True);back["source82"][MP]=parent["source82"][MP]
 need(back==parent,"full110 query inverse to actual FP8 parent")
 alternate=C.apply_fp8(context,left,True);alternate["source82"][MP]=query_corner["source82"][MP]
 need(alternate==query_corner,"full110 inverse FP8 to original query corner")
 restored=apply(J,query_corner,True);restored["source82"][MP]=getter["source82"][MP]
 need(restored==getter,"full110 inverse query then original getter corner")
 context["counts"]=dict(PARENT_COUNTS)
 J.update(after=left,parsed=parsed,query_corner=query_corner,original_unroll=original_unroll,
  composition=dict(schema="r47.fp8-query8106.complete110-composition.v1",parent_index=PARENT,before_files=describe(parent),after_files=describe(left),
   independent_query_corner=describe(query_corner),original_unroll=original_unroll,directory_structural=structural,
   both_complete110_orders_equal=True,both_complete110_inverses_equal=True,changed_functions=[READER,QUERY],
   other4458_bodies_and_calls_unchanged=True,changed_source_files=sorted(changed),all28_clients_unchanged=True,
   original32_and_FP8_component_not_modified=True,physical_source_not_projected=True,native_qualification=None))
 return J
def project(C,context,J,fixed,physical_runtime):
 need(physical_runtime==J["after"]["source82"][RP],"whole fixed current physical runtime")
 back=query_body_apply(J,physical_runtime,True)
 need(back==context["after"]["source82"][RP]and pin(back)==PARENT_RUNTIME,"complete query inverse restores exact actual FP8 runtime")
 need(query_body_apply(J,back)==physical_runtime,"complete query forward regenerates exact physical bytes")
 semantic,prior=C.model_view(context,fixed,back)
 p=context["M"].parse_source(semantic)
 need(set(p["definitions"])==set(J["parsed"]["definitions"])and len(p["definitions"])==4460,"same entire model/physical function population")
 excluded=set(context["getter_names"])|{QUERY}
 for n,b in J["parsed"]["definitions"].items():
  if n not in excluded:need(p["definitions"][n]==b and p["calls"][n]==J["parsed"]["calls"][n],"all4427 ordinary nonquery bodies/calls remain physically exact")
 rows={}
 for name in(READER,QUERY):
  rows[name]=dict(physical=pin(J["parsed"]["definitions"][name]),fp8_parent=pin(context["physical_parsed"]["definitions"][name]),
   whole_physical_utf8=J["parsed"]["definitions"][name].decode(),whole_parent_utf8=context["physical_parsed"]["definitions"][name].decode())
 return semantic,dict(schema="r47.fp8-query8106.exact-semantic-projection.v1",physical_runtime=pin(physical_runtime),query_inverse_runtime=PARENT_RUNTIME,
  semantic_runtime=pin(semantic),query_whole_bodies=rows,original_complete32_P8_projection=prior,
  all4427_nonquery_nongetter_complete_bodies_and_calls_identical=True,all4460_names_and_ABI_retained=True,
  original_complete_P8_36_entry_table_unchanged=True,all_FP8_HIA_bodies_and_helper_remain_physical=True,
  whole_query_then32_inverse_verified=True,whole_forward_regenerates_physical=True,query_complete_models_required=True,
  physical110_64_ABI_DAG_SSA_CFG_never_projected=True,full_SOURCE_admission=None,native_qualification=None)
def negatives(C,context,J,fixed):
 raw=J["after"]["source82"][RP];reader=J["parsed"]["definitions"][READER];query=J["parsed"]["definitions"][QUERY]
 samples=[("already_query_projected_runtime",context["after"]["source82"][RP]),
 ("unknown_reader_callee",once(raw,reader,reader.replace(b'"function":"object_address"',b'"function":"unapproved_object_address"',1))),
 ("changed_complete_query",once(raw,query,query+b"\n")),
 ("extra_namespace_body",raw+b"fn runtime__query96_unknown() -> () effects() entry(b0)\nblock b0()\n  ret()\nend\n")]
 result=[]
 for n,b in samples:
  need(b!=raw,"actual unsupported full runtime")
  try:project(C,context,J,fixed,b)
  except AssertionError:result.append(dict(name=n,input=pin(b),rejected=True))
  else:raise AssertionError("unsupported query projection accepted "+n)
 original=C.projection_negative_controls(context,fixed)
 need(len(original["negative_controls"])==4 and all(r["rejected"]for r in original["negative_controls"]),"all four original32 rejection controls unchanged")
 return dict(schema="r47.fp8-query8106.projection-boundaries.v1",query_negative_controls=result,original32_controls=original,
  actual_negative_controls=8,all_original_rejections_retained=True,HIA_model_executed=False,native_executed=False)
def inverse(J,index):
 check_groups(J["after"],index);rows={}
 for g,count in GROUPS:
  rows[g]={}
  for n,b in J["parent"][g].items():
   a=J["after"][g][n];changed=a!=b
   row=dict(before=pin(b),after=pin(a),changed=changed,unchanged_bytes_source="candidate"if not changed else None)
   if changed:row.update(before_utf8=b.decode(),after_utf8=a.decode())
   rows[g][n]=row
 value=dict(schema="r47.fp8-query8106.complete110-executable-inverse.v1",before_index=J["parent_index"],after_index=index,
  groups=rows,complete_query_specifications=dict(unroll=J["US"],loop=J["LS"],directory=J["DS"]),all28_clients_unchanged=True,
  changed_files=[RP,MP,OWNER],changed_functions=[READER,QUERY],all110_forward_inverse=True,
  unchanged_members_restored_from_full_candidate_bytes_with_both_pins=True)
 need(restore(J,value,J["after"])==J["parent"],"all110 executable inverse")
 need(forward(J,value,J["parent"])==J["after"],"all110 executable forward")
 return value
def restore(J,value,candidate):
 check_groups(candidate,value["after_index"]);out=clone(candidate)
 for g,count in GROUPS:
  need(set(value["groups"][g])==set(candidate[g])and len(candidate[g])==count,"all110 inverse membership")
  for n,a in candidate[g].items():
   r=value["groups"][g][n];need(pin(a)==r["after"],"whole inverse after bytes")
   if r["changed"]:
    need(a==r["after_utf8"].encode(),"complete changed after")
    b=query_body_apply(J,a,True)if g=="source82"and n in(RP,OWNER)else r["before_utf8"].encode()
    need(b==r["before_utf8"].encode(),"complete changed before")
   else:
    need(r["before"]==r["after"]and r["unchanged_bytes_source"]=="candidate","explicit unchanged member source");b=a
   need(pin(b)==r["before"],"whole restored before");out[g][n]=b
 check_groups(out,value["before_index"]);return out
def forward(J,value,parent):
 check_groups(parent,value["before_index"]);out=clone(parent)
 for g,count in GROUPS:
  for n,b in parent[g].items():
   r=value["groups"][g][n]
   if r["changed"]:
    need(b==r["before_utf8"].encode(),"complete forward before")
    a=query_body_apply(J,b)if g=="source82"and n in(RP,OWNER)else r["after_utf8"].encode()
    need(a==r["after_utf8"].encode(),"complete forward after")
   else:a=b
   need(pin(a)==r["after"],"whole generated after");out[g][n]=a
 check_groups(out,value["after_index"]);return out
def replay_query_groups(C,context,J,fixed,here,out,read,put,packed,mark):
 U,M,G=context["U"],context["M"],context["G"];mods=J["mods"];Q=mods["Q"];C32=context["getw"]
 result=Q.prepare(U,M,G,C32,fixed,mods["QT"],mods["Original"],mods["Loop"],mods["LT"],mods["DT"],mods["Physical"])
 need(result["after"]==J["query_corner"],"entire110 original query model/reference corner equals independent composition")
 raw,units,summary=G.original_gate(M,result["after"],Path(out)/"query-reference")
 rows,external,gate=Q.physical_gate(result,G,C32,M,raw,units,summary)
 need(external==25196,"original query reference cross-unit formula")
 restored,parsed,projection=Q.project(result,G,C32,M,raw)
 need(restored==context["parent"]["source82"][RP],"whole original query and32 inverse reaches exact ef9b runtime")
 names={READER,QUERY,"getw","dptr",*J["US"]["dependencies"],*C32["S7"]["functions"],*C32["S7"]["dependencies"]}
 bindings={}
 for n in sorted(names):
  a=J["parsed"]["definitions"][n];b=result["parsed"]["definitions"][n]
  need(a==b and J["parsed"]["signatures"][n]==result["parsed"]["signatures"][n],"entire actual joint query-model closure "+n)
  bindings[n]=dict(physical=pin(a),reference=pin(b),whole_utf8=a.decode())
 view=J["view_component"];view_before=view["T"].apply_runtime(J["after"]["source82"][OWNER],view["S"],True)
 need(result["after"]["source82"][OWNER]==view_before,"complete current physical owner with only the exact two view bodies reversed equals original query reference")
 need(view["T"].apply_runtime(view_before,view["S"])==J["after"]["source82"][OWNER],"whole actual physical owner reconstructed by exact view component")
 view_relation=dict(before=dict(pin(view_before),whole_utf8=view_before.decode()),after=dict(pin(J["after"]["source82"][OWNER]),whole_utf8=J["after"]["source82"][OWNER].decode()),complete_view_specification=view["S"],all_executed_query_helpers_identical=True,view_model_required_separately=True)
 outputs={}
 original7=G.replay7(C32,U,Path(here),Path(out),fixed,put,read)
 seven=Q.bind_seven(result,C32,G,original7)
 outputs["seven"]=put(Path(out)/"COMPLETE_SEVEN_BINDING.json",seven);mark("query_child_original1302_and8_passed")
 ur,ub=Q.replay_full_HIA(result,U,M,mods["UM"],fixed)
 need(enc(json.loads(ur))==ur,"complete canonical202 result serialization retained")
 outputs["unroll_model"]=packed(Path(out)/"UNROLL202_COMPLETE.json.zlib",json.loads(ur))
 outputs["unroll_binding"]=put(Path(out)/"UNROLL202_BINDING.json",ub);mark("query_child_original202_and5_passed")
 lr,lb=Q.replay_loop(result,U,mods["LV"],fixed)
 need(enc(json.loads(lr))==lr,"complete canonical2304 result serialization retained")
 outputs["loop_model"]=packed(Path(out)/"LOOP2304_COMPLETE.json.zlib",json.loads(lr))
 outputs["loop_binding"]=put(Path(out)/"LOOP2304_BINDING.json",lb);mark("query_child_original2304_and6_passed")
 dr,db=Q.replay_directory(result,U,mods["DM"],fixed,ur)
 need(enc(json.loads(dr))==dr,"complete canonical338 result serialization retained")
 outputs["directory_model"]=packed(Path(out)/"DIRECTORY338_COMPLETE.json.zlib",json.loads(dr))
 outputs["directory_binding"]=put(Path(out)/"DIRECTORY338_BINDING.json",db);mark("query_child_original338_and6_passed")
 outputs["complete_reference_relations"]=packed(Path(out)/"ORIGINAL_QUERY_REFERENCE_RELATIONS.json.zlib",
  dict(physical_gate=gate,unit_rows=rows,query_projection=projection,composition=result["relation"],manifest=result["manifest_relation"],
       original_unroll_relation=result["unroll"]["relation"],all_executed_bodies=bindings,complete_view_owner_inverse=view_relation))
 for n,b in fixed.items():need(read(Path(here)/n)==b,"all163 original query controls unchanged")
 return dict(schema="r47.fp8-query8106.complete-query-model-binding.v1",status="PASS_ALL_ORIGINAL_QUERY_AND_SEVEN_POPULATIONS",
  physical_runtime=pin(J["after"]["source82"][RP]),physical_owner=pin(J["after"]["source82"][OWNER]),
  reference_runtime=pin(raw),all_actual_model_bodies_and_ABI_exact=bindings,reference_all110_equal_independent_corner=True,
  seven_controls=1302,seven_mutations=8,unroll_controls=202,unroll_mutations=5,loop_concrete_controls=2304,loop_mutations=6,
  directory_controls=338,directory_successful=192,directory_trapping=146,directory_mutations=6,
  original_complete_callables_and_VM_unchanged=True,whole_proofs_equal_original=True,all163_inputs_unchanged=True,
  outputs=outputs,outer_SOURCE_budget=dict(timeout_seconds=180,memory_max_bytes=2147483648),
  physical_source_not_projected=True,qualification_transferred=False,native_qualification=None)
