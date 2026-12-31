def endpoint(current_endpoint,actual_groups,read,current_physical_context):
 need(type(current_endpoint)is dict and set(current_endpoint)=={"source_index","original_index","member_path_map"},
  "all three complete current147 endpoint roles")
 need(current_endpoint=={name:K[name]for name in("source_index","original_index","member_path_map")},
  "exact current147 endpoint metadata identities")
 def fixed(row):
  need(type(row)is dict and set(row)=={"path","bytes","sha256"},"one complete fixed whole input row")
  raw=read(row["path"],row)
  need(type(raw)is bytes and pin(raw)==ident(row),"whole original/current fixed endpoint input")
  return raw
 old_raw=CI_PRIOR_UNIFIED_QUERY_SOURCE.encode()
 need(pin(old_raw)==CI_PRIOR_UNIFIED_QUERY_PIN,"entire prior unified Query integration")
 Prior=module("_current147_complete_prior_unified_query",old_raw,"/immutable/current110/query/prior.py")
 previous_endpoint=Prior.UNIFIED_BINDING["current_endpoint"]
 previous_index=parse(fixed(previous_endpoint["source_index"]))
 previous_groups={g:{name:fixed(row)for name,row in previous_index[g].items()}for g,_ in GROUPS}
 prior_result=Prior.endpoint(previous_endpoint,previous_groups,read)
 need(prior_result[0]==previous_index,"all original unified endpoint/source-producer predicates actually reexecuted")
 gate_raw=fixed(K["current_physical_gate"])
 Gate=module("_current147_complete_physical_endpoint_relation",gate_raw,K["current_physical_gate"]["path"])
 need(type(current_physical_context)is dict and current_physical_context["after"]==actual_groups,
  "one complete actual current physical context")
 previous=Gate.ci_previous_unified_context(current_physical_context)
 need(previous["after"]==previous_groups and previous["current_physical_binding"]["current_endpoint"]==previous_endpoint,
  "actual previous unified context agrees with all previous Query source bytes")
 q=current_physical_context["ci_source_endpoint"]
 need(q["endpoint"]==current_endpoint,"same explicit SOURCE and Query endpoint")
 need(fixed(K["canonical_profile"])==q["profile_raw"],"whole actual canonical profile reread")
 for name,key in(("source_index","source_index_raw"),("original_index","origin_index_raw"),("member_path_map","member_path_map_raw")):
  need(fixed(current_endpoint[name])==q[key],"whole actual current metadata reread: "+name)
 need(fixed(K["complete_source_relation"])==current_physical_context["ci_semantic_bridge_raw"],
  "whole current eighteen-function source relation reread")
 for group,count in GROUPS:
  need(len(actual_groups[group])==count,"all actual current source files")
  for name,row in q["actual_local_members"][group].items():
   need(fixed(row)==actual_groups[group][name],"every actual current source member reread")
 binding=Gate.ci_canonical_source_endpoint(current_physical_context)
 delta=Gate.ci_complete_physical_delta(current_physical_context,previous)
 need(binding["current_endpoint"]==current_endpoint and binding["all110_original_and_current_members_read"]is True
  and binding["historical_qualification_transferred"]is False,"whole canonical110 endpoint checks retained")
 need(delta["all4470_ABIs_retained"]is True and delta["all4452_other_definitions_and_calls_identical"]is True
  and len(delta["complete_source_rows"])==18 and delta["semantic_relation"]==ident(K["complete_source_relation"]),
  "complete18 current physical source differences and all4452 unchanged bodies")
 source=parse(q["source_index_raw"]);origin=parse(q["origin_index_raw"]);mapping=parse(q["member_path_map_raw"])
 members={(r["group"],r["name"]):r for r in mapping["members"]}
 need(set(members)=={(g,name)for g,_ in GROUPS for name in actual_groups[g]}and len(members)==110,
  "all complete current mapping members")
 need(pin(actual_groups["source82"][RP])==K["runtime_after"]
  and all(source[k]==origin[k]==v for k,v in K["current_counts"].items())
  and source["limits"]==origin["limits"]==K["limits"],
  "current whole runtime, complete shape, and all original14 limits")
 return source,origin,mapping,members
