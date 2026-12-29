"""Exact ordinary-F32 view composition on c6d8; every physical byte is validated.
The semantic corner reverses only independently modeled query/getter changes,
retains both view postimages, and binds the complete actual view model records.
"""
import copy,hashlib,json,types,zlib
from pathlib import Path
RP="tools/current_runtime/source/runtime.hepta"
MP="tools/current_runtime/source/manifest.json"
OWNER="tools/current_runtime/source/units/scan3920v1_27.hepta"
PARENT={"bytes":44162,"sha256":"c6d8e813b0ee7c6834615cb97a0fff83af4cf5e4dcfe7040a13105224ee2918f"}
COUNTS=dict(functions=4460,blocks=44254,instructions=211154,external_calls=25245,unit_count=64)
VIEW_NAMES={"capacity_graph_classification_shared_r46_v1","native_f32_owned_graph_query_r46_v1"}
GROUPS=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):
 need(type(b)is bytes,"complete source bytes");return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def module(name,raw):
 m=types.ModuleType(name);m.__file__=name+".py";exec(compile(raw,m.__file__,"exec"),m.__dict__);return m
def clone(groups):return {k:dict(v)for k,v in groups.items()}
def describe(groups):return {k:{n:pin(b)for n,b in v.items()}for k,v in groups.items()}
def checked_groups(groups,index):
 need(set(groups)=={g for g,_,_ in GROUPS},"all three roles")
 for g,_,count in GROUPS:
  need(len(groups[g])==count and set(groups[g])==set(index[g]),"complete110 membership")
  for n,b in groups[g].items():need(pin(b)==ident(index[g][n]),"whole input "+g+"/"+n)
def apply(C,M,groups,T,S,reverse=False,manifest_before=None):
 result=clone(groups)
 for n in(RP,OWNER):result["source82"][n]=T.apply_runtime(result["source82"][n],S,reverse)
 if reverse:
  need(type(manifest_before)is bytes,"whole original manifest required for inverse");result["source82"][MP]=manifest_before
 else:result["source82"][MP]=C.manifest(M,groups,result,json.loads(groups["source82"][MP])["name"])
 return result
def prepare(C,context,J,view_fixed,index_raw,physical_parent,checker_raw):
 need(pin(index_raw)==PARENT,"fixed actual c6d8 parent index")
 I=json.loads(index_raw);checked_groups(physical_parent,I)
 need(physical_parent==J["after"],"all110 reconstructed c6d8 bytes equal actual parent")
 need({k:I[k]for k in COUNTS}==dict(COUNTS,instructions=211151),"complete actual parent counts")
 S=json.loads(view_fixed["PATCH_SPEC.json"]);T=module("_view_exact_transform",view_fixed["TRANSFORM.py"])
 V=module("_view_complete_structure",view_fixed["VERIFY.py"])
 need(ident(S["parent_index"])==PARENT,"exact view parent specification")
 need({r["name"]for r in S["functions"]}==VIEW_NAMES and len(S["functions"])==2,"only two original view functions")
 structure=V.verify(view_fixed["PATCH_SPEC.json"],physical_parent["source82"][OWNER],view_fixed["TRANSFORM.py"],checker_raw)
 after=apply(C,context["M"],physical_parent,T,S)
 need(T.apply_owner(physical_parent["source82"][OWNER],S)==after["source82"][OWNER],"whole actual scan27 before and after pins")
 need(apply(C,context["M"],after,T,S,True,physical_parent["source82"][MP])==physical_parent,"all110 view inverse")
 first=apply(C,context["M"],context["after"],T,S);alternate=clone(first)
 for n in(RP,OWNER):alternate["source82"][n]=J["query_apply"](first["source82"][n])
 alternate["source82"][MP]=C.manifest(context["M"],physical_parent,alternate,json.loads(physical_parent["source82"][MP])["name"])
 need(alternate==after,"all110 query/view application orders identical")
 M=context["M"];parsed=M.parse_source(after["source82"][RP]);before=J["parsed"]
 need(parsed["signatures"]==before["signatures"]and set(parsed["definitions"])==set(before["definitions"]),"all4460 full names and ABI/effects unchanged")
 changed={n for n,b in before["definitions"].items()if parsed["definitions"][n]!=b}
 need(changed==VIEW_NAMES and {k:parsed[k]for k in("functions","blocks","instructions")}=={k:COUNTS[k]for k in("functions","blocks","instructions")},"exact two bodies and +3 instructions")
 for n,b in before["definitions"].items():
  if n not in changed:need(parsed["definitions"][n]==b and parsed["calls"][n]==before["calls"][n],"all4458 other bodies and call order identical")
  else:need(parsed["calls"][n]==before["calls"][n],"both changed bodies retain entire call order")
 changed_files={n for n,b in physical_parent["source82"].items()if after["source82"][n]!=b}
 need(changed_files=={RP,MP,OWNER},"only runtime manifest and scan27")
 for g,_,_ in GROUPS:
  if g!="source82":need(after[g]==physical_parent[g],"all28 clients unchanged")
 relation=dict(schema="r47.f32-view.c6d8.complete110-composition.v1",parent_index=PARENT,before=describe(physical_parent),after=describe(after),
  changed_functions=sorted(VIEW_NAMES),changed_files=sorted(changed_files),all4458_other_bodies_unchanged=True,
  all28_clients_unchanged=True,all110_both_orders_equal=True,all110_inverse=True,
  original_structure=structure,complete_specification=S,compiler_executed=False,native_executed=False)
 return dict(S=S,T=T,before=clone(physical_parent),after=after,parsed=parsed,parent_index=I,parent_index_raw=index_raw,relation=relation,structure=structure)
def semantic_context(C,context,J,V,semantic,original_projection,fixed,out,put,read):
 M=context["M"];T,S=V["T"],V["S"]
 cp=dict(context);cp["after"]=apply(C,M,context["after"],T,S);cp["fp8"]=apply(C,M,context["fp8"],T,S)
 cp["physical_parsed"]=M.parse_source(cp["after"]["source82"][RP]);cp["counts"]=dict(context["counts"],instructions=context["counts"]["instructions"]+3);cp["view_specification"]=S
 current=T.apply_runtime(semantic,S)
 need(current==cp["fp8"]["source82"][RP],"view postimages retained in full32 semantic corner")
 need(T.apply_runtime(current,S,True)==semantic,"complete semantic view inverse")
 physical=V["parsed"];current_parsed=M.parse_source(current);excluded=set(context["getter_names"])|{"native_f32_graph_external_owner_r46_v1"}
 for n,b in physical["definitions"].items():
  if n not in excluded:need(b==current_parsed["definitions"][n]and physical["calls"][n]==current_parsed["calls"][n],"every4427 ordinary physical body and call remains in model")
 rows={g:{}for g,_,_ in GROUPS};jobs=[]
 for g,d,count in GROUPS:
  for n,b in cp["after"][g].items():
   if b==context["after"][g][n]:
    r=J["physical_parent_rows"][g][n];need(read(r["path"],r)==b,"actual unchanged model-corner source");rows[g][n]=r
   else:jobs.append((g,n,Path(out)/"view-query-inverse-corner"/d/n,b))
 import concurrent.futures
 def one(row):
  g,n,path,b=row;return g,n,put(path,b)
 with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:
  for g,n,r in pool.map(one,jobs):rows[g][n]=r
 need(len(jobs)==3 and all(len(rows[g])==count for g,_,count in GROUPS),"only three complete model-corner files materialized")
 proof=dict(schema="r47.f32-view.exact-model-corners.v1",physical_runtime=pin(V["after"]["source82"][RP]),
  view_query_inverse_runtime=pin(cp["after"]["source82"][RP]),view_semantic_runtime=pin(current),
  before_view_query_inverse_runtime=pin(context["after"]["source82"][RP]),before_view_semantic_runtime=pin(semantic),
  complete_view_specification=S,original_query_then32_projection=original_projection,
  whole_semantic_before_utf8=semantic.decode(),whole_semantic_after_utf8=current.decode(),
  whole_query_inverse_before_utf8=context["after"]["source82"][RP].decode(),whole_query_inverse_after_utf8=cp["after"]["source82"][RP].decode(),
  all110_model_corner_rows=rows,all4427_ordinary_bodies_and_calls_physical=True,
  two_view_postimages_retained_in_every_original_semantic_group=True,no_dynamic_result_projection=True)
 return cp,current,rows,proof
def bind_model(view_fixed,V,parent_parsed,read,put,out):
 R=json.loads(view_fixed["MODEL_REPORT.json"]);A=json.loads(view_fixed["MODEL_ACTUAL.json"]);Q=json.loads(view_fixed["MODEL_INPUTS.json"])
 need(R["status"]=="PASS_COMPLETE_HIA_CONSTRUCTOR_QUERY_AND_BOUNDARIES"and A["exit_code"]==0 and ident(A["report"])==pin(view_fixed["MODEL_REPORT.json"]),"complete actual view model PASS")
 need(R["inputs"]==Q and R["inputs"]["index"]["sha256"]==PARENT["sha256"],"whole frozen current model invocation")
 need(R["budget"]==A["budget"]==dict(cpu_seconds=30,as_bytes=2147483648,alarm_seconds=60),"original separate model budget")
 need(0<=R["wall_seconds"]==A["wall_seconds"]<60 and 0<=R["cpu_seconds"]==A["cpu_seconds"]<30,"actual bounded model timing")
 for k,want in(("positive_views",4),("atomic_negative_queries",8),("classifier_controls",960),("classifier_new_domain",8),("squeeze_controls",2),("arity_controls",189),("owner_reader_controls",40),("all_helpers",183),("complete_function_namespace",4460)):
  need(R[k]==want,"entire original view-model population "+k)
 for k in("SOURCE_executed","compiler_executed","native_executed","constructed_view_states_are_observed"):need(R[k]is False,"precise original view model scope")
 need(R["whole_runtime_inverse"]is True and set(R["changed_functions"])==VIEW_NAMES,"whole view product identity")
 input_rows={}
 for n,row in Q.items():
  if type(row)is dict and {"path","bytes","sha256"}<=set(row):
   raw=read(row["path"],row);input_rows[n]=dict(path=row["path"],**pin(raw))
 need(pin(view_fixed["MODEL.py"])==ident(Q["controller"])and pin(view_fixed["PATCH_SPEC.json"])==ident(Q["spec"])and pin(view_fixed["TRANSFORM.py"])==ident(Q["transform"]),"original complete model/spec/transform bodies")
 compressed=read(R["proof"]["path"],R["proof"]);z=zlib.decompressobj();raw=z.decompress(compressed,R["proof"]["decoded"]["bytes"]+1)
 need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(raw)==R["proof"]["decoded"],"complete bounded original model proof identity")
 P=json.loads(raw)
 need(P["parent_runtime"]==pin(V["before"]["source82"][RP])and P["candidate_runtime"]==pin(V["after"]["source82"][RP]),"entire actual model before and after runtime identical to physical SOURCE")
 need(len(P["all_helpers"])==183,"all183 original full-HIA model helpers")
 helpers={}
 for n,row in P["all_helpers"].items():
  a=row["whole_utf8"].encode();b=row["candidate_whole_utf8"].encode()
  need(a==parent_parsed["definitions"][n]and b==V["parsed"]["definitions"][n]and pin(a)==ident(row),"complete before/after actually executed helper "+n)
  helpers[n]=dict(before=pin(a),after=pin(b),whole_before_utf8=a.decode(),whole_after_utf8=b.decode())
 need(len(P["positive_views"])==4 and len(P["atomic_negatives"])==8 and len(P["classifier_boundaries"])==960 and len(P["arity_boundaries"])==189,"all original detailed model outputs retained")
 need(P["observed_root"]["identity"]==Q["root_owner_decoded"],"observed root exact bytes; later views explicitly constructed")
 for h,row in P["states"].items():
  b=bytes.fromhex(row["whole_hex"]);need(pin(b)==ident(row)and row["sha256"]==h,"whole original Owner state "+h)
 result=dict(schema="r47.f32-view.c6d8.actual-model-binding.v1",status="PASS_RECORDED_COMPLETE_VIEW_MODEL_BOUND_TO_CURRENT_TWO_POSTIMAGES",
  model_report=pin(view_fixed["MODEL_REPORT.json"]),actual=pin(view_fixed["MODEL_ACTUAL.json"]),model_controller=pin(view_fixed["MODEL.py"]),
  original_request=pin(view_fixed["MODEL_INPUTS.json"]),inputs=input_rows,complete_proof=dict(original_path=R["proof"]["path"],compressed=pin(compressed),decoded=pin(raw)),
  actual_model_budget=R["budget"],actual_model_elapsed=R["wall_seconds"],recorded_model_reexecuted_here=False,
  source_model_runtime_before=pin(V["before"]["source82"][RP]),source_model_runtime_after=pin(V["after"]["source82"][RP]),
  complete183_helpers=helpers,populations={k:R[k]for k in("positive_views","atomic_negative_queries","classifier_controls","arity_controls","owner_reader_controls")},
  all_original_proof_fields_retained_by_complete_identity=True,constructed_view_states_are_observed=False,native_qualification=None)
 return put(Path(out)/"COMPLETE_CURRENT_VIEW_MODEL_BINDING.json",result)
def inverse(V,index):
 checked_groups(V["after"],index);rows={g:{}for g,_,_ in GROUPS}
 for g,_,_ in GROUPS:
  for n,b in V["before"][g].items():
   a=V["after"][g][n];rows[g][n]=dict(before=pin(b),after=pin(a),before_utf8=b.decode(),after_utf8=a.decode(),changed=b!=a)
   need(rows[g][n]["before_utf8"].encode()==b and rows[g][n]["after_utf8"].encode()==a,"all220 complete literal bytes")
 restored={g:{n:r["before_utf8"].encode()for n,r in group.items()}for g,group in rows.items()}
 need(restored==V["before"],"whole110 literal inverse")
 for n in(RP,OWNER):need(V["T"].apply_runtime(V["after"]["source82"][n],V["S"],True)==restored["source82"][n],"executable whole-body inverse")
 checked_groups(restored,V["parent_index"])
 return dict(schema="r47.f32-view.c6d8.complete110-inverse.v1",before_index=V["parent_index"],after_index=index,groups=rows,
  complete_specification=V["S"],all110_full_before_and_after_utf8=True,all28_clients_unchanged=True,changed_files=[RP,MP,OWNER],changed_functions=sorted(VIEW_NAMES))
