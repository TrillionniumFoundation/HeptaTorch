import re
def verify_scope(G,defs,callers):
 def body(n):return defs[n].decode()
 def rows(n):return G.split_function(body(n))[1]
 def blocks(n):return {k:(p,l)for k,p,l in rows(n)}
 def block(n,k):return "\n".join(blocks(n)[k][1])+"\n"
 def require(n,k,lines):
  actual=block(n,k)
  for line in lines:assert line in actual,(n,k,line)
  return actual
 expected={"gather":["gather_command"],"gather_command":["softmin_protocol_previous_command"],"concat_shape":["tensor_join"],"tensor_join":["cat","stack"],"cat":["concat_command"],"stack":["concat_command"],"concat_command":["softmin_protocol_previous_command"]}
 assert {n:sorted(callers[n])for n in expected}==expected
 # These existing generic gates are read-only evidence; they are never transformed.
 gate={}
 gate["valid_f32_entry"]=require("valid_f32","b0",['  v2:u64 = call(v0,v1) {"function":"valid"}','  v4:bool = compare.eq(v2,v3)','  branch v4 b1(v0) b2(v0,v1)'])
 gate["valid_f32_dtype"]=require("valid_f32","b2",['  v10:u64 = call(v7,v8) {"function":"tensor_dtype"}','  v11:u64 = const() {"value":0}','  v12:bool = compare.ne(v10,v11)','  branch v12 b3(v7) b4(v7)'])
 gate["dtype_rejection"]=require("valid_f32","b3",['  v17:u64 = const() {"value":7}','  v18:u64 = call(v13,v17) {"function":"terror"}','  ret(v18)'])
 gate["dtype_acceptance"]=require("valid_f32","b4",['  v19:u64 = const() {"value":1}','  ret(v19)'])
 gate["rank_guard"]=require("valid","inspect",['  v4:u64 = call(s_inspect,x_inspect) {"function":"dptr"}','  v5:u64 = call(s_inspect,v4) {"function":"f64selection_state_word_v1"}','  v6:u64 = const() {"value":4}','  v7:bool = compare.gt(v5,v6)','  branch v7 refuse(s_inspect) resize_valid_geometry(s_inspect,v4,r_inspect)'])
 gate["rank_rejection"]=require("valid","refuse",['  v8:u64 = const() {"value":7}','  v9:u64 = call(s_refuse,v8) {"function":"terror"}','  ret(v9)'])
 gate["terror_returns_zero"]=require("terror","b3",['  v13:u64 = const() {"value":0}','  ret(v13)'])
 gate["dtype_offset"]=require("tensor_dtype","b0",['  v2:u64 = call(v0,v1) {"function":"dptr"}','  v3:u64 = const() {"value":576}','  v4:u64 = int.add.wrap(v2,v3)','  v5:u64 = call(v0,v4) {"function":"r43_local_getw_alpha_f64_partition_r39_v1"}'])
 readers=["f64selection_state_word_v1","r43_local_getw_scan3920v1_19","r43_local_getw_alpha_f64_partition_r39_v1"]
 canonical=body(readers[0]).replace("fn "+readers[0]+"(","fn CHECKED_WORD(" ,1)
 for n in readers:assert body(n).replace("fn "+n+"(","fn CHECKED_WORD(",1)==canonical
 gate["same_complete_checked_word_reader"]=canonical
 g={}
 for k,ls in {
 "b0":['  v7:u64 = call(v1,v2) {"function":"valid_f32"}','  v8:bool = compare.eq(v7,v6)','  branch v8 b1(v0,v1) b2(v0,v1,v2,v3,v4,v5)'],
 "b1":['  v23:u64 = const() {"value":0}','  ret(v23)'],
 "b10":['  v101:u64 = call(v92,v96) {"function":"getr"}','  v102:u64 = call(v93,v94) {"function":"dptr"}','  v103:u64 = const() {"value":4}','  v104:bool = compare.gt(v101,v103)'],
 "b11":['  v125:u64 = call(v106,v113) {"function":"r43_local_getw_scan3920v1_19"}','  v126:bool = compare.ne(v112,v125)'],
 "b12":['  branch v124 b13(v115,v116) b14(v115,v116,v117,v118,v119,v122,v123)'],
 "b13":['  v145:u64 = const() {"value":2}','  v146:u64 = call(v128,v145) {"function":"terror"}','  ret(v146)']}.items():g[k]=require("gather",k,ls)
 gb=blocks("gather");reachable={"b0"};pending=["b0"]
 while pending:
  n=pending.pop()
  for d,a in G.parse_terminator(gb[n][1][-1]).get("edges",[]):
   if (n,d)==("b0","b2"):continue
   if d not in reachable:reachable.add(d);pending.append(d)
 assert reachable=={"b0","b1"}
 c={}
 for k,ls in {
 "b0":['  v6:u64 = const() {"value":0}','  jump b1(v0,v1,v2,v3,v4,v5,v6,v6,v6)'],
 "b2":['  v38:u64 = call(v17,v18,v37) {"function":"wire_node"}','  v39:u64 = call(v18,v38) {"function":"valid_f32"}','  v41:bool = compare.eq(v39,v40)','  branch v41 b4(v17,v18) b5(v17,v18,v19,v20,v21,v22,v23,v24,v25,v38)'],
 "b4":['  v62:u64 = const() {"value":0}','  ret(v62)'],
 "b5":['  v63:u64 = call(v53,v61) {"function":"dptr"}','  v64:u64 = call(v53,v63) {"function":"r43_local_getw_scan3920v1_19"}'],
 "b13":['  v187:u64 = select(v181,v178,v175)','  jump b14(v169,v170,v171,v172,v173,v174,v187,v176,v177)'],
 "b14":['  jump b1(v188,v189,v190,v191,v192,v193,v194,v195,v201)'],
 "b16":['  v240:u64 = call(v214,v219) {"function":"dptr"}','  v241:u64 = call(v214,v240) {"function":"r43_local_getw_scan3920v1_19"}','  v242:u64 = const() {"value":38}','  v246:u64 = select(v243,v245,v241)','  v247:u64 = const() {"value":4}','  v248:bool = compare.gt(v246,v247)','  branch v248 b17(v213,v214) b18(v213,v214,v215,v216,v217,v218,v219,v220,v246)'],
 "b17":['  v269:u64 = const() {"value":2}','  v270:u64 = call(v250,v269) {"function":"terror"}','  ret(v270)']}.items():c[k]=require("concat_shape",k,ls)
 # Inductive selected-node invariant: initial zero; only a successful gate's
 # exact wire_node result or the previous selected value can replace it.
 cb=blocks("concat_shape")
 initial=G.parse_terminator(cb["b0"][1][-1]);assert initial["edges"][0][0]=="b1"and initial["edges"][0][1][6]=="v6"
 gateedge=G.parse_terminator(cb["b2"][1][-1]);assert gateedge["edges"][1][0]=="b5"and gateedge["edges"][1][1][-1]=="v38"
 relations={
 "b5":(6,9),"b7":(6,9),"b8":(6,9),"b10":(6,9),
 "b11":(6,9),"b12":(6,9),"b13":(6,9),"b14":(6,None)}
 trace=[]
 for n,(previous_index,checked_index)in relations.items():
  ps,ls=cb[n];labels={ps[previous_index][0]:"previous"}
  if checked_index is not None:labels[ps[checked_index][0]]="checked"
  if n=="b13":
   assert ps[previous_index][0]=="v175"and ps[checked_index][0]=="v178"
   labels["v187"]="previous_or_checked"
  for d,args in G.parse_terminator(ls[-1]).get("edges",[]):
   if d in relations:
    pi,ci=relations[d]
    assert labels.get(args[pi])in("previous","previous_or_checked"),(n,d,"previous")
    if ci is not None:assert labels.get(args[ci])=="checked",(n,d,"checked")
    trace.append({"from":n,"to":d,"previous":args[pi],"checked":args[ci]if ci is not None else None})
   elif d=="b1":assert n=="b14"and args[6]==ps[previous_index][0]
   else:assert d=="b6",(n,d)
 callers_evidence={}
 for n in expected:
  if n in("gather","concat_shape"):continue
  callers_evidence[n]=body(n)
 require("tensor_join","b12",['  v122:u64 = call(v113,v117) {"function":"getr"}','  v123:u64 = const() {"value":0}','  v124:bool = compare.eq(v122,v123)','  branch v124 b13(v113,v114) b14(v113,v114,v115,v116,v117,v122)'])
 require("tensor_join","b16",['  v170:u64 = call(v158,v159,v160,v161,v169,v165) {"function":"concat_shape"}'])
 require("cat","b0",['  v5:u64 = const() {"value":37}','  v6:u64 = call(v0,v1,v5,v2,v3,v4) {"function":"tensor_join"}'])
 require("stack","b0",['  v5:u64 = const() {"value":38}','  v6:u64 = call(v0,v1,v5,v2,v3,v4) {"function":"tensor_join"}'])
 for n in ("gather","concat_shape"):
  assert body(n).count('{"function":"valid_f32"}')==1
 return {"status":"PASS_EXISTING_GATHER_AND_CAT_STACK_F32_GATE_SCOPE",
 "direct_callers":expected,"complete_gate_blocks":gate,
 "gather":{"entry":g,"all_non_entry_work_dominated_by_valid_f32_success":True,"rank_read_and_wire_rank_match_guard_preserved":True},
 "concat":{"blocks":c,"selected_node_induction":trace,"selected_node_zero_or_previously_checked_F32_node":True,"each_wire_node_checked_before_metadata_reads":True,"output_rank_limit4_guard_preserved":True,"empty_and_rejection_paths_not_assumed_F32":True},
 "complete_unchanged_callers":callers_evidence,
 "scope_boundary":"Only two existing bounded F32 operator functions are candidates; generic gates/readers/geometry/F64 callers are unchanged, opaque and never executed. All arbitrary malformed/empty/rejected inputs remain covered by whole-CFG equivalence.",
 "no_high_rank_or_other_dtype_acceptance_added":True}
