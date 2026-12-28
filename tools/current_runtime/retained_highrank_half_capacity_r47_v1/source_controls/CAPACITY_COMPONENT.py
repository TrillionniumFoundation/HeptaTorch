"""Bind the frozen alpha-block proof and apply only its disjoint 267 functions."""
import base64
EXCLUDED=("rankn_cast_ad_header_r46_v1","native_f32_nograd_fill_admit_v1","normalization_cast_backward_r46_v1","f32_grad_fill_previous_tensor_v1","backward_command")
ARCHIVE={"bytes":647923,"sha256":"50756939b785ffa090e6a298675e84efc4b6d6158c3989438779675d74ddd706"}
DECODED={"bytes":5178886,"sha256":"4dd5bfd3ee135244fedf5544270a95d3d80711035e1d5f347f9745214db72097"}
PREFIX="tools/current_runtime/source/"
def prepare(U,M,runtime,units,features,fixed,B,T,C):
 import zlib
 need,pin,parse=U.need,U.pin,U.parse
 original=M.parse_source(runtime);owners={}
 for e,b,u in units:
  if e["name"]in M.SUPPORT:continue
  for n in u["definitions"]:
   need(n not in owners,"complete unique original core function ownership")
   owners[n]=PREFIX+e["path"]
 need(set(owners)==set(original["definitions"]),"all original aggregate core functions have exact owners")
 encoded=fixed["capacity/COMPLETE_TYPED_BLOCK_RELATIONS.json.zlib.base64"]
 zipped=base64.b64decode(encoded.strip(),validate=True)
 need(base64.b64encode(zipped)+b"\n"==encoded and pin(zipped)==ARCHIVE,"original complete capacity archive")
 raw=zlib.decompress(zipped);need(pin(raw)==DECODED,"original complete decoded272 proof");proof=parse(raw)
 need(proof["schema"]=="r47.complete-function-block-bisimulations.v1","original proof schema")
 functions=proof["functions"];relations=proof["relations"];parent=parse(fixed["capacity/PARENT_SOURCE_INDEX.json"])
 need(len(functions)==len(relations)==272 and set(functions)==set(relations),"complete original272")
 need(proof["all4455_function_population"]==sorted(original["definitions"]) and len(original["definitions"])==4455,"whole original function population")
 report=parse(fixed["capacity/ORIGINAL_REPORT.json"])
 need(set(report["changed_functions"])==set(functions)and report["typed_block_relations"]==272,"exact recorded272 population")
 selection=parse(fixed["capacity/SELECTED_SUBSET.json"])
 need(selection["excluded_functions"]==list(EXCLUDED) and selection["original_function_count"]==272,"fixed explicit functional exclusions")
 feature_map={r["name"]:r for r in features}
 need(len(feature_map)==len(features),"unique complete product function list")
 overlap=set(feature_map)&set(functions)
 need(overlap==set(EXCLUDED),"exact functional/capacity intersection; no implicit exclusion")
 selected=sorted(set(functions)-set(EXCLUDED))
 need(selection["selected_functions"]==selected and selection["selected_function_count"]==len(selected)==267,"all267 exact selected names")
 need(set(proof["excluded_functions"]).isdisjoint(functions),"original capacity exclusion contract")
 controls=C.run(B,T)
 need(controls==proof["controls"] and controls["positive_controls"]==3 and controls["negative_controls"]==11,"all original typed-block controls rerun")
 rows=[];all_reports={};excluded=[]
 for n,p in functions.items():
  before=p["whole_before_utf8"].encode("ascii");after=p["whole_after_utf8"].encode("ascii")
  need(n in original["definitions"] and original["definitions"][n]==before,"complete original capacity preimage "+n)
  candidate,p2=T.forward(before,B)
  need(candidate==after and p2==p,"original exact capacity transform and whole inverse "+n)
  relation=T.verify_relation(before,after,p,B)
  need(relation==relations[n],"whole typed action and edge relation "+n);all_reports[n]=relation
  need(pin(before)==p["before"]and pin(after)==p["after"]and before!=after,"complete changed capacity endpoints")
  if n in EXCLUDED:
   r=feature_map[n]
   need(r["origin"]=="high196"and r["owner"]==owners[n],"explicit feature ownership for exclusion")
   need(r["before"]["whole_utf8"].encode()==before and pin(before)==U.ident(r["before"]),"feature common full preimage")
   excluded.append(dict(name=n,owner=owners[n],before=pin(before),capacity_after=pin(after),functional_after=U.ident(r["after"]),reason="Keep complete high196 functional postimage; omit this alpha-block transform."))
  else:
   rows.append(dict(name=n,owner=owners[n],origin="capacity267",before=dict(whole_utf8=before.decode(),**pin(before)),after=dict(whole_utf8=after.decode(),**pin(after))))
 need(len(rows)==267 and len(excluded)==5,"exact retained and excluded capacities")
 return rows,dict(schema="r47.selected267-alpha-block-proof.v1",original_archive=ARCHIVE,original_decoded=DECODED,original_parent=parent,original_report=pin(fixed["capacity/ORIGINAL_REPORT.json"]),original_function_count=272,selected_function_count=267,selected_functions=selected,excluded_functions=excluded,all_original_relations=all_reports,selected_proofs={n:functions[n]for n in selected},controls=controls,original_package_unchanged=True,original_models_rerun=True,native_qualification=None)
def bind_final(U,M,final_runtime,feature_rows,rows,proof,B,T):
 final=M.parse_source(final_runtime);results={}
 for r in rows:
  n=r["name"];before=r["before"]["whole_utf8"].encode();actual=final["definitions"][n]
  U.need(actual==r["after"]["whole_utf8"].encode(),"actual final selected267 complete postimage")
  results[n]=T.verify_relation(before,actual,proof["selected_proofs"][n],B)
  U.need(results[n]==proof["all_original_relations"][n],"final typed action/edge proof")
 feature_map={r["name"]:r for r in feature_rows}
 for row in proof["excluded_functions"]:
  n=row["name"]
  U.need(final["definitions"][n]==feature_map[n]["after"]["whole_utf8"].encode(),"excluded capacity uses complete functional postimage")
  U.need(U.pin(final["definitions"][n])==row["functional_after"],"excluded feature final identity")
 return dict(status="PASS_SELECTED267_TYPED_ACTION_AND_EDGE_RELATIONS_BOUND_TO_FINAL_SOURCE",whole_runtime=U.pin(final_runtime),selected_function_count=len(results),excluded_functions=proof["excluded_functions"],relations=results,source_only=True,native_qualification=None)
