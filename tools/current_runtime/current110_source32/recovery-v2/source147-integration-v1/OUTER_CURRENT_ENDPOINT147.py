def current_endpoint(S,r,I,current):
 H=current["modules"]["helper"];q=current["static"]
 need({k:r[k]for k in EP}=={k:I[k]for k in EP}==q["current_endpoint"]==EP,"same complete current canonical, origin and member-map endpoint")
 prepared=H.prepare_physical_binding(q,S.read)
 endpoint=prepared["endpoint"];source=endpoint["index"];origin=endpoint["origin"]
 old=endpoint["ci_previous_unified_endpoint"];old_q=endpoint["ci_previous_unified_request"];Old=endpoint["ci_previous_unified_helper"]
 old=ci147_verify_previous_source_endpoint(S,old,old_q,Old,old_q["current_endpoint"],dict(Old.K["counts"]))
 need(source["limits"]==origin["limits"]==I["limits"]==LIMITS,"unchanged complete fourteen native limits")
 need(all(source[k]==origin[k]==I[k]==v for k,v in COUNTS.items()),"all complete actual current147 counts")
 need(endpoint["profile"]["source_origin_index"]==pin(endpoint["origin_raw"]) and endpoint["map"]["canonical_profile"]==pin(endpoint["profile_raw"]),"entire canonical110 profile and map")
 for g,d,count in GROUPS:
  need(len(I[g])==count and set(I[g])==set(source[g]),"every SOURCE-written original member role")
  for name,row in I[g].items():
   raw=S.read(row["path"],row)
   need(raw==endpoint["after"][g][name] and ident(row)==ident(source[g][name])==ident(endpoint["actual_local_members"][g][name]),"every whole canonical, materialized and SOURCE-written member identical")
 need(sum(v["bytes"]for g in endpoint["actual_local_members"].values()for v in g.values())==32967803,"all current110 bytes independently added")
 for name in("prior_helper","prior_request","prior_endpoint"):endpoint[name]=old[name]
 endpoint["ci_outer_physical_context"]=prepared["physical_context"]
 endpoint["ci_outer_complete_prior_delta"]=prepared["prior47_function_delta"]
 need(set(r["path"]for r in old["original_static_plan"])<=set(r["path"]for r in endpoint["original_static_plan"]),"all original historical static roles retained")
 return endpoint
